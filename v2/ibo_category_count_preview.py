"""Preview category-count corrections for one exact playlist, without writing it."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

from v2.ibo_import_visibility_audit import SUFFIX, audit, record_fields
from v2.playlist_parts_manager import split_records, verified_parts
from v2.channel_command_engine import key

ACTIVE = {key(name) for name in (
    "FAVORİLER", "FAVORİLER 1", "FAVORİLER 2", "ULUSAL-HEPSİ", "SİNEMA",
    "HABER", "SPOR", "BELGESEL", "ÇOCUK", "MÜZİK", "YEREL", "DİNİ",
)}
COUNT_DIGITS = re.compile(r"(?<=\()\d+(?=\)\s*$)")
MAX_BYTES = 64 * 1024 * 1024


def preview(raw, expected_sha256):
    revision = hashlib.sha256(raw).hexdigest()
    if revision != expected_sha256:
        raise ValueError("Current playlist SHA-256 required")
    report = audit(raw)
    if report["malformed_records"]:
        raise ValueError("Fix malformed or ambiguous playlist records before preparing category changes")
    labels = defaultdict(set)
    for record in split_records(raw)[1]:
        fields, _, _ = record_fields(record)
        label = fields[b"group-title"][0].decode("utf-8")
        labels[key(label)].add(label)
    candidates, blocked = [], []
    for identity, row in sorted(report["categories"].items()):
        if row["header_matches_records"] is not False:
            continue
        if identity not in ACTIVE:
            blocked.append({"category": row["label"], "reason": "OUTSIDE_ACTIVE_SCOPE"})
            continue
        if len(labels[identity]) != 1 or len(row["declared_counts"]) != 1:
            blocked.append({"category": row["label"], "reason": "AMBIGUOUS_CATEGORY_LABEL"})
            continue
        label = next(iter(labels[identity]))
        if not SUFFIX.search(label):
            blocked.append({"category": row["label"], "reason": "MISSING_COUNT_SUFFIX"})
            continue
        count = row["file_records"]
        candidates.append({"category": row["label"], "current_label": label,
                           "proposed_label": COUNT_DIGITS.sub(str(count), label),
                           "declared": row["declared_counts"][0], "file_records": count})
    return {"playlist_sha256": revision, "total_file_records": report["total_file_records"],
            "candidates": candidates, "blocked": blocked,
            "existing_format_findings": len(report["format_findings"]), "playlist_modified": False,
            "device_verified": False, "publication_authorized": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("playlist", type=Path)
    parser.add_argument("playlist_sha256")
    parser.add_argument("--parts", required=True, type=Path)
    args = parser.parse_args()
    with args.playlist.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Playlist exceeds the size limit")
    result = preview(raw, args.playlist_sha256)
    restored, manifest = verified_parts(args.parts)
    if raw != restored:
        raise ValueError("Playlist and parts do not reconstruct to identical bytes")
    result["verified_parts"] = len(manifest["entries"])
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
