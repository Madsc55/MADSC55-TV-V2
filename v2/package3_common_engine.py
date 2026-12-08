"""Offline-first common discovery orchestration; never schedules or publishes at import."""
import hashlib
import json
import socket
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from v2.discover import candidate_pool, parse_inventory, validate_sources
from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before
from v2.package_a_transaction import authenticated_blocks
from v2.secure_archive import encrypt, decrypt
import os
import tempfile
from v2.shared_url_identity import normalized_url, url_hashes
from v2.source_loss_audit import compare

SCHEMA = "MADSC55-COMMON-DISCOVERY-1"
FRESH_SECONDS = 1800
MAX_ATTEMPTS = 3
MAX_CHECKPOINT_BYTES = 64 * 1024 * 1024


def digest(value):
    return hashlib.sha256(value).hexdigest()


def failure(exc, now):
    if isinstance(exc, HTTPError):
        details = http_error_details(exc)
        if provider_rate_limited(details):
            return "RATE_LIMITED", retry_not_before(details, now=now), False
        return "HTTP_" + str(exc.code), 0, exc.code in {408, 425, 500, 502, 503, 504}
    cause = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(cause, socket.gaierror):
        return "DNS", 0, False
    if isinstance(cause, TimeoutError):
        return "TIMEOUT", 0, True
    return type(exc).__name__, 0, isinstance(cause, ConnectionError)


def save_checkpoint(path, encrypted):
    """Atomically replace only the dedicated encrypted progress checkpoint."""
    if path.name != "common-discovery.enc" or path.is_symlink():
        raise ValueError("Invalid checkpoint path")
    fd, temporary = tempfile.mkstemp(prefix=".common-discovery-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(encrypted)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def run_catalogues(sources, adapters, raw, *, deleted, dedup, secret, checkpoint,
                   decisions, baseline=None, backup_raw=None, clock=time.time, sleep=time.sleep):
    """All supplied catalogue adapters feed one pool. Never publish from this function.
    The caller supplies reviewed adapters; no provider credentials are stored in reports.
    """
    sources = validate_sources(sources)
    blocked = authenticated_blocks(deleted, dedup, secret)
    if not isinstance(backup_raw, bytes):
        raise ValueError("Independent YEDEKLER inventory required")
    parse_inventory(backup_raw.decode("utf-8-sig"))
    if set(adapters) != {s["id"] for s in sources}:
        raise ValueError("Incomplete adapter inventory")
    path = Path(checkpoint)
    if path.name != "common-discovery.enc" or path.is_symlink():
        raise ValueError("Invalid checkpoint path")
    binding = digest(json.dumps(sources, sort_keys=True).encode() + raw +
                     digest(deleted).encode() + digest(dedup).encode() +
                     digest(backup_raw).encode())
    rows, cooldowns = {}, {}
    if path.exists():
        if path.stat().st_size > MAX_CHECKPOINT_BYTES:
            raise ValueError("Checkpoint too large")
        saved = json.loads(decrypt(path.read_bytes(), secret))
        if saved.get("schema") != SCHEMA or saved.get("binding") != binding:
            raise ValueError("Checkpoint revision mismatch")
        rows, cooldowns = saved["rows"], saved["cooldowns"]
        if not set(rows) <= set(adapters):
            raise ValueError("Unexpected checkpoint source")
    if not isinstance(decisions, dict):
        raise ValueError("Decision index required")
    # Permanent rejections are never undone by a later successful catalogue fetch.
    rejected = {key for key, value in decisions.items() if value == "REJECT"}
    loaded, audit = [], []
    scopes = {s["id"]: s.get("scope", "candidate") for s in sources}
    from urllib.parse import urlsplit
    for source in sources:
        name = source["id"]
        host = urlsplit(source["url"]).hostname
        now = int(clock())
        previous = rows.get(name, {})
        if previous.get("status") == "OK" and 0 <= now - previous["checked_at"] < FRESH_SECONDS:
            text = previous["text"]
        elif cooldowns.get(host, 0) > now:
            audit.append({"source": name, "status": "COOLDOWN_PENDING"})
            continue
        else:
            text = None
            for attempt in range(1, MAX_ATTEMPTS + 1):
                try:
                    text, _ = parse_inventory(adapters[name](source))
                    rows[name] = {"status": "OK", "checked_at": int(clock()), "text": text}
                    break
                except (OSError, ValueError, TypeError) as exc:
                    text = None
                    reason, until, retry = failure(exc, int(clock()))
                    rows[name] = {"status": "FAILED", "checked_at": int(clock()), "reason": reason}
                    if until:
                        cooldowns[host] = until
                    if not retry or attempt == MAX_ATTEMPTS:
                        break
                    sleep(attempt)
            payload = json.dumps({"schema": SCHEMA, "binding": binding,
                                  "rows": rows, "cooldowns": cooldowns}).encode()
            encrypted = encrypt(payload, secret)
            if len(encrypted) > MAX_CHECKPOINT_BYTES:
                raise ValueError("Checkpoint too large")
            save_checkpoint(path, encrypted)
        if text is None:
            audit.append({"source": name, "status": "FETCH_FAILED", "reason": rows[name]["reason"]})
            continue
        _, parsed = parse_inventory(text)
        loaded.append((name, text))
        audit.append({"source": name, "status": "PARSED_NOT_PLAYBACK_VERIFIED",
                      "entries": len(parsed), "distinct_stream_urls": len({normalized_url(r["url"]) for r in parsed})})
    report = {"source_audit": audit}
    comparison = compare(baseline, report) if baseline is not None else None
    complete = len(loaded) == len(sources) and not (comparison and comparison["findings"])
    pool, _ = candidate_pool(loaded, raw.decode("utf-8-sig"), scopes, blocked=blocked | rejected,
                             backup_text=backup_raw.decode("utf-8-sig"))
    return {"status": "METADATA_COMPLETE" if complete else "INCOMPLETE",
            "source_audit": audit, "source_loss_audit": comparison,
            "candidates": pool if complete else [], "publication_allowed": False,
            "scheduler_enabled": False}


def prepare_hourly_receipt(report):
    """Planning receipt only; no timer, job, network or publication side effects."""
    return {"ready_for_review": report.get("status") == "METADATA_COMPLETE",
            "scheduler_enabled": False, "publication_allowed": False,
            "requires_owner_authorization": True,
            "requires_fresh_av_and_distribution_evidence": True}


def configured_adapters(sources):
    """Reuse the configured catalogue readers; no new network path is introduced."""
    from v2.package2_connectors import read_catalogue
    cooldowns = {}
    def read(source):
        if source.get("connector"):
            text, _ = read_catalogue(source["connector"], source["url"], cooldowns=cooldowns)
        else:
            raise ValueError("Approved source connector required")
        return text
    return {source["id"]: read for source in validate_sources(sources)}


def run_configured(sources, raw, **kwargs):
    return run_catalogues(sources, configured_adapters(sources), raw, **kwargs)


def load_decisions(path, secret):
    """Read the authenticated permanent rejection ledger; missing is not empty."""
    path = Path(path)
    if path.name != "common-decisions.enc" or path.is_symlink() or not path.is_file():
        raise ValueError("Authenticated decision ledger required")
    if path.stat().st_size > MAX_CHECKPOINT_BYTES:
        raise ValueError("Decision ledger too large")
    doc = json.loads(decrypt(path.read_bytes(), secret))
    if doc.get("schema") != "MADSC55-COMMON-DECISIONS-1":
        raise ValueError("Decision schema mismatch")
    import re
    rows = doc.get("decisions")
    if not isinstance(rows, dict) or any(
        not re.fullmatch(r"[a-f0-9]{64}", k) or v != "REJECT" for k, v in rows.items()
    ):
        raise ValueError("Invalid permanent decision")
    return rows


def prepare_owner_publication(raw, candidates, expected_sha, output, connector, *,
                              deleted, dedup, secret, owner_spec, independent_review, backup_raw=None):
    """Opt-in proposal only. The existing final gate still owns admission and merge.
    Independent review is a trusted caller boundary, not a discovery-row claim.
    """
    from v2.turkic_auto_pipeline import require_owner
    from v2.block3_publish_transaction import publish
    from v2.block3_turkic_admission import verified
    require_owner(owner_spec)
    blocked = authenticated_blocks(deleted, dedup, secret)
    accepted = []
    for row in candidates:
        if not verified(row, blocked):
            continue
        if independent_review(row) is not True:
            continue
        if not row.get("logo"):
            continue
        accepted.append(row)
    return publish(raw, accepted, expected_sha, output, connector,
                   deleted=deleted, dedup=dedup, secret=secret, backup_raw=backup_raw)
