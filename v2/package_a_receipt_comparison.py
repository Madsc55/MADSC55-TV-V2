"""Compare two existing, revision-bound Package A receipts without network I/O."""

import argparse
from collections import Counter
import hashlib
import io
import json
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
