"""Exact blank-logo updates authorized by a previously reviewed main registry."""
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import unicodedata
from urllib.parse import urlsplit

from v2.channel_command_engine import key, record_url
from v2.ibo_import_visibility_audit import EXTINF, ATTRIBUTE, load_observation
from v2.owner_metadata_filter import excluded_record, target_channel, valid_stream_url
from v2.playlist_parts_manager import category, checksum
from v2.stage1_metadata_refresh import active_metadata_group, public_asset

REGISTRY = "v2/approved_logo_sources.json"
REQUEST = "OWNER_LOGO_FILL: "
LIMIT = 250
SHA = re.compile(r"[0-9a-f]{64}")
HEADER = re.compile(rb'#EXTINF:-?[0-9]+(?:[ \t]+[A-Za-z][A-Za-z0-9_-]*="[^"\r\n]*")*')
FIELDS = {"name", "country", "languages", "url_sha256", "publisher_page", "logo_url",
          "logo_sha256", "evidence"}


def approved_entries(data):
    doc = load_observation(data.decode("utf-8"))
    if (not isinstance(doc, dict) or set(doc) != {"version", "records"}
            or type(doc["version"]) is not int or doc["version"] != 1
            or not isinstance(doc["records"], dict) or len(doc["records"]) > 20000):
        raise ValueError("Invalid logo approval registry")
    for record_hash, entry in doc["records"].items():
        if (not isinstance(entry, dict) or set(entry) != FIELDS
                or any(not isinstance(s, str) or not SHA.fullmatch(s)
                       for s in (record_hash, entry["url_sha256"], entry["logo_sha256"]))
                or not isinstance(entry["name"], str) or not entry["name"].strip()
                or not target_channel(entry)
                or entry["evidence"] not in ("OWNER_IDENTIFIED_EXISTING_RECORD_AND_PUBLISHER_LOGO",
                                             "PUBLISHER_CONFIRMED_RECORD_AND_LOGO")
                or not public_asset(entry["publisher_page"]) or not public_asset(entry["logo_url"])
                or urlsplit(entry["publisher_page"]).hostname != urlsplit(entry["logo_url"]).hostname):
            raise ValueError("Invalid logo approval entry")
    return doc["records"]


# Strip only explicit trailing quality/backup labels. Channel numbers,
# Turkish diacritics, punctuation and broadcast/status qualifiers stay intact.
SUFFIX = re.compile(
    r"\s+(?:\((?:FULL\s+HD|FHD|QHD|UHD|4K|HD|SD|[0-9]{3,4}P)\)"
    r"|FULL\s+HD|FHD|QHD|UHD|4K|HD|SD|[0-9]{3,4}P"
    r"|YEDEK|YENİ|YENI|ADAY|BACKUP|\(BACKUP\))$", re.IGNORECASE)


def logo_name(name):
    value = unicodedata.normalize("NFC", name)
    value = " ".join(value.translate(str.maketrans({"i": "İ", "ı": "I"})).upper().split())
    while True:
        trimmed = SUFFIX.sub("", value).strip()
        if trimmed == value:
            return value
        value = trimmed


def match_approved_logo(record, entries):
    """Exact record first; fallback never extends approval to another URL."""
    exact = entries.get(checksum(record))
    if exact is not None:
        return exact
    head = record.split(b"\n", 1)[0].rstrip(b"\r")
    fields = EXTINF.fullmatch(head)
    if not fields or not HEADER.fullmatch(b"#EXTINF:" + fields[1]):
        return None
    name = logo_name(fields[2].decode("utf-8").strip())
    url = record_url(record)
    if not name or not valid_stream_url(url):
        return None
    matches = [e for e in entries.values() if logo_name(e["name"]) == name]
    # Conflicting approved logos or publishers never become a name-based choice.
    if len({(e["logo_url"], e["logo_sha256"], e["publisher_page"]) for e in matches}) != 1:
        return None
    same_url = [e for e in matches if checksum(url.encode()) == e["url_sha256"]]
    return same_url[0] if same_url else None


def blank_logo_record(record, entry, *, fallback=False):
    group = category(record)
    if not (active_metadata_group(group) or key(group) == key("YEDEKLER")) or excluded_record(record):
        raise ValueError("Channel outside logo scope")
    url = record_url(record)
    if not valid_stream_url(url) or checksum(url.encode()) != entry["url_sha256"]:
        raise ValueError("Stream identity mismatch")
    head, sep, body = record.partition(b"\n")
    newline = b"\r\n" if head.endswith(b"\r") else b"\n"
    if not sep:
        raise ValueError("Missing header separator")
    fields = EXTINF.fullmatch(head[:-1] if newline == b"\r\n" else head)
    if not fields or not HEADER.fullmatch(b"#EXTINF:" + fields[1]):
        raise ValueError("Malformed logo record")
    meta, name = fields.groups()
    display = name.decode("utf-8").strip()
    if (logo_name(display) != logo_name(entry["name"]) if fallback else display != entry["name"]):
        raise ValueError("Display name mismatch")
    attrs = list(ATTRIBUTE.finditer(meta))
    names = [m[1].lower() for m in attrs]
    if len(set(names)) != len(names) or b"group-title" not in names:
        raise ValueError("Ambiguous record attributes")
    asset = entry["logo_url"].encode()
    existing = [m for m in attrs if m[1].lower() == b"tvg-logo"]
    if existing:
        m = existing[0]
        if m[2] != b"":
            raise ValueError("Existing logo cannot be replaced")
        meta = meta[:m.start(2)] + asset + meta[m.end(2):]
    else:
        meta += b' tvg-logo="' + asset + b'"'
    return b"#EXTINF:" + meta + b"," + name + newline + body


def validate_logo_fill(original, candidate, spec, entries):
    if (len(original) != len(candidate) or spec.get("operation") != "metadata"
            or not isinstance(spec.get("request"), str) or not spec["request"].startswith(REQUEST)):
        return False
    multiplicity = Counter(checksum(record) for record in original)
    selected = []
    for before, after in zip(original, candidate):
        if before == after:
            continue
        digest = checksum(before)
        entry = match_approved_logo(before, entries)
        if len(selected) == LIMIT or not entry or multiplicity[digest] != 1:
            return False
        if after != blank_logo_record(before, entry, fallback=digest not in entries):
            return False
        selected.append(entry["name"])
    return bool(selected) and spec.get("channels") == selected


def trusted_logo_fill(root, original, candidate, spec):
    """Use main's prior approval bytes, not any assertion from this proposal."""
    if not spec.get("request", "").startswith(REQUEST):
        return False
    try:
        frozen = subprocess.check_output(["git", "show", "origin/main:" + REGISTRY],
                                         cwd=root, timeout=15, stderr=subprocess.DEVNULL)
        current = Path(root) / REGISTRY
        if current.is_symlink() or current.read_bytes() != frozen:
            return False
        return validate_logo_fill(original, candidate, spec, approved_entries(frozen))
    except (OSError, ValueError, UnicodeError, TypeError, KeyError, subprocess.SubprocessError):
        return False

 
def approved_logo_line_patches(original, candidate, spec, entries):
    """Return header-only byte replacements for an already validated proposal."""
    if not validate_logo_fill(original, candidate, spec, entries):
        raise ValueError("Unapproved logo proposal")
    patches = []
    for before, after in zip(original, candidate):
        if before == after:
            continue
        old_line, old_sep, old_body = before.partition(b"\n")
        new_line, new_sep, new_body = after.partition(b"\n")
        if not old_sep or old_sep != new_sep or old_body != new_body:
            raise ValueError("Non-header change")
        patches.append((old_line + old_sep, new_line + new_sep))
    return patches


def apply_logo_line_patches(text, patches):
    """Apply unique exact header byte replacements without changing line order."""
    if not isinstance(text, bytes):
        raise TypeError("Playlist must be bytes")
    lines = text.splitlines(keepends=True)
    counts = Counter(lines)
    replacements = {}
    for old, new in patches:
        if (not isinstance(old, bytes) or not isinstance(new, bytes)
                or not old.startswith(b"#EXTINF:") or not new.startswith(b"#EXTINF:")
                or not old.endswith(b"\n") or not new.endswith(b"\n")
                or old.count(b"\n") != 1 or new.count(b"\n") != 1
                or b"\r" in old[:-2] or b"\r" in new[:-2]
                or old.endswith(b"\r\n") != new.endswith(b"\r\n")
                or old == new or old in replacements or counts[old] != 1):
            raise ValueError("Invalid or ambiguous logo line patch")
        replacements[old] = new
    return b"".join(replacements.get(line, line) for line in lines)
