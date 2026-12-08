"""Strict new-name and trusted publisher logo preparation; no live writes."""
import unicodedata
from v2.owner_name_review import turkish_upper
from v2.owner_metadata_filter import target_channel, excluded_metadata
from v2.package2_evidence import assets, digest_url
from v2.approved_logo_fill import blank_logo_record, approved_entries
from v2.playlist_parts_manager import checksum, split_records
from v2.channel_command_engine import record_url


def clean_new_name(name):
    if not isinstance(name, str) or any(unicodedata.category(c) in {"Cc", "Cf", "Cs"} or c in ',"' for c in name):
        raise ValueError("Unsafe channel display name")
    result = turkish_upper(" ".join(name.split()))
    if not result or len(result) > 160:
        raise ValueError("Invalid channel display name")
    return result


def reviewed_logo(candidate, evidence):
    """Match independent publisher evidence to the exact channel and stream."""
    if not target_channel(candidate) or excluded_metadata(candidate):
        raise ValueError("Channel outside logo scope")
    channel = candidate.get("channel_id")
    if not isinstance(channel, str) or not channel or evidence.get("url_sha256") != digest_url(candidate["url"]):
        raise ValueError("Unbound logo evidence")
    logo = assets(channel, evidence)["logo"]
    if not logo:
        raise ValueError("Verified publisher logo required")
    return logo


def prepare_blank_logos(raw, registry_bytes, expected_sha):
    """Use only the reviewed registry. Keep every other byte unchanged."""
    if checksum(raw) != expected_sha:
        raise ValueError("Stale playlist")
    registry = approved_entries(registry_bytes)
    header, records = split_records(raw)
    from collections import Counter
    counts = Counter(checksum(r) for r in records)
    changed = []
    output = []
    for row in records:
        identity = checksum(row)
        entry = registry.get(identity)
        if entry is None:
            output.append(row)
            continue
        if counts[identity] != 1 or len(changed) >= 250:
            raise ValueError("Ambiguous or oversized logo batch")
        output.append(blank_logo_record(row, entry))
        changed.append(entry["name"])
    result = header + b"".join(output)
    if split_records(result) != (header, output):
        raise ValueError("Record reconstruction failed")
    return result, changed


def prepare_chat_command(client, command, expected_sha, locked, observations, secret, output, *, submit=False):
    """Explicit foreground OWNER command through existing physical preflight.
    Default is check-only; never merges or schedules.
    """
    from v2.owner_physical_pr import publish
    if type(submit) is not bool:
        raise ValueError("Explicit submit flag required")
    return publish(client, command, expected_sha, locked, observations, secret, output, check_only=not submit)
