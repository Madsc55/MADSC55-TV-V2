"""Compare two existing, revision-bound Package A receipts without network I/O."""

import argparse
from collections import Counter
import hashlib
import io
import json
import math
from pathlib import Path
import re
import zipfile


RECEIPT = "active-target-tv-audit.json"
MAX_BYTES = 64 * 1024 * 1024
LOCKS = ("archive_categories_scanned", "turkish_archive_scanned",
         "foreign_archive_scanned", "main_archive_scanned", "playlist_modified",
         "discovery_enabled", "scheduler_enabled", "epg_enabled")


def digest(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
        raise ValueError("Expected lowercase SHA-256")
    return value


def load_receipt(path, expected):
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES or hashlib.sha256(raw).hexdigest() != digest(expected):
        raise ValueError("Receipt ZIP digest or size mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if (len(members) != 1 or members[0].filename != RECEIPT
                or not 0 < members[0].file_size <= MAX_BYTES):
            raise ValueError("Unexpected receipt ZIP contents")
        return json.loads(archive.read(members[0]))


def sample_status(record, attempts):
    selector = record.get("program_number")
    if len(attempts) != 2:
        return "UNVERIFIED"
    observations = []
    for attempt in attempts:
        if selector is not None or attempt.get("multiprogram"):
            if type(selector) is not int or not 1 <= selector <= 65535:
                return "UNVERIFIED"
            matches = [p for p in attempt.get("programs", [])
                       if p.get("program_number") == selector]
            if len(matches) != 1:
                return "UNVERIFIED"
            attempt = matches[0]
        if type(attempt.get("video")) is not bool or type(attempt.get("audio")) is not bool:
            return "UNVERIFIED"
        observations.append((attempt["video"], attempt["audio"]))
    if observations[0] != observations[1]:
        return "VARIABLE"
    return {(True, True): "AUDIO_VIDEO", (True, False): "VIDEO_ONLY",
            (False, True): "AUDIO_ONLY", (False, False): "NO_AUDIO_OR_VIDEO"}[observations[0]]


def inventory(receipt):
    if any(receipt.get(key) is not False for key in LOCKS):
        raise ValueError("Receipt is outside the read-only scope")
    index = {}
    for result in receipt["results"]:
        url = digest(result["url_sha256"])
        for record in result["records"]:
            position, category = record["position"], record["category"]
            if type(position) is not int or position < 1 or position in index:
                raise ValueError("Invalid or repeated record position")
            scope = "YEDEKLER" if category == "yedekler" else "ACTIVE"
            index[position] = ((digest(record["record_sha256"]), url, category,
                                record.get("program_number")), scope,
                               sample_status(record, result["attempts"]))
    if len(index) != receipt["selected_records"]:
        raise ValueError("Incomplete record inventory")
    for scope, key in (("ACTIVE", "active"), ("YEDEKLER", "backups")):
        if sum(row[1] == scope for row in index.values()) != receipt["scope_results"][key]["records"]:
            raise ValueError("Different or incomplete audit scope")
    return index


def _positive(value):
    return type(value) in (float, int) and 0 < value <= 1e12 and math.isfinite(value)


def recent_coverage(receipt, index):
    """Count independently observed evidence without equating samples with uptime."""
    counts = {scope: Counter() for scope in ("ACTIVE", "YEDEKLER")}
    defects = {"BLACK_INTERVAL", "FREEZE_INTERVAL", "SILENCE_INTERVAL"}
    for result in receipt["results"]:
        for record in result["records"]:
            position = record["position"]
            _, scope, _ = index[position]
            row_counts = counts[scope]
            row_counts["records"] += 1
            selector = record.get("program_number")
            distinct = {}
            for attempt in result["attempts"]:
                media = attempt.get("media_observation") or {}
                if selector is None and not attempt.get("multiprogram") and media.get("status") == "SAMPLE_OBSERVED":
                    sample = media.get("sample") or {}
                elif type(selector) is int and media.get("status") == "PROGRAM_SCOPED":
                    matches = [p for p in media.get("programs", []) if p.get("program_number") == selector]
                    sample = matches[0] if len(matches) == 1 else {}
                else:
                    sample = {}
                sha = sample.get("sample_sha256")
                if isinstance(sha, str) and re.fullmatch(r"[a-f0-9]{64}", sha):
                    distinct.setdefault(sha, sample)
            measurements = [s.get("measurements") or {} for s in distinct.values()]
            qualities = [s["sample_quality"] for s in distinct.values()
                         if isinstance(s.get("sample_quality"), dict)
                         and s["sample_quality"].get("decoder_returncode") == 0]
            if any(_positive(m.get("width")) and _positive(m.get("height")) for m in measurements):
                row_counts["resolution_observed"] += 1
            if any(_positive(m.get("fps")) for m in measurements):
                row_counts["fps_observed"] += 1
            if any(_positive(m.get("video_bitrate")) and
                   m.get("bitrate_method") == "video_packet_bytes_per_observed_second" for m in measurements):
                row_counts["packet_bitrate_measured"] += 1
            if any((s.get("speech") or {}).get("turkish_speech_observed") is True for s in distinct.values()):
                row_counts["turkish_speech_hint"] += 1
            if len(distinct) >= 2 and selector is None and result.get("verified_turkish_subtitle_tracks"):
                row_counts["turkish_subtitle_verified_in_samples"] += 1
            if qualities:
                row_counts["quality_sample_observed"] += 1
            if sum(q.get("full_sample") is True for q in qualities) >= 2:
                row_counts["two_full_quality_samples"] += 1
            for flag in defects:
                if any(flag in (q.get("quality_flags") or []) for q in qualities):
                    row_counts[flag] += 1

    publisher_seen = set()
    for row in (receipt.get("publisher_review") or {}).get("records", []):
        position = row["position"]
        if position not in index or position in publisher_seen or row["record_sha256"] != index[position][0][0]:
            raise ValueError("Publisher evidence is not bound to a unique audited record")
        publisher_seen.add(position)
        _, scope, _ = index[position]
        if row.get("status") == "PUBLISHER_LABEL_AND_STREAM_MATCH":
            counts[scope]["publisher_label_and_stream_match"] += 1
            if row.get("published_logo_url_matches") is True:
                counts[scope]["publisher_logo_url_match"] += 1
    return {scope: dict(sorted(values.items())) for scope, values in counts.items()}


def compare(before, after):
    revision = digest(before["playlist_sha256"])
    if revision != after["playlist_sha256"]:
        raise ValueError("Playlist revisions differ")
    old, new = inventory(before), inventory(after)
    if old.keys() != new.keys() or any(old[key][0] != new[key][0] for key in old):
        raise ValueError("Audited record identities differ")
    groups = {key: Counter() for key in ("ACTIVE", "YEDEKLER")}
    for position, (_, scope, status) in old.items():
        groups[scope][f"{status}->{new[position][2]}"] += 1
    return {"playlist_sha256": revision, "matched_records": len(old),
            "transitions": {scope: dict(sorted(counts.items()))
                            for scope, counts in groups.items()},
            "latest_sample_coverage": recent_coverage(after, new),
            "continuous_playback_verified": False,
            "permanent_failure_verified": False, "publication_authorized": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("before_sha256")
    parser.add_argument("after", type=Path)
    parser.add_argument("after_sha256")
    args = parser.parse_args()
    if args.before_sha256 == args.after_sha256:
        parser.error("Two distinct audit ZIP digests are required")
    print(json.dumps(compare(load_receipt(args.before, args.before_sha256),
                             load_receipt(args.after, args.after_sha256)),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
