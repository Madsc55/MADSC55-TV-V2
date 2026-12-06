"""Resume a manual metadata-only audit of explicitly selected TR/AZ catalogues.

Only catalogue URLs are fetched. Checkpoints contain aggregate metadata, never
stream URLs, authorization decisions, or evidence of playback.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time

if __package__:
    from .discover import SOURCES, read_source, validate_sources
    from .source_loss_audit import compare
else:
    from discover import SOURCES, read_source, validate_sources
    from source_loss_audit import compare


MAX_AGE = 30 * 60


def digest(sources):
    canonical = json.dumps(sources, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def select_sources(config, ids):
    sources = validate_sources(config["sources"])
    by_id = {source["id"]: source for source in sources}
    if not ids or len(ids) != len(set(ids)) or any(
        name not in by_id or by_id[name].get("kind") != "m3u"
        or by_id[name].get("scope") not in {"TR", "AZ"} for name in ids
    ):
        raise ValueError("Select distinct configured TR/AZ M3U sources")
    # Canonical configuration order lets the same selection resume across calls.
    return [source for source in sources if source["id"] in ids]


def checkpoint_rows(path, sources):
    if not path.exists():
        return {}
    doc = json.loads(path.read_text(encoding="utf-8"))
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
        elif row.get("status") != "FETCH_FAILED" or set(row) != {"status", "checked_at"}:
            raise ValueError("Invalid checkpoint status")
    return rows


def save(path, doc):
    """Replace only after the new JSON is flushed, so interruption keeps a complete checkpoint."""
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     prefix=".source-check-", delete=False) as handle:
        temp = Path(handle.name)
        try:
            json.dump(doc, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
            handle.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def as_report(rows):
    return {"source_audit": [{"source": name, **row} for name, row in rows.items()]}


def audit(sources, path, *, baseline=None, reader=read_source, clock=time.time):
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
    done, resumed = 0, []
    for source in sources:
        name = source["id"]
        prior = rows.get(name, {})
        now = int(clock())
        if (prior.get("status") == "METADATA_PARSED"
                and 0 <= now - prior["checked_at"] < MAX_AGE
                and (not reference or not compare(
                    as_report({name: reference[name]}), as_report({name: prior}))["findings"])):
            resumed.append(name)
            continue
        try:
            _, entries = reader(source["url"])
            count = len(entries)
            unique = len({entry["url"] for entry in entries})
            if not 1 <= unique <= count:
                raise ValueError("Source has no channel inventory")
            row = {"status": "METADATA_PARSED", "entries": count, "distinct_stream_urls": unique}
        except (OSError, ValueError):
            row = {"status": "FETCH_FAILED"}
        rows[name] = dict(row, checked_at=int(clock()))
        save(path, {"version": 1, "configuration_sha256": digest(sources), "checks": rows})
        done += 1
    current = as_report({source["id"]: rows[source["id"]] for source in sources})
    comparison = compare(as_report(reference), current) if reference else None
    dropped = {finding["source"] for finding in comparison["findings"]} if comparison else set()
    failed = {name for name, row in rows.items() if row["status"] != "METADATA_PARSED"}
    pending = [source["id"] for source in sources if source["id"] in failed | dropped]
    status = ("RETRY_REQUIRED" if failed else "SOURCE_LOSS_REVIEW_REQUIRED" if dropped
              else "METADATA_COVERAGE_COMPLETE")
    return {"status": status, "checked_this_run": done, "reused_recent_metadata": resumed,
            "retry_sources": pending, **current, "source_loss_audit": comparison,
            "stream_playback_tested": False, "redistribution_authorization_verified": False}



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", required=True, help="Configured TR/AZ M3U source ID")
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
