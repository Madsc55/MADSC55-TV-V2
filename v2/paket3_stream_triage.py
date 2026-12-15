"""Read-only, revision-bound current-stream triage and reviewed alternative ranking."""
from collections import Counter
import math
import re

from v2.playlist_parts_manager import checksum, split_records, category, logical
from v2.active_target_tv_audit import measured_owner_label

SHA = re.compile(r"[0-9a-f]{64}")
QUARANTINE = "⚠️ ÇALIŞMAYANLAR"
PRIORITY = {
    "REVERIFY_AV": 1, "ACCESS_PROTECTED": 2, "RETRY_TRANSPORT": 3,
    "PROGRAM_REVIEW": 4, "OTHER_REVIEW": 5, "QUARANTINE_RESTORE_REVIEW": 6,
    "WORKING_KEEP": 7,
}

def classify(status, attempts):
    codes = {a.get("status", "") for a in attempts}
    if codes & {"HTTP_403", "HTTP_451"} or status == "GEO_BLOCKED_KEEP":
        return "ACCESS_PROTECTED"
    if status in {"PROGRAM_UNVERIFIED", "MULTIPROGRAM_REQUIRES_SELECTION"} or any(
            a.get("multiprogram") for a in attempts):
        return "PROGRAM_REVIEW"
    if status == "INTERMITTENT" or any(
            a.get("video") is True and a.get("audio") is not True for a in attempts):
        return "REVERIFY_AV"
    if status == "WORKING_SAMPLE" and len(attempts) == 2 and all(
            a.get("video") is True and a.get("audio") is True for a in attempts):
        return "WORKING_KEEP"
    if any(c.startswith(("HTTP_", "DNS_", "CONNECTION_", "CONNECT_", "NETWORK_"))
           or c in {"TIMEOUT", "PROBE_ERROR", "DNS_ERROR", "CONNECTION_ERROR",
                    "FETCH_FAILED", "FETCH_ERROR"} for c in codes):
        return "RETRY_TRANSPORT"
    return "OTHER_REVIEW"

def triage(raw, report, expected_sha256):
    if (checksum(raw) != expected_sha256 or report.get("playlist_sha256") != expected_sha256
            or report.get("playlist_modified") is not False):
        raise ValueError("Stale or non-diagnostic report")
    _, records = split_records(raw)
    seen = set()
    queue = []
    for batch in report["results"]:
        attempts = batch["attempts"]
        if not isinstance(attempts, list) or len(attempts) != 2:
            raise ValueError("Expected two audit samples")
        for item in batch["records"]:
            pos = item["position"]
            if type(pos) is not int or not 1 <= pos <= len(records) or pos in seen:
                raise ValueError("Invalid or repeated audit occurrence")
            seen.add(pos)
            record = records[pos-1]
            group = logical(category(record))
            if ("YABANCI" in group.upper() or group in {QUARANTINE, "ANA ARŞİV"}
                    or checksum(record) != item["record_sha256"]
                    or category(record) != item["original_category"]):
                raise ValueError("Protected or mismatched audit occurrence")
            status = item.get("status", item.get("program_sample_status", batch.get("status")))
            kind = classify(status, attempts)
            queue.append(dict(position=pos, record_sha256=checksum(record),
                              audit_status=status, bucket=kind,
                              reasons=sorted({a.get("status", "UNVERIFIED") for a in attempts})))
    if len(seen) != report["selected_records"]:
        raise ValueError("Audit occurrence count mismatch")
    for pos, record in enumerate(records, 1):
        if logical(category(record)) == QUARANTINE:
            queue.append(dict(position=pos, record_sha256=checksum(record),
                              bucket="QUARANTINE_RESTORE_REVIEW", reasons=[]))
    queue.sort(key=lambda row: (PRIORITY[row["bucket"]], row["position"]))
    return dict(playlist_sha256=expected_sha256, queue=queue,
                counts=dict(Counter(row["bucket"] for row in queue)),
                playlist_modified=False, publication_allowed=False,
                automatic_removal_allowed=False, automatic_restore_allowed=False)

def positive_number(value):
    return float(value) if type(value) in (int, float) and math.isfinite(value) and value > 0 else 0

def quality_score(attempts):
    # Two independent AV samples, measured pixels only; unknown dimensions
    # cannot outrank known ones. Use the lower observation conservatively.
    if len(attempts) != 2 or not measured_owner_label(attempts):
        return None
    samples = [a["media_observation"]["sample"]["measurements"] for a in attempts]
    return (min(s["height"] * s["width"] for s in samples),
            min(positive_number(s.get("fps")) for s in samples),
            min(positive_number(s.get("bitrate")) for s in samples))

def rank_reviewed_alternatives(candidates, channel_identity):
    """Only rank independently verified same-publisher feeds; keep all inputs."""
    if not isinstance(channel_identity, str) or not channel_identity.strip():
        raise ValueError("Explicit reviewed channel identity required")
    ranked = []
    kept = []
    seen = set()
    for c in candidates:
        digest = c["record_sha256"]
        if not SHA.fullmatch(digest) or digest in seen:
            raise ValueError("Invalid or duplicate candidate fingerprint")
        seen.add(digest)
        kept.append(digest)
        if (c.get("publisher_identity_verified") is not True
                or c.get("channel_identity") != channel_identity
                or c.get("status") != "WORKING_SAMPLE"
                or classify(c["status"], c["attempts"]) != "WORKING_KEEP"):
            continue
        score = quality_score(c["attempts"])
        if score is not None:
            ranked.append((score, digest))
    ranked.sort(key=lambda pair: (-pair[0][0], -pair[0][1], -pair[0][2], pair[1]))
    return dict(preferred_record_sha256=ranked[0][1] if ranked else None,
                ranked_working=[digest for _, digest in ranked],
                retained_record_sha256=sorted(kept),
                automatic_removal_allowed=False, publication_allowed=False)
