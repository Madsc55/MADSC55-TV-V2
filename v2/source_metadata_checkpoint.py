"""Resume a manual metadata-only audit of explicitly selected target and diaspora catalogues.

Only catalogue URLs are fetched. Checkpoints contain aggregate metadata, never
stream URLs, authorization decisions, or evidence of playback.
"""
import argparse
from functools import partial
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.error
from urllib.parse import urlsplit

if __package__:
    from .discover import SOURCES, read_source, validate_sources, TARGET
    from .source_loss_audit import compare
    from .discovery_provider_requests import header, provider_rate_limited, retry_not_before
else:
    from discover import SOURCES, read_source, validate_sources, TARGET
    from source_loss_audit import compare
    from discovery_provider_requests import header, provider_rate_limited, retry_not_before


MAX_AGE = 30 * 60
MAX_CHECKPOINT_BYTES = 1024 * 1024
read_catalogue = partial(read_source, retry_rate_limits=False)


def digest(sources):
    canonical = json.dumps(sources, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


# World and Swedish catalogues may contain diaspora records. This is only
# source metadata scope; the existing channel admission policy is unchanged.
AUDIT_SCOPES = frozenset(TARGET | {"SE", "world", "candidate"})


def select_sources(config, ids):
    sources = validate_sources(config["sources"])
    by_id = {source["id"]: source for source in sources}
    if not ids or len(ids) != len(set(ids)) or any(
        name not in by_id or by_id[name].get("kind") != "m3u"
        or by_id[name].get("scope") not in AUDIT_SCOPES for name in ids
    ):
        raise ValueError("Select distinct configured target/diaspora M3U sources")
    # Canonical configuration order lets the same selection resume across calls.
    return [source for source in sources if source["id"] in ids]


def checkpoint_rows(path, sources):
    if not path.exists():
        return {}
    with path.open("rb") as handle:
        raw = handle.read(MAX_CHECKPOINT_BYTES + 1)
    if len(raw) > MAX_CHECKPOINT_BYTES:
        raise ValueError("Source checkpoint exceeds size limit")
    doc = json.loads(raw)
    if (not isinstance(doc, dict) or set(doc) != {"version", "configuration_sha256", "checks"}
            or type(doc["version"]) is not int or doc["version"] != 1
            or doc["configuration_sha256"] != digest(sources) or not isinstance(doc["checks"], dict)):
        raise ValueError("Checkpoint does not match the selected source configuration")
    rows = doc["checks"]
    if not set(rows) <= {source["id"] for source in sources}:
        raise ValueError("Unexpected checkpoint source")
    for row in rows.values():
        if not isinstance(row, dict) or type(row.get("checked_at")) is not int or row["checked_at"] < 0:
            raise ValueError("Invalid checkpoint result")
        if row.get("status") == "METADATA_PARSED":
            if (set(row) != {"status", "checked_at", "entries", "distinct_stream_urls"}
                    or type(row["entries"]) is not int or type(row["distinct_stream_urls"]) is not int
                    or not 1 <= row["distinct_stream_urls"] <= row["entries"]):
                raise ValueError("Invalid checkpoint inventory")
        elif row.get("status") == "FETCH_FAILED":
            if set(row) not in ({"status", "checked_at"}, {"status", "checked_at", "retry_not_before"}):
                raise ValueError("Invalid checkpoint failure")
            if "retry_not_before" in row and (
                    type(row["retry_not_before"]) is not int or row["retry_not_before"] <= row["checked_at"]):
                raise ValueError("Invalid source cooldown")
        else:
            raise ValueError("Invalid checkpoint status")
    return rows


def save(path, doc):
    """Replace only after the new JSON is flushed, so interruption keeps a complete checkpoint."""
    raw = (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(raw) > MAX_CHECKPOINT_BYTES:
        raise ValueError("Source checkpoint exceeds size limit")
    with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent,
                                     prefix=".source-check-", delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
            handle.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def as_report(rows):
    return {"source_audit": [{"source": name, **row} for name, row in rows.items()]}


def source_origin(url):
    parsed = urlsplit(url)
    return parsed.scheme, parsed.hostname, parsed.port or 443


def audit(sources, path, *, baseline=None, reader=read_catalogue, clock=time.time):
    if not isinstance(sources,list) or not sources:
        raise ValueError("Nonempty selected source coverage required")
    path = Path(path)
    if path.suffix != ".json":
        raise ValueError("Use a separate .json checkpoint file")
    reference = {}
    if baseline is not None:
        baseline = Path(baseline)
        if path.resolve() == baseline.resolve() or (
                path.exists() and baseline.exists() and path.samefile(baseline)):
            raise ValueError("The baseline must be a separate saved checkpoint")
        reference = checkpoint_rows(baseline, sources)
        if (set(reference) != {source["id"] for source in sources}
                or any(row["status"] != "METADATA_PARSED" for row in reference.values())):
            raise ValueError("The baseline must contain a successful result for every selected source")
    rows = checkpoint_rows(path, sources)
    origins = {source["id"]: source_origin(source["url"]) for source in sources}
    cooldowns = {}
    for name, row in rows.items():
        origin = origins[name]
        cooldowns[origin] = max(cooldowns.get(origin, 0), row.get("retry_not_before", 0))
    done, resumed, deferred = 0, [], []
    for source in sources:
        name = source["id"]
        prior = rows.get(name, {})
        now = clock()
        if (prior.get("status") == "METADATA_PARSED"
                and 0 <= now - prior["checked_at"] < MAX_AGE
                and (not reference or not compare(
                    as_report({name: reference[name]}), as_report({name: prior}))["findings"])):
            resumed.append(name)
            continue
        origin = origins[name]
        if cooldowns.get(origin, 0) > now:
            deferred.append(name)
            continue
        throttle = None
        try:
            _, entries = reader(source["url"])
            count = len(entries)
            unique = len({entry["url"] for entry in entries})
            if not 1 <= unique <= count:
                raise ValueError("Source has no channel inventory")
            row = {"status": "METADATA_PARSED", "entries": count, "distinct_stream_urls": unique}
        except urllib.error.HTTPError as exc:
            row = {"status": "FETCH_FAILED"}
            try:
                details = {"http_status": exc.code, "http_reason": exc.reason,
                           "retry_after": header(exc, "Retry-After"),
                           "rate_limit_remaining": header(exc, "X-RateLimit-Remaining"),
                           "rate_limit_reset": header(exc, "X-RateLimit-Reset")}
                if provider_rate_limited(details):
                    throttle = details
            finally:
                exc.close()
        except (OSError, ValueError):
            row = {"status": "FETCH_FAILED"}
        finished = clock()
        if throttle is not None:
            cooldowns[origin] = row["retry_not_before"] = retry_not_before(throttle, now=finished)
        rows[name] = dict(row, checked_at=int(finished))
        save(path, {"version": 1, "configuration_sha256": digest(sources), "checks": rows})
        done += 1
    # Do not present an old result as a new observation for a skipped source.
    deferred_set = set(deferred)
    current = as_report({
        name: ({"status": "COOLDOWN_PENDING", "retry_not_before": cooldowns[origins[name]]}
               if name in deferred_set else rows[name])
        for name in origins
    })
    comparison = compare(as_report(reference), current) if reference else None
    dropped = {finding["source"] for finding in comparison["findings"]} if comparison else set()
    failed = {row["source"] for row in current["source_audit"] if row["status"] != "METADATA_PARSED"}
    pending = [source["id"] for source in sources if source["id"] in failed | dropped]
    status = ("RETRY_REQUIRED" if failed else "SOURCE_LOSS_REVIEW_REQUIRED" if dropped
              else "METADATA_COVERAGE_COMPLETE")
    return {"status": status, "checked_this_run": done, "reused_recent_metadata": resumed,
            "retry_sources": pending, "deferred_by_origin_cooldown": deferred, **current, "source_loss_audit": comparison,
            "stream_playback_tested": False, "redistribution_authorization_verified": False}



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", required=True, help="Configured target/diaspora M3U source ID")
    parser.add_argument("--checkpoint", type=Path, required=True, help="Separate local JSON file")
    parser.add_argument("--baseline", type=Path,
                        help="Separate known-good checkpoint for the same selected sources")
    args = parser.parse_args()
    try:
        sources = select_sources(json.loads(SOURCES.read_text(encoding="utf-8")), args.source)
        result = audit(sources, args.checkpoint, baseline=args.baseline)
    except (OSError, ValueError) as exc:
        # OSError messages can contain URLs or local paths; don't print them.
        parser.error(str(exc) if isinstance(exc, ValueError) else "Cannot read or save source audit checkpoint")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result["retry_sources"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
