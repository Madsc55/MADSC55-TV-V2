#!/usr/bin/env python3
"""Reviewable, no-deletion commands for the ONE canonical MADSC55 IBO playlist.

Everything is offline and SHA-locked. It never probes streams or publishes to main.
A GitHub PR must be reviewed and pass required CI before the result is merged.
"""
import argparse
from collections import Counter, OrderedDict
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

from playlist_parts_manager import (
    ROOT, PLAYLIST, PARTS, MANIFEST, MAX_BYTES, split_records, category, checksum, logical, verified_parts,
)

GROUP = re.compile(rb'(group-title\s*=\s*")([^"]*)(")', re.I)
STATUS_PATH = ROOT / "v2/playlists/channel_status.json"
AUTHORIZED = ROOT / "v2/ibo_authorized_change.json"
VALID_ACTIONS = {"move", "copy", "reorder", "archive", "remove", "mark", "recount"}
VALID_STATUSES = {"working", "broken", "unchecked", "unavailable"}
COUNT_SUFFIX = re.compile(r"\s*\(\d+\)\s*$")


def key(label):
    """Identify an existing category despite emoji and stale display counts."""
    label = COUNT_SUFFIX.sub("", label).strip()
    label = re.sub(r"^[^\w]+", "", label).strip()
    return label.casefold()


def record_url(record):
    lines = record.splitlines()
    urls = [line.strip().decode("utf-8") for line in lines[1:]
            if line.strip().startswith((b"http://", b"https://"))]
    if len(urls) != 1:
        raise ValueError("Channel must have exactly one HTTP(S) URL")
    return urls[0]


def record_name(record):
    head = record.split(b"\n", 1)[0].decode("utf-8").rstrip("\r")
    if "," not in head:
        raise ValueError("Channel has no display name")
    return head.rsplit(",", 1)[1].strip()


# Owner policy: every transfer keeps affected archives and backups alphabetical.
# Sorting never changes titles, streams, or unrelated categories.
MANAGED_ARCHIVES = frozenset(key(n) for n in ("ANA ARŞİV", "TÜRK ARŞİVİ"))
ALPHABETICAL_TRANSFER_GROUPS = MANAGED_ARCHIVES | {key("YEDEKLER"), key("YABANCI ARŞİVİ")}
_TURKISH_ORDER = {c: i for i, c in enumerate("abcçdefgğhıijklmnoöpqrsştuüvwxyz")}
_ARCHIVE_DISPLAY = re.compile(rb'^(?:[^",]|"[^"]*")*,(.*)$')


_STATUS_PREFIX = re.compile(r"^[\s❌❎✅🔴🟠🟡🔵🟢🟣🟤⚪⚫🟥🟨🟦\ufe0f]+")


def archive_sort_key(record):
    header = record.split(b"\n", 1)[0].rstrip(b"\r")
    match = _ARCHIVE_DISPLAY.match(header)
    if not match:
        raise ValueError("Archive record has no display name")
    title = _STATUS_PREFIX.sub("", unicodedata.normalize("NFC", match[1].decode("utf-8")))
    title = title.translate(str.maketrans({"I": "ı", "İ": "i"})).casefold()
    tokens = re.findall(r"\d+|[^\W\d_]", title)
    return tuple((0, int(token)) if token.isdecimal() else
                 (1, _TURKISH_ORDER[token]) if token in _TURKISH_ORDER else
                 (2, token) for token in tokens)


def foreign_archive_sort_key(record):
    return archive_sort_key(record)


def category_sort_key(group):
    return archive_sort_key


_REMOVABLE_STATUS_PREFIX = re.compile(r"^(?:[ \t]*[❌❎🔴🟠🟡🔵🟥🟨🟦]\ufe0f?)+[ \t]*")


def remove_display_status_prefix(record):
    head, sep, tail = record.partition(b"\n")
    match = _ARCHIVE_DISPLAY.match(head.rstrip(b"\r"))
    if not match:
        raise ValueError("Missing channel name")
    title = match[1].decode("utf-8")
    cleaned = _REMOVABLE_STATUS_PREFIX.sub("", title)
    if not cleaned.strip():
        raise ValueError("Empty channel name after status removal")
    return head[:match.start(1)] + cleaned.encode("utf-8") + head[match.end(1):] + sep + tail


def clean_and_sort_archive_records(records):
    buckets = {}
    for record in records:
        group = key(category(record))
        if group in ALPHABETICAL_TRANSFER_GROUPS:
            buckets.setdefault(group, []).append(remove_display_status_prefix(record))
    ordered = {group: iter(sorted(rows, key=archive_sort_key)) for group, rows in buckets.items()}
    return [next(ordered[group]) if group in ordered else record
            for record in records for group in [key(category(record))]]


OWNER_FOUR_DUPLICATES_REQUEST = "OWNER_DIRECT_COMMAND: remove one byte-identical copy of each of the four confirmed YEDEKLER duplicates"
OWNER_FOUR_DUPLICATES_NAMES = ["BRÜKSEL TÜRK", "LUYS TV (1080P)", "MinikaGo", "YOL TV"]

def remove_four_exact_backup_duplicates(records):
    """One-time owner scope: exactly four redundant byte-identical records."""
    old_label = "🗂️ YEDEKLER (1379)"
    new_label = "🗂️ YEDEKLER (1375)"
    backups = [r for r in records if key(category(r)) == key("YEDEKLER")]
    if len(backups) != 1379 or any(category(r) != old_label for r in backups):
        raise ValueError("Unexpected backup inventory")
    counts = Counter(backups)
    duplicates = [r for r, count in counts.items() if count > 1]
    if (len(duplicates) != 4 or any(counts[r] != 2 for r in duplicates)
            or Counter(map(record_name, duplicates)) != Counter(OWNER_FOUR_DUPLICATES_NAMES)):
        raise ValueError("Exact duplicate scope changed")
    seen = set()
    output = []
    for r in records:
        if category(r) == old_label:
            if r in seen and r in duplicates:
                continue
            seen.add(r)
            head, sep, tail = r.partition(b"\n")
            head = head.replace(('group-title="' + old_label + '"').encode(),
                                ('group-title="' + new_label + '"').encode(), 1)
            r = head + sep + tail
        output.append(r)
    if len(output) != len(records) - 4:
        raise ValueError("Unexpected deletion count")
    return output


def sort_managed_archive_buckets(buckets, touched):
    for group in MANAGED_ARCHIVES.intersection(touched, buckets):
        buckets[group] = sorted(buckets[group], key=archive_sort_key)


def alphabetize_managed_archives(data):
    header, buckets, _ = grouped(data)
    sort_managed_archive_buckets(buckets, buckets)
    return header + b"".join(record for rows in buckets.values() for record in rows)


def record_tvg_name(record):
    head = record.split(b"\n", 1)[0].decode("utf-8")
    found = re.search(r'tvg-name="([^"]+)"', head, re.I)
    return found.group(1).strip() if found else None


# DISPLAY ONLY: preserve stream URL, logo, tvg-id and all non-backup records.
_BACKUP_RES = re.compile(r"(?<![A-Z0-9])(\d{3,4})\s*([PI])(?![A-Z0-9])")
_BACKUP_QUALITY = re.compile(r"(?<![A-Z0-9])(?:FHD|QHD|UHD|HD|SD|4K|8K)(?![A-Z0-9])")
_BACKUP_TECH = re.compile(r"(?i)\b(?:TEKN[Iİ]K\s*TEST|TECHNICAL\s*TEST|NOT\s*24/7|KANAL\s*K[Iİ]ML[Iİ]G[Iİ]\s*DOGRULANMADI|UNCHECKED)\b")

def format_backup_display(name):
    """Uppercase station name followed only by known resolution and quality."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Empty channel display name")
    name = name.replace("ᶠᴴᴰ", " FHD").replace("ᴴᴰ", " HD").replace("ᵁᴴᴰ", " UHD")
    # Brackets in the source are editorial notes, unless they contain *only*
    # an existing quality or resolution indicator.
    def square(match):
        value = match.group(1).strip().upper()
        if _BACKUP_QUALITY.fullmatch(value) or _BACKUP_RES.fullmatch(value):
            return " " + value + " "
        return " "
    name = re.sub(r"\[([^\]]*)\]", square, name)
    def parentheses(match):
        value = match.group(1).strip().upper()
        if _BACKUP_TECH.search(value):
            return " "
        if _BACKUP_QUALITY.fullmatch(value) or _BACKUP_RES.fullmatch(value):
            return " " + value + " "
        # Country and edition qualifiers can be part of a station's identity.
        return match.group(0)
    name = re.sub(r"\(([^)]*)\)", parentheses, name)
    name = re.sub(r"(?i)\s*(?:-\s*)?(?:NOT\s*24/7|TEKN[Iİ]K\s*TEST[^\r\n]*)\s*$", "", name)
    name = name.upper()
    resolutions = list(_BACKUP_RES.finditer(name))
    resolution = (resolutions[-1].group(1) + resolutions[-1].group(2)) if resolutions else ""
    found_quality = [x.group() for x in _BACKUP_QUALITY.finditer(name)]
    explicit_quality = found_quality[-1] if found_quality else ""
    # Source labels are not measurements. Preserve explicit quality labels only;
    # never derive an additional quality label from an advertised resolution.
    quality = explicit_quality
    base = _BACKUP_QUALITY.sub(" ", _BACKUP_RES.sub(" ", name))
    base = re.sub(r"\s+", " ", base).strip(" \t-|")
    if not base:
        raise ValueError("Channel name would become empty")
    return " ".join(part for part in (base, resolution, quality) if part)

def rename_backup_display(record):
    head, sep, rest = record.partition(b"\n")
    if not sep or b"," not in head:
        raise ValueError("Malformed backup record")
    metadata, comma, old_name = head.rpartition(b",")
    new_name = format_backup_display(old_name.decode("utf-8").strip()).encode("utf-8")
    return metadata + comma + new_name + sep + rest

def set_label(record, label):
    head, sep, tail = record.partition(b"\n")
    found = GROUP.search(head)
    if not found:
        raise ValueError("Channel lacks group-title")
    encoded = label.encode("utf-8")
    return (head[:found.start(2)] + encoded + head[found.end(2):]
            + sep + tail)


def grouped(data):
    header, records = split_records(data)
    buckets = OrderedDict()
    labels = {}
    closed = set()
    previous = None
    for record in records:
        label = category(record)
        ident = key(label)
        if ident != previous:
            if ident in closed:
                raise ValueError("Category sections must be contiguous")
            if previous is not None:
                closed.add(previous)
        buckets.setdefault(ident, []).append(record)
        labels.setdefault(ident, COUNT_SUFFIX.sub("", label).strip())
        previous = ident
    if len(buckets) < 2:
        raise ValueError("Expected existing canonical category structure")
    return header, buckets, labels


def lookup_category(query, buckets):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("An existing category name is required")
    ident = key(query)
    if ident not in buckets:
        raise ValueError("Unknown category: " + query)
    return ident


def resolve_selectors(buckets, command):
    choices = command.get("channels")
    window = command.get("range")
    if window is not None:
        if choices is not None:
            raise ValueError("Specify either range or channels, not both")
        if not isinstance(window, dict) or set(window) != {"start", "end"}:
            raise ValueError("Range must contain start and end")
        first, last = window["start"], window["end"]
        if (type(first) is not int or type(last) is not int
                or first < 1 or last < first or last - first + 1 > 2500):
            raise ValueError("Range must select 1..2500 consecutive channels")
        if not isinstance(command.get("source"), str):
            raise ValueError("Range requires an existing source category")
        choices = [{"position": ordinal} for ordinal in range(first, last + 1)]
    if not isinstance(choices, list) or not choices or len(choices) > 2500:
        raise ValueError("Select between 1 and 2,500 channels")
    selected = []
    seen = set()
    fallback = command.get("source")
    for item in choices:
        selector = {"name": item} if isinstance(item, str) else item
        if not isinstance(selector, dict) or set(selector)-{"category","name","position","url"}:
            raise ValueError("Bad channel selector")
        src = selector.get("category", fallback)
        filters = [name for name in ("name", "position", "url") if name in selector]
        if len(filters) != 1:
            raise ValueError("Select by exactly one of name, position or URL")
        field = filters[0]
        if field == "position":
            if src is None or type(selector[field]) is not int or selector[field] < 1:
                raise ValueError("Ordinal requires category and positive integer")
            src_key = lookup_category(src, buckets)
            ordinal = selector[field]
            matches = [(src_key, ordinal, buckets[src_key][ordinal - 1])] if ordinal <= len(buckets[src_key]) else []
        else:
            if src is not None:
                src_key = lookup_category(src, buckets)
                candidates = [(src_key, n, record) for n, record in enumerate(buckets[src_key], 1)]
            else:
                candidates = [(group, n, record)
                              for group, records in buckets.items()
                              for n, record in enumerate(records, 1)]
            matches = []
        if field == "name":
            phrase = selector[field]
            if not isinstance(phrase, str) or not phrase.strip():
                raise ValueError("Invalid channel name")
            matches = [part for part in candidates
                       if phrase.casefold().strip() in
                       (record_name(part[2]).casefold(), (record_tvg_name(part[2]) or "").casefold())]
        elif field == "url":
            if not isinstance(selector[field], str) or not selector[field]:
                raise ValueError("Invalid exact URL selector")
            matches = [part for part in candidates if record_url(part[2]) == selector[field]]
        if len(matches) != 1:
            raise ValueError("Channel selection must match exactly one record: " + repr(selector))
        group, number, record = matches[0]
        ident = (group, number)
        if ident in seen:
            raise ValueError("Duplicate channel selection")
        seen.add(ident)
        selected.append((group, number, record))
    return selected


def _retag_and_recount(buckets, labels, *, groups=None):
    counts = {group: len(records) for group, records in buckets.items()}
    if any(not count for count in counts.values()):
        raise ValueError("Empty categories are forbidden: keep category inventory")
    out = []
    for group, records in buckets.items():
        if groups is not None and group not in groups:
            out.extend(records)
            continue
        label = labels[group] + " (" + str(counts[group]) + ")"
        out.extend(set_label(record, label) for record in records)
    return out, counts


def move_backup_archive_batch(data, command, statuses):
    """Apply one revision-bound move to two archives without adding duplicates."""
    fields = {"action", "archive_moves", "owner_override", "request",
              "expected_sha256", "expected_git_blob_sha"}
    if (set(command) != fields or command["action"] != "move"
            or command["owner_override"] is not True
            or not command["request"].startswith("OWNER_DIRECT_COMMAND:")):
        raise ValueError("Explicit scoped OWNER move required")
    bind_git_blob_revision(data, command)
    header, buckets, labels = grouped(data)
    original_counts = {k: len(v) for k, v in buckets.items()}
    source = lookup_category("YEDEKLER", buckets)
    targets = {lookup_category(n, buckets) for n in ("YABANCI ARŞİVİ", "TÜRK ARŞİVİ")}
    moves = command["archive_moves"]
    if not isinstance(moves, list) or not 1 <= len(moves) <= 2500:
        raise ValueError("Invalid archive move count")
    def ident(record):
        return record_name(record).casefold(), record_url(record)
    selected, target_by_id = [], {}
    for move in moves:
        if not isinstance(move, dict) or set(move) != {"position", "name", "target"}:
            raise ValueError("Invalid archive move entry")
        target = lookup_category(move["target"], buckets)
        pos = move["position"]
        if target not in targets or type(pos) is not int or not 1 <= pos <= len(buckets[source]):
            raise ValueError("Invalid archive move destination or position")
        record = buckets[source][pos-1]
        identity = ident(record)
        if record_name(record) != move["name"] or identity in target_by_id:
            raise ValueError("Archive move identity changed or was selected twice")
        selected.append((record, target))
        target_by_id[identity] = record
    touched = {source, *(target for _, target in selected)}
    for group, records in buckets.items():
        updated = []
        for record in records:
            original = target_by_id.get(ident(record))
            if original is None:
                updated.append(record)
                continue
            if len(record.splitlines()) != 2 or len(original.splitlines()) != 2:
                if set_label(record, "") != set_label(original, ""):
                    raise ValueError("Duplicate stream has different playback options")
            touched.add(group)
        buckets[group] = updated
    for record, target in selected:
        buckets[target].append(set_label(record, labels[target]))
    for group in ALPHABETICAL_TRANSFER_GROUPS & touched:
        buckets[group].sort(key=category_sort_key(group))
    rebuilt, counts = _retag_and_recount(buckets, labels, groups=touched)
    if any(n != 1 for n in Counter(ident(r) for r in rebuilt if ident(r) in target_by_id).values()):
        raise ValueError("Moved stream did not remain unique")
    return header + b"".join(rebuilt), dict(statuses or {}), {
        "action": "move", "selected": [record_name(r) for r, _ in selected],
        "before": {labels[k]: n for k, n in original_counts.items()},
        "after": {labels[k]: n for k, n in counts.items()},
        "before_total": sum(original_counts.values()), "after_total": sum(counts.values()),
        "duplicates_consolidated": sum(original_counts.values()) - sum(counts.values()),
    }


def replay_measured_names(data, command, statuses):
    from v2.owner_physical_pr import MEASURED_COMMAND, MEASURED_BASE_SHA, MEASURED_RESULT_SHA

    changes = command["measured_names"]
    if (set(command) != {"action", "request", "owner_override", "expected_sha256",
                         "expected_git_blob_sha", "measured_names"}
            or command["request"] != "OWNER_DIRECT_COMMAND:" + MEASURED_COMMAND
            or command["action"] != "metadata" or command["owner_override"] is not True
            or command["expected_sha256"] != MEASURED_BASE_SHA
            or not isinstance(changes, list) or len(changes) != 441):
        raise ValueError("Invalid measured metadata authorization")
    bind_git_blob_revision(data, command)
    header, records = split_records(data)
    selected = []
    previous = 0
    for change in changes:
        if not isinstance(change, dict) or set(change) != {"position", "name"}:
            raise ValueError("Invalid measured name entry")
        pos, name = change["position"], change["name"]
        if (type(pos) is not int or not previous < pos <= len(records)
                or not isinstance(name, str) or not 0 < len(name) <= 300
                or any(ord(c) < 32 or c in '<>,"' for c in name)):
            raise ValueError("Invalid measured name or position")
        previous = pos
        head, sep, body = records[pos - 1].partition(b"\n")
        display = _ARCHIVE_DISPLAY.fullmatch(head)
        if not display:
            raise ValueError("Invalid measured EXTINF")
        attrs = head[:display.start(1) - 1]
        value = name.encode("utf-8")
        field = b'tvg-name="' + value + b'"'
        attrs, count = re.subn(rb'(?<!\S)tvg-name="[^"\r\n]*"', lambda _: field, attrs)
        if not count:
            attrs += b" " + field
        records[pos - 1] = attrs + b"," + value + sep + body
        selected.append(name)
    result = header + b"".join(records)
    if checksum(result) != MEASURED_RESULT_SHA:
        raise ValueError("Measured metadata replay differs from approved export")
    return result, dict(statuses or {}), dict(action="metadata", selected=selected,
        before_total=len(records), after_total=len(records), deleted=0)


BATCH_OPERATIONS = frozenset({"copy", "move", "reorder"})
BATCH_FIELDS = {"action", "source", "target", "channels", "range", "position"}
BATCH_ENVELOPE = {"action", "commands", "expected_git_blob_sha", "expected_sha256",
                  "request", "owner_override"}


class BatchCommandError(ValueError):
    """Safe diagnostic: never contains a selector, channel URL or input value."""


def protected_batch_category(label):
    from v2.owner_universal_engine import canonical_alias, group_key
    return isinstance(label, str) and canonical_alias(group_key(label)) in {
        "yabanci arsivi", "calismayanlar"}


def allowed_batch_command(command):
    if isinstance(command,dict) and command.get("action") in {"rename","logo"}:
        # Metadata steps bind exact intermediate occurrence, not caller proof.
        value="new_name" if command["action"]=="rename" else "new_logo"
        return (set(command)=={"action","source","position","expected_name","expected_record_sha256",value}
                and isinstance(command["source"],str) and key(command["source"]) in RENAME_ACTIVE_GROUPS
                and type(command["position"]) is int and command["position"]>0
                and isinstance(command["expected_name"],str) and bool(command["expected_name"].strip())
                and isinstance(command["expected_record_sha256"],str)
                and bool(re.fullmatch(r"[a-f0-9]{64}",command["expected_record_sha256"]))
                and isinstance(command[value],str))
    if (not isinstance(command, dict) or not set(command) <= BATCH_FIELDS
            or not isinstance(command.get("action"), str)
            or command["action"] not in BATCH_OPERATIONS
            or not isinstance(command.get("source"), str) or not command["source"].strip()
            or protected_batch_category(command["source"])
            or protected_batch_category(command.get("target"))):
        return False
    if command["action"] != "reorder" and not isinstance(command.get("target"), str):
        return False
    if "channels" in command:
        choices = command["channels"]
        if (not isinstance(choices, list)
                or not all(isinstance(choice, str) or
                           (isinstance(choice, dict) and set(choice) in ({"name"}, {"position"}))
                           for choice in choices)):
            return False
    return True


def validate_batch_commands(commands):
    if not isinstance(commands, list) or not 2 <= len(commands) <= 10:
        raise BatchCommandError("Ordered OWNER batch requires 2 to 10 commands")
    for index, command in enumerate(commands, 1):
        if not allowed_batch_command(command):
            raise BatchCommandError(f"Unsupported ordered OWNER preview command at step {index}; "
                                    "only move, copy, reorder and exact rename/logo are supported")


def operate_batch(data, command, statuses=None):
    """Replay all steps in memory; publish only the exact final validated result."""
    if (set(command) - BATCH_ENVELOPE or command.get("owner_override") is not True
            or not isinstance(command.get("expected_git_blob_sha"), str)
            or not re.fullmatch(r"[0-9a-f]{40}", command["expected_git_blob_sha"])
            or not isinstance(command.get("request"), str)
            or not command["request"].startswith("OWNER_DIRECT_COMMAND:")
            or not command["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()):
        raise BatchCommandError("Exact revision and explicit OWNER batch authorization required")
    try:
        bound = bind_git_blob_revision(data, command)
    except ValueError:
        raise BatchCommandError("Stale or invalid playlist revision") from None
    if bound.get("expected_sha256") != checksum(data):
        raise BatchCommandError("Stale playlist revision")
    validate_batch_commands(command.get("commands"))
    before_header, before_rows = split_records(data)
    def protected_rows(raw):
        return [record for record in split_records(raw)[1]
                if protected_batch_category(category(record))]
    protected = protected_rows(data)
    working, current_status = data, dict(statuses or {})
    selected, steps = [], []
    for index, step in enumerate(command["commands"], 1):
        try:
            exact = {**step, "request": command["request"], "expected_sha256": checksum(working)}
            metadata = step["action"] in {"rename","logo"}
            if metadata:
                exact.update(owner_override=True,expected_git_blob_sha=hashlib.sha1(
                    b"blob "+str(len(working)).encode("ascii")+b"\0"+working).hexdigest())
            updated, next_status, report = operate(working, exact, current_status)
            prior = Counter(set_label(record,"") for record in split_records(working)[1])
            after = Counter(set_label(record,"") for record in split_records(updated)[1])
            removed, added = prior-after, after-prior
            if metadata:
                if (sum(removed.values())!=sum(added.values()) or sum(removed.values())>1
                        or Counter(record_url(r) for r in removed.elements())!=
                           Counter(record_url(r) for r in added.elements())):
                    raise BatchCommandError("Metadata step changed more than one exact stream occurrence")
            elif removed:
                raise BatchCommandError("Transfer step would lose existing record bytes")
        except (ValueError, TypeError, KeyError, IndexError, UnicodeError):
            raise BatchCommandError(f"OWNER batch step {index} rejected by existing command validation") from None
        if protected_rows(updated) != protected or next_status != current_status:
            raise BatchCommandError(f"OWNER batch step {index} would change protected records or status")
        selected.extend(report["selected"])
        if len(selected) > 2000:
            raise BatchCommandError("OWNER batch exceeds authorization receipt limit")
        steps.append({"step": index, "action": step["action"],
                      "before_total": report["before_total"], "after_total": report["after_total"]})
        working, current_status = updated, next_status
    after_header, after_rows = split_records(working)
    originals = Counter(set_label(record, "") for record in before_rows)
    final = Counter(set_label(record, "") for record in after_rows)
    if (before_header != after_header or (b"\r" in working and b"\r" not in data)
            or (not any(step["action"] in {"rename","logo"} for step in command["commands"])
                and any(final[record] < n for record, n in originals.items()))):
        raise BatchCommandError("OWNER batch would lose original records or change the header")
    return working, current_status, {
        "action": "batch", "selected": selected, "steps": steps,
        "before_total": len(before_rows), "after_total": len(after_rows), "deleted": 0,
    }


RENAME_FIELDS = {"action", "source", "position", "expected_name", "new_name",
                 "expected_record_sha256", "expected_git_blob_sha", "expected_sha256",
                 "request", "owner_override"}
RENAME_ACTIVE_GROUPS = frozenset(key(n) for n in (
    "FAVORİLER", "FAVORİLER 1", "FAVORİLER 2", "ULUSAL-HEPSİ",
    "SİNEMA", "HABER", "SPOR", "BELGESEL", "ÇOCUK", "MÜZİK", "YEREL", "DİNİ",
))


def operate_display_rename(data, command, statuses=None):
    """Explicit, single-occurrence display label edit; never change stream identity."""
    from v2.block2_metadata_commands import edit_record
    from v2.owner_metadata_filter import excluded_record
    from v2.package4_owner_metadata import clean_new_name
    if (set(command) != RENAME_FIELDS or command.get("owner_override") is not True
            or not isinstance(command.get("request"), str)
            or not command["request"].startswith("OWNER_DIRECT_COMMAND:")
            or not command["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()
            or not isinstance(command.get("expected_git_blob_sha"), str)
            or not re.fullmatch(r"[a-f0-9]{40}", command["expected_git_blob_sha"])
            or not isinstance(command.get("expected_record_sha256"), str)
            or not re.fullmatch(r"[a-f0-9]{64}", command["expected_record_sha256"])):
        raise BatchCommandError("Rename requires exact OWNER, playlist and record evidence")
    try:
        bind_git_blob_revision(data, command)
    except ValueError:
        raise BatchCommandError("Rename playlist revision mismatch") from None
    source = command.get("source")
    position = command.get("position")
    # Only current active categories. Backups and archives need independently
    # established target scope; this label-only command does not classify them.
    if (not isinstance(source, str) or key(source) not in RENAME_ACTIVE_GROUPS
            or type(position) is not int or position < 1):
        raise BatchCommandError("Rename requires an exact active category occurrence")
    header, rows = split_records(data)
    indices = [i for i, record in enumerate(rows) if key(category(record)) == key(source)]
    if position > len(indices):
        raise BatchCommandError("Rename occurrence not found")
    index = indices[position - 1]
    old = rows[index]
    evidence = command["expected_record_sha256"]
    if checksum(old) != evidence or sum(checksum(record) == evidence for record in rows) != 1:
        raise BatchCommandError("Rename record evidence changed or is ambiguous")
    if excluded_record(old):
        raise BatchCommandError("Rename record is excluded from manual target scope")
    head = old.partition(b"\n")[0].rstrip(b"\r")
    match = _ARCHIVE_DISPLAY.fullmatch(head)
    if not match:
        raise BatchCommandError("Rename record has an invalid display title")
    old_name = match[1].decode("utf-8")
    if not old_name.strip() or "://" in old_name or command["expected_name"] != old_name:
        raise BatchCommandError("Rename existing display name does not match")
    try:
        new_name = clean_new_name(command["new_name"])
    except (ValueError, TypeError):
        raise BatchCommandError("Rename new display name is invalid") from None
    if "://" in new_name or excluded_record(edit_record(old, {"name": new_name})):
        raise BatchCommandError("Rename new display name is outside target scope")
    changed = edit_record(old, {"name": new_name})
    if (record_url(changed) != record_url(old)
            or category(changed) != category(old)
            or changed.partition(b"\n")[2] != old.partition(b"\n")[2]):
        raise BatchCommandError("Rename would change stream or non-title bytes")
    report = {"action": "rename", "selected": [old_name], "before_total": len(rows),
              "after_total": len(rows), "deleted": 0}
    if changed == old:
        return data, dict(statuses or {}), report
    updated = list(rows)
    updated[index] = changed
    result = header + b"".join(updated)
    if split_records(result) != (header, updated) or (b"\r" in result and b"\r" not in data):
        raise BatchCommandError("Rename record reconstruction failed")
    return result, dict(statuses or {}), report



LOGO_FIELDS = (RENAME_FIELDS - {"new_name"}) | {"new_logo"}
LOGO_IDENTITY_REGISTRY = ROOT / "v2/approved_logo_sources.json"


def valid_owner_logo_url(value):
    """Check only a single literal HTTPS asset URL; never resolve or fetch it."""
    from urllib.parse import urlsplit
    from v2.stage1_metadata_refresh import public_asset
    if (not isinstance(value, str) or not value.startswith("https://")
            or len(value) > 2048 or any(ord(c) < 33 or ord(c) > 126 for c in value)
            or any(c in value for c in '\\\"<>|,;')
            or "://" in value[len("https://"):]
            or re.search(r"%(?![0-9a-fA-F]{2})|%(?:0[0-9a-fA-F]|1[0-9a-fA-F]|7[fF])", value)
            or not public_asset(value)):
        return False
    try:
        parsed = urlsplit(value)
        # Disallow userinfo, malformed hostnames and ambiguous host spellings.
        host = parsed.hostname or ""
        return (parsed.username is None and parsed.password is None
                and parsed.netloc.lower() in {host.lower(), host.lower() + ":443"}
                and len(host) <= 253 and "." in host
                and all(re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label)
                        for label in host.split(".")))
    except ValueError:
        return False


def require_logo_identity(record, name):
    """Consume only existing reviewed local evidence; category/name hints are not proof."""
    from v2.approved_logo_fill import approved_entries, match_approved_logo
    from v2.discover import entries, excluded_claim, turkish_candidate
    from v2.owner_metadata_filter import target_channel
    try:
        parsed = list(entries(record.decode("utf-8")))
        if (len(parsed) != 1 or excluded_claim(parsed[0])
                or parsed[0]["url"] != record_url(record)):
            raise ValueError("Invalid metadata")
        if ((parsed[0].get("country") or parsed[0].get("language"))
                and not turkish_candidate(parsed[0], "candidate")):
            raise ValueError("Non-target metadata")
        registry = approved_entries(LOGO_IDENTITY_REGISTRY.read_bytes())
        entry = match_approved_logo(record, registry)
        url_sha = checksum(record_url(record).encode())
        # Exact reviewed name and stream, even after a label-only logo replacement.
        # Any contradictory identity at the same stream URL makes proof ambiguous.
        claims = [row for row in registry.values() if row["url_sha256"] == url_sha]
        if (not entry or entry["url_sha256"] != url_sha or entry["name"] != name
                or not target_channel(entry) or not claims
                or any(row["name"] != name or row["country"] != entry["country"]
                       or row["languages"] != entry["languages"] for row in claims)):
            raise ValueError("Unbound or conflicting proof")
    except (OSError, ValueError, TypeError, KeyError, UnicodeError):
        raise BatchCommandError("Doğrulanmış kanal kimliği kanıtı yok") from None


def operate_logo_change(data, command, statuses=None):
    """Edit one verified target record's logo only; no network, no input-defined proof."""
    from v2.approved_logo_fill import HEADER
    from v2.block2_metadata_commands import EXTINF_HEADER
    from v2.ibo_import_visibility_audit import ATTRIBUTE
    from v2.owner_metadata_filter import excluded_record
    if (set(command) != LOGO_FIELDS or command.get("owner_override") is not True
            or not isinstance(command.get("request"), str)
            or not command["request"].startswith("OWNER_DIRECT_COMMAND:")
            or not command["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()
            or not isinstance(command.get("expected_git_blob_sha"), str)
            or not re.fullmatch(r"[a-f0-9]{40}", command["expected_git_blob_sha"])
            or not isinstance(command.get("expected_record_sha256"), str)
            or not re.fullmatch(r"[a-f0-9]{64}", command["expected_record_sha256"])):
        raise BatchCommandError("Logo requires exact OWNER, playlist and record evidence")
    bind_git_blob_revision(data, command)
    if not valid_owner_logo_url(command["new_logo"]):
        raise BatchCommandError("Logo requires one valid HTTPS asset URL")
    source, position = command["source"], command["position"]
    if (not isinstance(source, str) or key(source) not in RENAME_ACTIVE_GROUPS
            or type(position) is not int or position < 1):
        raise BatchCommandError("Logo requires an exact active category occurrence")
    header, rows = split_records(data)
    indices = [i for i, record in enumerate(rows) if key(category(record)) == key(source)]
    if position > len(indices):
        raise BatchCommandError("Logo occurrence not found")
    index = indices[position - 1]
    old = rows[index]
    evidence = command["expected_record_sha256"]
    if checksum(old) != evidence or sum(checksum(record) == evidence for record in rows) != 1:
        raise BatchCommandError("Logo record evidence changed or is ambiguous")
    if excluded_record(old):
        raise BatchCommandError("Logo record is excluded from manual target scope")
    head, sep, body = old.partition(b"\n")
    match = EXTINF_HEADER.fullmatch(head)
    if not sep or not match or not HEADER.fullmatch(match[1]):
        raise BatchCommandError("Logo record has an invalid EXTINF header")
    meta, label = match.groups()
    old_name = label.decode("utf-8")
    if not old_name.strip() or "://" in old_name or old_name != command["expected_name"]:
        raise BatchCommandError("Logo existing display name does not match")
    attrs = list(ATTRIBUTE.finditer(meta))
    names = [m[1].lower() for m in attrs]
    if len(set(names)) != len(names) or b"group-title" not in names:
        raise BatchCommandError("Logo record has ambiguous metadata")
    require_logo_identity(old, old_name)
    new_logo = command["new_logo"].encode("ascii")
    existing = [m for m in attrs if m[1].lower() == b"tvg-logo"]
    if existing:
        m = existing[0]
        changed_meta = meta[:m.start(2)] + new_logo + meta[m.end(2):]
    else:
        changed_meta = meta + b' tvg-logo="' + new_logo + b'"'
    changed = changed_meta + b"," + label + sep + body
    if (record_url(changed) != record_url(old) or category(changed) != category(old)
            or changed.partition(b"\n")[2] != body):
        raise BatchCommandError("Logo would change non-logo bytes")
    report = {"action": "logo", "selected": [old_name], "before_total": len(rows),
              "after_total": len(rows), "deleted": 0}
    if changed == old:
        return data, dict(statuses or {}), report
    updated = list(rows)
    updated[index] = changed
    result = header + b"".join(updated)
    if split_records(result) != (header, updated) or (b"\r" in result and b"\r" not in data):
        raise BatchCommandError("Logo record reconstruction failed")
    return result, dict(statuses or {}), report



URL_CHANGE_FIELDS = (RENAME_FIELDS - {"new_name"}) | {"new_url"}


def _validate_url_occurrence(data, command):
    """Only validate a request; the authenticated URL evidence is not available here.

    A replacement stream is not a label edit. Never infer channel identity
    from its name, accept user-supplied archive proof, or publish a new URL
    without the existing authenticated transaction/evidence chain. That chain
    is deliberately not connected to the chat replay in this change.
    """
    from urllib.parse import urlsplit
    from v2.owner_metadata_filter import excluded_record, valid_stream_url
    from v2.shared_url_identity import normalized_url

    if (set(command) != URL_CHANGE_FIELDS or command.get("owner_override") is not True
            or not isinstance(command.get("request"), str)
            or not command["request"].startswith("OWNER_DIRECT_COMMAND:")
            or not command["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()
            or not isinstance(command.get("expected_git_blob_sha"), str)
            or not re.fullmatch(r"[a-f0-9]{40}", command["expected_git_blob_sha"])
            or not isinstance(command.get("expected_record_sha256"), str)
            or not re.fullmatch(r"[a-f0-9]{64}", command["expected_record_sha256"])):
        raise BatchCommandError("URL change requires exact OWNER, playlist and record evidence")
    bind_git_blob_revision(data, command)
    source, position = command["source"], command["position"]
    if (not isinstance(source, str) or key(source) not in RENAME_ACTIVE_GROUPS
            or type(position) is not int or position < 1):
        raise BatchCommandError("URL change requires an exact active category occurrence")
    _, rows = split_records(data)
    indices = [i for i, record in enumerate(rows) if key(category(record)) == key(source)]
    if position > len(indices):
        raise BatchCommandError("URL change occurrence not found")
    index = indices[position - 1]
    old = rows[index]
    evidence = command["expected_record_sha256"]
    if checksum(old) != evidence or sum(checksum(record) == evidence for record in rows) != 1:
        raise BatchCommandError("URL change record evidence changed or is ambiguous")
    if excluded_record(old):
        raise BatchCommandError("URL change record is excluded from manual target scope")
    head = old.partition(b"\n")[0].rstrip(b"\r")
    match = _ARCHIVE_DISPLAY.fullmatch(head)
    if (not match or not match[1].strip() or
            match[1].decode("utf-8") != command["expected_name"]):
        raise BatchCommandError("URL change existing display name does not match")
    value = command["new_url"]
    if (not isinstance(value, str) or not value.startswith(("http://", "https://"))
            or len(value) > 8192 or any(ord(c) < 33 or ord(c) > 126 for c in value)
            or any(c in value for c in '\\\"<>|')
            or "://" in value.split("://", 1)[-1]
            or not valid_stream_url(value) or urlsplit(value).fragment):
        raise BatchCommandError("URL change requires one valid HTTP(S) stream URL")
    identity = normalized_url(value)
    if identity is None:
        raise BatchCommandError("URL change requires one valid HTTP(S) stream URL")
    # Read every category including archives and backups. Do not silently skip
    # malformed rows when assessing duplicates. No URL is emitted in errors.
    try:
        identities = [normalized_url(record_url(record)) for record in rows]
    except (ValueError, UnicodeError):
        raise BatchCommandError("URL inventory could not be verified") from None
    if any(other == identity for i, other in enumerate(identities) if i != index):
        raise BatchCommandError("Mükerrer yayın URL'si")
    if any(other is None for other in identities):
        raise BatchCommandError("URL inventory could not be verified")
    return index, old


def validate_pending_url_change(data, command):
    _validate_url_occurrence(data, command)
    # Even a syntactically valid, unique address is insufficient. Keep the
    # existing archive and same-channel acceptance requirements fail-closed.
    # No command receipt, output playlist or proposal branch is generated.
    raise BatchCommandError("Doğrulanmış kanal kimliği ve arşiv kanıtı yok; URL değiştirilmedi")


def operate(data, command, statuses=None):
    """Return (new_playlist_bytes, new_statuses, report). No I/O or writes."""
    if not isinstance(command, dict):
        raise ValueError("Command must be a JSON object")
    if command.get("expected_sha256") != checksum(data):
        raise ValueError("Playlist SHA changed; refuse stale operation")
    action = command.get("action")
    if action == "batch":
        return operate_batch(data, command, statuses)
    if action == "rename":
        return operate_display_rename(data, command, statuses)
    if action == "logo":
        return operate_logo_change(data, command, statuses)
    if action == "url":
        validate_pending_url_change(data, command)
    if "measured_names" in command:
        return replay_measured_names(data, command, statuses)
    if "archive_moves" in command:
        return move_backup_archive_batch(data, command, statuses)
    if "repair_exact_backup_display_metadata" in command:
        if (action != "metadata" or command["repair_exact_backup_display_metadata"] is not True
                or command.get("owner_override") is not True
                or command.get("request") != "OWNER_DIRECT_COMMAND: İBO Player isimsiz CBC SPORT, V TV (720P), XEZER TV kayıtlarına yalnızca mevcut görünen adlarını tvg-name olarak ekle; URL ve diğer kayıtları koru."
                or set(command) != {"action", "repair_exact_backup_display_metadata", "owner_override",
                                    "request", "expected_git_blob_sha", "expected_sha256"}):
            raise ValueError("Exact owner authorization required for display metadata repair")
        header, records = split_records(data)
        names = ["CBC SPORT","V TV (720P)","XEZER TV"]
        urls = ["https://cbcsports-live.lg.mncdn.com/cbcsports_live/cbcsports/playlist.m3u8","https://serdar.tiviplayer.com/player/m3u8/65aae71c9b93f0965aaed3a92660d98b/65aae71c9b93f0965aaed3a92660d98b.m3u8","https://xezer.tvstream.az/hls/stream/index.m3u8"]
        targets = dict(zip(urls, names))
        changed = []
        updated = []
        for record in records:
            if key(category(record)) != key("YEDEKLER"):
                updated.append(record)
                continue
            url = record_url(record)
            if url not in targets:
                updated.append(record)
                continue
            head, sep, tail = record.partition(b"\n")
            name = targets[url]
            if (category(record) != "🗂️ YEDEKLER (1371)" or record_name(record) != name
                    or b'tvg-name=' in head or not head.startswith(b"#EXTINF:-1 ") or not sep):
                raise ValueError("Exact display metadata scope changed")
            updated.append(head.replace(b"#EXTINF:-1 ", ('#EXTINF:-1 tvg-name="' + name + '" ').encode("utf-8"), 1) + sep + tail)
            changed.append(name)
        if changed != names:
            raise ValueError("Expected exactly three ordered metadata repairs")
        return header + b"".join(updated), dict(statuses or {}), {
            "action": action, "selected": names,
            "before_total": len(records), "after_total": len(updated), "deleted": 0,
        }
    if "remove_exact_backup_case_copies" in command:
        if (action != "remove" or command["remove_exact_backup_case_copies"] is not True
                or command.get("owner_override") is not True
                or command.get("request") != "OWNER_DIRECT_COMMAND: YEDEKLER grubundaki A SPOR, HT SPOR ve SPORTS TV büyük harfli üç URL kopyasını kalıcı sil; küçük harfli URL kayıtlarını koru."
                or set(command) != {"action", "remove_exact_backup_case_copies", "owner_override",
                                    "request", "expected_git_blob_sha", "expected_sha256"}):
            raise ValueError("Exact owner authorization required for three backup removals")
        header, records = split_records(data)
        targets = ["https://rnttwmjcin.turknet.ercdn.net/lcpmvefbyo/aSPOR/aSPOR_1080p.m3u8","https://ciner-live.ercdn.net/htSPOR/htSPOR.m3u8","https://live.SPORtstv.com.tr/hls/low/SPORtstv_hd/index.m3u8"]
        retained = ["https://rnttwmjcin.turknet.ercdn.net/lcpmvefbyo/aspor/aspor_1080p.m3u8","https://ciner-live.ercdn.net/htspor/htspor.m3u8","https://live.sportstv.com.tr/hls/low/sportstv_hd/index.m3u8"]
        names = ["A SPOR", "HT SPOR", "SPORTS TV"]
        backups = [r for r in records if key(category(r)) == key("YEDEKLER")]
        if len(backups) != 1374 or any(category(r) != "🗂️ YEDEKLER (1374)" for r in backups):
            raise ValueError("Unexpected backup inventory")
        for url, keep, name in zip(targets, retained, names):
            matches = [r for r in backups if record_url(r) == url]
            if (len(matches) != 1 or record_name(matches[0]) != name
                    or sum(record_url(r) == keep for r in backups) != 1
                    or url == keep or url.lower() != keep):
                raise ValueError("Exact removal scope changed")
        updated = []
        for record in records:
            if key(category(record)) != key("YEDEKLER"):
                updated.append(record)
            elif record_url(record) not in targets:
                updated.append(set_label(record, "🗂️ YEDEKLER (1371)"))
        if len(updated) != len(records) - 3:
            raise ValueError("Unexpected removal count")
        return header + b"".join(updated), dict(statuses or {}), {
            "action": action, "selected": names,
            "before_total": len(records), "after_total": len(updated), "deleted": 3,
        }
    if "uppercase_backup_names" in command:
        if (action != "recount" or command["uppercase_backup_names"] is not True
                or command.get("owner_override") is not True
                or command.get("request") != "OWNER_DIRECT_COMMAND: YEDEKLER kategorisindeki 1374 kanalın tamamını BÜYÜK HARF yap ve gereksiz boşlukları temizle."
                or set(command) != {"action", "uppercase_backup_names", "owner_override",
                                    "request", "expected_git_blob_sha", "expected_sha256"}):
            raise ValueError("Exact owner authorization required for backup uppercase cleanup")
        header, records = split_records(data)
        selected, updated = [], []
        for record in records:
            if key(category(record)) != key("YEDEKLER"):
                updated.append(record)
                continue
            if category(record) != "🗂️ YEDEKLER (1374)":
                raise ValueError("Unexpected backup category label")
            head, sep, tail = record.partition(b"\n")
            meta, comma, title = head.rpartition(b",")
            if not comma or not sep:
                raise ValueError("Malformed backup record")
            name = title.decode("utf-8").strip()
            if not name:
                raise ValueError("Empty backup display name")
            selected.append(name)
            cleaned = " ".join(name.split()).upper().encode("utf-8")
            updated.append(meta + comma + cleaned + sep + tail)
        if len(selected) != 1374:
            raise ValueError("Unexpected backup inventory")
        return header + b"".join(updated), dict(statuses or {}), {
            "action": action, "selected": selected,
            "before_total": len(records), "after_total": len(updated), "deleted": 0,
        }
    # Existing records may be added to a category by relocation. External
    # streams must use the existing evidence-gated ingestion path.
    if action in {"add", "restore"}:
        if "url" in command or "record" in command:
            raise ValueError("New external streams require approved ingestion")
        if action == "restore" and key(command.get("source", "")) not in MANAGED_ARCHIVES:
            raise ValueError("Restore requires a managed archive source")
        if action == "add" and not command.get("source"):
            raise ValueError("Add existing channel requires its source category")
        command = {**command, "action": "move"}
        action = "move"
    if action not in VALID_ACTIONS:
        raise ValueError("Unsupported command")
    if "format_backup_names" in command and (action != "recount" or command["format_backup_names"] is not True):
        raise ValueError("Backup name formatting must be explicitly authorized under recount")
    header, buckets, labels = grouped(data)
    original_counts = {k: len(v) for k, v in buckets.items()}
    before = {labels[k]: count for k, count in original_counts.items()}
    if "remove_four_exact_backup_duplicates" in command:
        if (action != "recount" or command["remove_four_exact_backup_duplicates"] is not True
                or command.get("request") != OWNER_FOUR_DUPLICATES_REQUEST
                or set(command) - {"action", "remove_four_exact_backup_duplicates", "request", "expected_sha256", "expected_git_blob_sha"}):
            raise ValueError("Exact owner authorization required")
        _, records = split_records(data)
        updated = remove_four_exact_backup_duplicates(records)
        after = dict(before)
        after[labels[key("YEDEKLER")]] = 1375
        return header + b"".join(updated), dict(statuses or {}), {
            "action": action, "selected": OWNER_FOUR_DUPLICATES_NAMES,
            "before": before, "after": after, "before_total": len(records),
            "after_total": len(updated), "deleted": 4,
        }
    if "sort_after" in command:
        if (command["sort_after"] is not True or action not in {"copy", "move", "archive", "remove"}
                or key(command.get("target", "")) != key("ULUSAL-HEPSİ")
                or not command.get("request", "").startswith("OWNER_DIRECT_COMMAND:")):
            raise ValueError("Combined sort requires an explicit owner national copy or move")
    if "clean_archive_status_prefixes" in command:
        if (action != "reorder" or command["clean_archive_status_prefixes"] is not True
                or any(k in command for k in ("source", "target", "channels", "range", "position", "sort_alphabetical"))
                or not command.get("request", "").startswith("OWNER_DIRECT_COMMAND:")):
            raise ValueError("Explicit owner authorization required for archive status cleanup")
        _, records = split_records(data)
        updated = clean_and_sort_archive_records(records)
        return header + b"".join(updated), dict(statuses or {}), {
            "action": action, "selected": ["All four archive categories: remove status prefixes and sort"],
            "before": before, "after": before, "before_total": len(records),
            "after_total": len(updated), "deleted": 0,
        }
    if "sort_alphabetical" in command:
        if action != "reorder" or command["sort_alphabetical"] is not True:
            raise ValueError("Invalid alphabetical reorder")
        if key(command.get("source", "")) not in ALPHABETICAL_TRANSFER_GROUPS or any(k in command for k in ("channels", "range", "position", "target")):
            raise ValueError("Alphabetical reorder requires one archive or backup source")
        target_id = lookup_category(command["source"], buckets)
        original = list(buckets[target_id])
        buckets[target_id] = sorted(original, key=category_sort_key(target_id))
        output = header + b"".join(record for records in buckets.values() for record in records)
        if Counter(split_records(data)[1]) != Counter(split_records(output)[1]):
            raise ValueError("Alphabetical reorder changed records")
        return output, dict(statuses or {}), {
            "action": action, "selected": [record_name(r) for r in original],
            "before": before, "after": before, "before_total": sum(before.values()),
            "after_total": sum(before.values()), "deleted": 0,
        }
    selected = [] if action == "recount" else resolve_selectors(buckets, command)
    after_statuses = dict(statuses or {})
    if action == "mark":
        status = command.get("status")
        if status not in VALID_STATUSES:
            raise ValueError("Use a supported working/broken/unavailable/unchecked status")
        for _, _, record in selected:
            after_statuses[hashlib.sha256(record_url(record).encode("utf-8")).hexdigest()] = {
                "status": status, "channel": record_name(record),
            }
        return data, after_statuses, {
            "action": action, "selected": [record_name(r) for _, _, r in selected],
            "before": before, "after": before, "deleted": 0,
        }
    if action != "recount":
        target = command.get("target", "ANA ARŞİV" if action in {"archive", "remove"} else None)
        if action == "reorder":
            source_groups = {group for group, _, _ in selected}
            if len(source_groups) != 1:
                raise ValueError("Reordering requires exactly one source category")
            target_id = source_groups.pop()
            if target_id in MANAGED_ARCHIVES:
                raise ValueError("This archive keeps alphabetical order")
        else:
            target_id = lookup_category(target, buckets)
        if action in {"archive", "remove"} and target_id not in {
            key("ANA ARŞİV"), key("TÜRK ARŞİVİ"), key("YABANCI ARŞİVİ")
        }:
            raise ValueError("Archive destination must be an existing archive")
        if action in {"move", "archive", "remove", "reorder"}:
            for group, ordinal, _ in sorted(selected, key=lambda p: (p[0], -p[1])):
                buckets[group].pop(ordinal - 1)
            if action != "reorder" and any(group == target_id for group, _, _ in selected):
                raise ValueError("Use reorder for channels already in target category")
            insert = [record if action == "reorder" else set_label(record, labels[target_id])
                      for _, _, record in selected]
        elif action == "copy":
            national = key(labels[target_id]) == key("ULUSAL-HEPSİ")
            if not national and not key(labels[target_id]).startswith(key("FAVORİLER")):
                raise ValueError("Copy requires FAVORİLER or ULUSAL-HEPSİ")
            if national:
                allowed = {key(n) for n in ("FAVORİLER", "FAVORİLER 1", "FAVORİLER 2",
                           "SİNEMA", "HABER", "SPOR", "BELGESEL", "ÇOCUK", "MÜZİK", "YEREL", "DİNİ")}
                if any(group not in allowed for group, _, _ in selected):
                    raise ValueError("National copy requires an active category source")
                known = {record_url(r) for r in buckets[target_id]}
                if any(record_url(r) in known for _, _, r in selected):
                    raise ValueError("National copy requires missing URLs only")
                if command.get("position", len(buckets[target_id])+1) != len(buckets[target_id])+1:
                    raise ValueError("National copy must append")
            target_records = buckets[target_id]
            insert = []
            seen_urls = set()
            for group, _, record in selected:
                url = record_url(record)
                if url in seen_urls:
                    raise ValueError("Copy selects more than one record with the same stream URL")
                seen_urls.add(url)
                existing = [i for i, r in enumerate(target_records) if record_url(r) == url]
                if len(existing) > 1:
                    raise ValueError("Duplicate target favorite URL")
                if existing:
                    current = target_records[existing[0]]
                    # URL equality alone cannot identify the intended channel.
                    # Ignore only the category label, not IDs, metadata or name.
                    if set_label(current, "") != set_label(record, ""):
                        raise ValueError("Favorite URL belongs to a different record; copy not applied")
                    insert.append(target_records.pop(existing[0]))
                else:
                    insert.append(set_label(record, labels[target_id]))
        position = command.get("position", len(buckets[target_id]) + 1)
        if type(position) is not int or not 1 <= position <= len(buckets[target_id]) + 1:
            raise ValueError("Target position is out of range")
        buckets[target_id][position - 1:position - 1] = insert
        if action == "remove" and command.get("status") is not None:
            if command["status"] not in VALID_STATUSES:
                raise ValueError("Unrecognized stream status")
            for _, _, record in selected:
                after_statuses[hashlib.sha256(record_url(record).encode("utf-8")).hexdigest()] = {
                    "status": command["status"], "channel": record_name(record),
                }
    if action == "recount" and command.get("format_backup_names") is True:
        backups_id = lookup_category("YEDEKLER", buckets)
        selected = [(backups_id, i, rec) for i, rec in enumerate(buckets[backups_id], 1)]
        buckets[backups_id] = [rename_backup_display(rec) for rec in buckets[backups_id]]
    changed_counts = {g for g, rows in buckets.items() if len(rows) != original_counts[g]}
    if action in {"move", "archive", "remove"}:
        touched = {target_id, *(g for g, _, _ in selected)}
        for group in ALPHABETICAL_TRANSFER_GROUPS.intersection(touched, buckets):
            buckets[group] = sorted(buckets[group], key=category_sort_key(group))
    if command.get("sort_after") is True:
        buckets[target_id] = sorted(buckets[target_id], key=archive_sort_key)
    rebuilt, after = _retag_and_recount(
        buckets, labels, groups=None if action == "recount" else changed_counts)
    output = header + b"".join(rebuilt)
    old_records = split_records(data)[1]
    new_records = split_records(output)[1]
    old_urls, new_urls = Counter(map(record_url, old_records)), Counter(map(record_url, new_records))
    if action == "copy":
        if any(new_urls[url] < n for url, n in old_urls.items()):
            raise ValueError("Copy lost an original URL")
    elif old_urls != new_urls:
        raise ValueError("An operation lost or added a channel URL")
    if not output.startswith(header):
        raise ValueError("Playlist header changed")
    return output, after_statuses, {
        "action": action, "selected": [record_name(r) for _, _, r in selected],
        "before": before, "after": {labels[k]: v for k, v in after.items()},
        "before_total": len(old_records), "after_total": len(new_records), "deleted": 0,
    }


def parts_for(data, old_sha):
    """Prepare replacements for the current parts; does not touch disk."""
    header, records = split_records(data)
    entries, payloads = [], {}
    buffer, size, previous = [], 0, None
    chunks = []
    for record in records:
        group = category(record)
        if len(record) > MAX_BYTES:
            raise ValueError("Oversized channel record")
        if buffer and (group != previous or size + len(record) > MAX_BYTES):
            chunks.append((previous, b"".join(buffer), len(buffer)))
            buffer, size = [], 0
        buffer.append(record)
        size += len(record)
        previous = group
    if buffer:
        chunks.append((previous, b"".join(buffer), len(buffer)))
    for i, (group, payload, n) in enumerate(chunks):
        name = f"{i:04d}.m3u"
        payloads[name] = payload
        entries.append({"file": name, "group": logical(group), "records": n,
                        "sha256": checksum(payload)})
    manifest = {"version": 1, "header_hex": header.hex(), "source_sha256": old_sha,
                "total_records": len(records), "entries": entries}
    return payloads, manifest


def parts_for_current_layout(old, updated, parts_dir):
    """Keep any unchanged mixed-category suffix in its existing shards."""
    rebuilt, previous = verified_parts(parts_dir)
    if rebuilt != old:
        raise ValueError("Existing parts do not match the command baseline")
    entries = previous["entries"]
    split = next((i for i, entry in enumerate(entries) if len(entry.get("groups", [])) > 1), None)
    old_sha = checksum(old)
    if split is not None:
        suffix = {entry["file"]: (parts_dir / entry["file"]).read_bytes()
                  for entry in entries[split:]}
        tail = b"".join(suffix.values())
        if updated.endswith(tail):
            prefix, manifest = parts_for(updated[:-len(tail)], old_sha)
            if len(prefix) != split:
                raise ValueError("Command would shift preserved playlist parts")
            manifest["entries"].extend(entries[split:])
            manifest["total_records"] += sum(entry["records"] for entry in entries[split:])
            return {**prefix, **suffix}, manifest
    return parts_for(updated, old_sha)


def validate_batch_layout(old, updated, payloads, manifest):
    """Validate all bytes before the isolated worktree is touched."""
    entries = manifest["entries"]
    names = [entry["file"] for entry in entries]
    if (len(entries) != 22 or len(set(names)) != 22 or set(names) != set(payloads)
            or manifest["source_sha256"] != checksum(old)
            or manifest["total_records"] != len(split_records(updated)[1])
            or bytes.fromhex(manifest["header_hex"]) + b"".join(payloads[name] for name in names) != updated
            or any(entry["sha256"] != checksum(payloads[entry["file"]])
                   or entry["records"] != len(split_records(payloads[entry["file"]])[1])
                   for entry in entries)):
        raise BatchCommandError("OWNER batch playlist, 22 parts or manifest mismatch")


def prepare_owner_command(data, command):
    """Validate an owner command against current bytes before staging a branch.

    The parts manifest source_sha256 describes the previous source, not the
    current playlist. Always derive both revision locks from canonical bytes.
    Preview uses the same engine as the production command, without writes.
    """
    if not isinstance(command, dict):
        raise ValueError("Command must be a JSON object")
    if not isinstance(command.get("request"), str) or len(command["request"].strip()) < 12:
        raise ValueError("Original user authorization must be recorded (12+ chars)")
    actual = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") +
                          bytes([0]) + data).hexdigest()
    if command.get("expected_git_blob_sha") not in (None, actual):
        raise ValueError("Git blob SHA mismatch: main playlist changed")
    if command.get("expected_sha256") not in (None, checksum(data)):
        raise ValueError("SHA256 and Git blob revision disagree")
    bound = {**command, "expected_git_blob_sha": actual, "expected_sha256": checksum(data)}
    updated, _, report = operate(data, bound)
    return bound, report, checksum(updated)


def bind_git_blob_revision(data, command):
    """Allow chat-created requests bound to GitHub's exact canonical blob SHA.

    This is equivalent to the SHA256 lock; it never accepts an unbound command
    or silently applies commands to a different playlist revision.
    """
    if not isinstance(command, dict):
        raise ValueError("Command must be a JSON object")
    blob = command.get("expected_git_blob_sha")
    if blob is None:
        return command
    if not isinstance(blob, str) or not re.fullmatch(r"[0-9a-f]{40}", blob):
        raise ValueError("Invalid expected Git blob SHA")
    actual_blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") +
                               bytes([0]) + data).hexdigest()
    if actual_blob != blob:
        raise ValueError("Git blob SHA mismatch: main playlist changed")
    current_sha = checksum(data)
    if command.get("expected_sha256") not in (None, current_sha):
        raise ValueError("SHA256 and Git blob revision disagree")
    return {**command, "expected_sha256": current_sha}


def run_cli():
    parser = argparse.ArgumentParser(description="Review a no-deletion playlist command")
    parser.add_argument("--request", type=Path, required=True, help="JSON command file")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="write a reviewable local PR diff")
    mode.add_argument("--prepare", action="store_true", help="validate and emit a canonical revision-bound command without writing")
    args = parser.parse_args()
    if args.apply and PLAYLIST.resolve().is_relative_to(ROOT):
        from v2.setup_scope_guard import require_setup_release
        require_setup_release("physical")
    request = json.loads(args.request.read_text(encoding="utf-8"))
    old = PLAYLIST.read_bytes()
    if args.prepare:
        bound, report, result_sha = prepare_owner_command(old, request)
        print(json.dumps({"command": bound, "preview": report, "result_sha256": result_sha}, ensure_ascii=False, indent=2))
        return
    status = json.loads(STATUS_PATH.read_text(encoding="utf-8")) if STATUS_PATH.exists() else {}
    if not isinstance(status, dict):
        raise ValueError("Bad status index")
    request = bind_git_blob_revision(old, request)
    if request.get("owner_override") is True and not request.get("request", "").startswith("OWNER_DIRECT_COMMAND:"):
        raise ValueError("Explicit OWNER command required")
    updated, new_status, report = operate(old, request, status)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not args.apply:
        return
    request_text = request.get("request", "")
    if not isinstance(request_text, str) or len(request_text.strip()) < 12:
        raise ValueError("Original user authorization must be recorded (12+ chars)")
    if updated != old:
        payloads, manifest = parts_for_current_layout(old, updated, PARTS)
        if request["action"] in {"batch", "rename", "logo"}:
            validate_batch_layout(old, updated, payloads, manifest)
        if sum(e["records"] for e in manifest["entries"]) != len(split_records(updated)[1]):
            raise ValueError("Parts count mismatch")
        PARTS.mkdir(parents=True, exist_ok=True)
        for name, payload in payloads.items():
            (PARTS / name).write_bytes(payload)
        for part in PARTS.glob("*.m3u"):
            if part.name not in payloads:
                part.unlink()
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
        PLAYLIST.write_bytes(updated)
        authorized = {
            "base_sha256": checksum(old), "result_sha256": checksum(updated),
            "operation": ("remove" if request.get("remove_four_exact_backup_duplicates") is True else "rename" if request.get("clean_archive_status_prefixes") is True or (request["action"] == "recount" and request.get("format_backup_names") is True)
                          else {"logo": "metadata", "batch": "category", "recount": "category", "archive": "move", "remove": "move", "add": "move", "restore": "move", "reorder": "reorder"}.get(
                              request["action"], request["action"])),
            "request": request_text,
            "channels": report["selected"][:2000] or ["All category count labels"],
        }
        if request.get("owner_override") is True:
            if not request_text.startswith("OWNER_DIRECT_COMMAND:"):
                raise ValueError("Explicit OWNER command required")
            authorized["owner_override"] = True
            authorized["command"] = request
        AUTHORIZED.write_text(json.dumps(authorized, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
    if new_status != status:
        STATUS_PATH.parent.mkdir(parents=True, exist_ok=True)
        STATUS_PATH.write_text(json.dumps(new_status, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")


if __name__ == "__main__":
    run_cli()
