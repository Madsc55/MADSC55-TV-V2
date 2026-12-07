"""Read-only, SHA-bound display-name review. Never edits the playlist."""
import argparse
from collections import Counter
import json
import unicodedata

from v2.block2_metadata_commands import edit_record
from v2.ibo_import_visibility_audit import record_fields
from channel_command_engine import grouped, key
from playlist_parts_manager import PLAYLIST, checksum

TURKISH_CAPITALS = str.maketrans({"i": "İ", "ı": "I"})


def turkish_upper(name):
    name = unicodedata.normalize("NFC", name)
    return unicodedata.normalize("NFC", name.translate(TURKISH_CAPITALS).upper())


def display_fields(record):
    _, raw_name, findings = record_fields(record)
    name = raw_name.decode("utf-8")
    findings = set(findings)
    if not name.strip():
        findings.add("EMPTY_DISPLAY_NAME")
    if name != name.strip():
        findings.add("SURROUNDING_WHITESPACE")
    if name != unicodedata.normalize("NFC", name):
        findings.add("NON_NFC_DISPLAY_NAME")
    if any(unicodedata.category(char) in {"Cc", "Cf", "Cs"} for char in name):
        findings.add("CONTROL_OR_INVISIBLE_CHARACTER")
    if "," in name:
        findings.add("DISPLAY_COMMA")
    return name, sorted(findings)


def review(raw, *, expected_sha256=None, position=None, uppercase=False):
    playlist_sha = checksum(raw)
    if expected_sha256 is not None and expected_sha256 != playlist_sha:
        raise ValueError("Stale playlist revision")
    if position is not None and expected_sha256 is None:
        raise ValueError("An exact playlist digest is required for a position")
    if uppercase and position is None:
        raise ValueError("Turkish uppercase preview requires one exact position")
    _, buckets, _ = grouped(raw)
    records = buckets.get(key("YEDEKLER"))
    if not records:
        raise ValueError("Missing canonical backup category")
    if position is not None and (type(position) is not int or not 1 <= position <= len(records)):
        raise ValueError("Position is outside YEDEKLER")

    totals = Counter()
    selected = None
    for ordinal, record in enumerate(records, 1):
        try:
            name, findings = display_fields(record)
        except ValueError:
            if ordinal == position:
                raise ValueError("Selected record has an unreadable display name") from None
            name, findings = None, ["UNREADABLE_DISPLAY_NAME"]
        totals.update(findings)
        if ordinal != position:
            continue
        selected = {"position": ordinal, "name": name, "record_sha256": checksum(record),
                    "findings": findings}
        if uppercase:
            # Turkish casing is requested explicitly; this does not establish
            # broadcast language, identity or permission to apply the edit.
            candidate = turkish_upper(name)
            if set(findings) - {"NON_NFC_DISPLAY_NAME"}:
                selected["uppercase_status"] = "FORMAT_REVIEW_REQUIRED"
            elif candidate == name:
                selected["uppercase_status"] = "UNCHANGED"
            else:
                changed = edit_record(record, {"name": candidate})
                selected.update(uppercase_status="PREVIEW_ONLY", preview_name=candidate,
                                preview_record_sha256=checksum(changed))
    return {"playlist_sha256": playlist_sha, "category": "YEDEKLER", "record_count": len(records),
            "finding_counts": dict(sorted(totals.items())), "selected": selected,
            "playlist_changed": False, "broadcast_language_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--position", type=int)
    parser.add_argument("--turkish-uppercase", action="store_true")
    args = parser.parse_args()
    try:
        result = review(PLAYLIST.read_bytes(), expected_sha256=args.expected_sha256,
                        position=args.position, uppercase=args.turkish_uppercase)
    except (OSError, ValueError) as exc:
        parser.error(str(exc) if isinstance(exc, ValueError) else "Cannot read canonical playlist")
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
