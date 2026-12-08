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
from v2.secure_archive import atomic_write, encrypt, decrypt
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


def run_catalogues(sources, adapters, raw, *, deleted, dedup, secret, checkpoint,
                   decisions, baseline=None, clock=time.time, sleep=time.sleep):
    """All supplied catalogue adapters feed one pool. Never publish from this function.
    The caller supplies reviewed adapters; no provider credentials are stored in reports.
    """
    sources = validate_sources(sources)
    blocked = authenticated_blocks(deleted, dedup, secret)
    if set(adapters) != {s["id"] for s in sources}:
        raise ValueError("Incomplete adapter inventory")
    path = Path(checkpoint)
    if path.name != "common-discovery.enc" or path.is_symlink():
        raise ValueError("Invalid checkpoint path")
    binding = digest(json.dumps(sources, sort_keys=True).encode() + raw +
                     digest(deleted).encode() + digest(dedup).encode())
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
            atomic_write(path, encrypted)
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
    pool, _ = candidate_pool(loaded, raw.decode("utf-8-sig"), scopes, blocked=blocked | rejected)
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
