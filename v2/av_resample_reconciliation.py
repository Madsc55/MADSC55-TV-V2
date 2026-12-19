"""Compare AV audit attempts against the same canonical playlist revision."""

import argparse
import json
from collections import Counter
from pathlib import Path

from v2.active_target_tv_audit import ACTIVE, BACKUP, select, sha
from v2.shared_url_identity import normalized_url


def validated_statuses(raw, report):
    if report["playlist_sha256"] != sha(raw) or report.get("playlist_modified") is not False:
        raise ValueError("Audit does not match the unchanged playlist")
    rows, _ = select(raw)
    expected = {
        row["position"]: (row["record_sha256"], sha(normalized_url(row["url"]).encode()))
        for row in rows
    }
    statuses = {}
    groups = set()
    for group in report["results"]:
        identity = group["url_sha256"]
        if identity in groups or not group["records"]:
            raise ValueError("Empty or repeated audit group")
        groups.add(identity)
        for record in group["records"]:
            position = record["position"]
            if (type(position) is not int or position in statuses
                    or expected.get(position) != (record["record_sha256"], identity)):
                raise ValueError("Audit occurrence does not match the playlist")
            statuses[position] = record["program_sample_status"]
    if statuses.keys() != expected.keys() or report["selected_records"] != len(rows):
        raise ValueError("Incomplete audit coverage")
    return rows, statuses


def compare(raw, first, second):
    rows, before = validated_statuses(raw, first)
    _, after = validated_statuses(raw, second)
    scopes = {}
    for name, categories in (("active", ACTIVE), ("backups", {BACKUP})):
        positions = [row["position"] for row in rows if row["category"] in categories]
        transitions = Counter(f"{before[pos]} -> {after[pos]}" for pos in positions)
        scopes[name] = {
            "records": len(positions),
            "transitions": dict(sorted(transitions.items())),
            "followup_positions": [
                pos for pos in positions if after[pos] != "WORKING_SAMPLE"
            ],
        }
    return {"playlist_sha256": sha(raw), "scopes": scopes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("playlist", type=Path)
    parser.add_argument("first_report", type=Path)
    parser.add_argument("second_report", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.playlist.read_bytes(),
                             json.loads(args.first_report.read_text()),
                             json.loads(args.second_report.read_text())), indent=2))
