#!/usr/bin/env python3
"""Offline source-coverage regression comparison; never accesses stream URLs."""
import argparse
import json
import math
from pathlib import Path

def index(report):
    if not isinstance(report, dict) or not isinstance(report.get("source_audit"), list):
        raise ValueError("Invalid source audit report structure")
    result = {}
    for item in report["source_audit"]:
        if not isinstance(item, dict):
            raise ValueError("Invalid source audit entry")
        source = item.get("source")
        if not isinstance(source, str) or not source.strip() or source in result:
            raise ValueError("Missing or duplicate source identifier")
        result[source] = item
    return result

def compare(previous, current, threshold=0.5):
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")
    old, new = index(previous), index(current)
    findings = []
    # Two empty inventories do not establish coverage. Do not let an empty
    # checkpoint or accidentally skipped scan become a successful comparison.
    # A genuinely new nonempty inventory still works with an empty baseline.
    if not old and not new:
        findings.append({"source": None, "reason": "NO_SOURCE_COVERAGE",
                         "previous": 0, "current": 0})
    failure_statuses = frozenset({
        "FETCH_FAILED", "COOLDOWN_PENDING", "TIMEOUT", "DNS_ERROR",
        "CONNECTION_ERROR", "READ_ERROR", "RATE_LIMITED", "SIZE_LIMIT",
        "NOT_CHANNEL_LIST", "EMPTY_OR_NO_RECORDS", "EXTERNAL_API_AUTH_REQUIRED",
        "TRANSPORT_INCOMPLETE", "METADATA_PAGES_PARTIAL",
    })
    # Positive counts on failure or unknown status are not success evidence.
    # Include newly configured sources, not just those in the old report.
    for source in sorted(old.keys() | new.keys()):
        before = old.get(source)
        prior = None if before is None else before.get("distinct_stream_urls", before.get("entries", 0))
        if before is not None and (type(prior) is not int or prior < 0):
            raise ValueError("Invalid previous source count")
        after = new.get(source)
        if after is None:
            findings.append({"source": source, "reason": "SOURCE_MISSING", "previous": prior, "current": None})
            continue
        status = after.get("status")
        if isinstance(status, str) and (status in failure_statuses or status.startswith("HTTP_")):
            findings.append({"source": source, "reason": status, "previous": prior, "current": None})
            continue
        now = after.get("distinct_stream_urls", after.get("entries"))
        if now is not None and (type(now) is not int or now < 0):
            raise ValueError("Invalid source count")
        if status not in ("PARSED_NOT_PLAYBACK_VERIFIED", "METADATA_PARSED"):
            findings.append({"source": source, "reason": "UNVERIFIED_SOURCE_STATUS", "previous": prior, "current": None})
            continue
        if now is None or now == 0:
            findings.append({"source": source, "reason": "EMPTY_OR_NO_RECORDS", "previous": prior, "current": now})
            continue
        if prior and now < prior * threshold:
            findings.append({"source": source, "reason": "SOURCE_DROP", "previous": prior, "current": now})
    return {"previous_sources": len(old), "current_sources": len(new), "findings": findings,
            "status": "REVIEW_REQUIRED" if findings else "NO_LARGE_REGRESSION"}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--threshold", type=float, default=0.5)
    args = parser.parse_args()
    result = compare(json.loads(args.previous.read_text()), json.loads(args.current.read_text()), args.threshold)
    print(json.dumps(result, indent=2))
    if result["findings"]:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
