#!/usr/bin/env python3
"""Read-only audit of logo-only candidates from an older IBO playlist revision.

No network requests, playlist edits, or automatic logo acceptance.
"""
import argparse
import json
from pathlib import Path
from collections import Counter

from ibo_import_visibility_audit import record_fields


def records(text):
    """Index EXTINF records by stream URL, preserving duplicate URL ambiguity."""
    found = {}
    lines = text.splitlines()
    for index, line in enumerate(lines[:-1]):
        if not line.startswith("#EXTINF:"):
            continue
        url = lines[index + 1].strip()
        if not url.startswith(("https://", "http://")):
            continue
        try:
            fields = record_fields(line.encode("utf-8"))
        except ValueError:
            fields = ({}, b"", {"MALFORMED_EXTINF"})
        found.setdefault(url, []).append(fields)
    return found


def audit(current_text, historical_text):
    current, historical = records(current_text), records(historical_text)
    # A tvg-id repeated on distinct streams cannot establish a unique channel.
    def identity_counts(index):
        return Counter(
            identity.strip().lower()
            for entries in index.values()
            for attrs, _, _ in entries
            for identity in attrs.get(b"tvg-id", ())
            if identity.strip()
        )

    current_ids, historical_ids = identity_counts(current), identity_counts(historical)
    candidates, ambiguous = [], 0
    for url, old_lines in historical.items():
        new_lines = current.get(url, [])
        if not new_lines:
            continue
        if len(old_lines) != 1 or len(new_lines) != 1:
            ambiguous += 1
            continue
        old, old_name, old_findings = old_lines[0]
        new, new_name, new_findings = new_lines[0]
        if old_findings or new_findings:
            ambiguous += 1
            continue
        old_logo = old.get(b"tvg-logo", [b""])[0]
        if not old_logo or new.get(b"tvg-logo", [b""])[0]:
            continue
        old_id, new_id = old.get(b"tvg-id"), new.get(b"tvg-id")
        if not old_id or old_id != new_id or not new_id[0].strip():
            ambiguous += 1
            continue
        identity = new_id[0].strip().lower()
        if current_ids[identity] != 1 or historical_ids[identity] != 1:
            ambiguous += 1
            continue
        old_group = old.get(b"group-title")
        if (not old_group or not old_group[0].strip()
                or old_group != new.get(b"group-title") or old_name.strip() != new_name.strip()):
            ambiguous += 1
            continue
        if not old_logo.startswith(b"https://"):
            ambiguous += 1
            continue
        candidates.append({"tvg_id": new_id[0].decode("utf-8"),
                           "name": new_name.decode("utf-8"),
                           "logo_url": old_logo.decode("utf-8"),
                           "status": "REVIEW_REQUIRED_NOT_VERIFIED"})
    return {"candidate_count": len(candidates),
            "ambiguous_records_skipped": ambiguous,
            "warning": "Historical logos are unverified; do not auto-apply.",
            "candidates": candidates}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--historical", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.current.read_text(encoding="utf-8-sig"),
                           args.historical.read_text(encoding="utf-8-sig")),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
