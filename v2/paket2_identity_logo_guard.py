"""Revision-bound, read-only logo and IBO identity review.

Names are hints, not publisher proof. Proposed IDs are review-only and must
not be applied to EPG, XMLTV or a production playlist by this module.
"""
from collections import Counter, defaultdict
import hashlib
import re
import unicodedata

from v2.ibo_import_visibility_audit import record_fields
from v2.playlist_parts_manager import split_records, category, logical

QUALITY = r"(?:FULL\s+HD|FHD|QHD|UHD|4K|HD|SD|[0-9]{3,4}P)"
SUFFIX = re.compile(
    r"\s+(?:\(" + QUALITY + r"\)|" + QUALITY +
    r"|YEDEK|ADAY|YENİ|YENI|BACKUP|\(BACKUP\)|\[(?:GEO-BLOCKED|NOT 24/7|TEST)\])$",
    re.IGNORECASE,
)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def name_hint(name):
    value = unicodedata.normalize("NFKC", name).strip().upper()
    value = re.sub(r"\s+", " ", value)
    # A numbered variant is stripped only when followed by resolution
    # evidence, and never when that would remove the sole channel number.
    numbered = re.fullmatch(r"(.+?)\s+([0-9]+)\s+((?:" + QUALITY + r"\s*)+)", value)
    if numbered and not re.fullmatch(r"TRT|KANAL|TV|A|BRT|NUMBER", numbered[1]):
        value = numbered[1] + " " + numbered[3]
    while True:
        cleaned = SUFFIX.sub("", value).strip()
        if cleaned == value:
            return value
        value = cleaned

def review(raw, expected_sha256):
    if sha(raw) != expected_sha256:
        raise ValueError("Stale identity review")
    _, records = split_records(raw)
    reserved = set()
    parsed = []
    skipped = []
    for pos, record in enumerate(records, 1):
        attrs, display, findings = record_fields(record)
        ids = attrs.get(b"tvg-id", [])
        reserved.update(v.decode("utf-8").strip().casefold() for v in ids)
        if findings or len(ids) > 1 or len(attrs.get(b"tvg-logo", [])) > 1 or not display.strip():
            skipped.append(pos)
            continue
        group = logical(category(record))
        if ("YABANCI" in group.upper() or "ÇALIŞMAYANLAR" in group.upper()
                or "ANA ARŞİV" in group.upper()):
            continue
        logos = attrs.get(b"tvg-logo", [])
        parsed.append((pos, sha(record), display.decode("utf-8").strip(),
                       logos[0].decode("utf-8").strip() if logos else ""))
    counts = Counter()
    proposals = []
    logos = defaultdict(list)
    for pos, digest, name, logo in parsed:
        counts[digest] += 1
        nonce = 0
        while True:
            token = "ibo-review-" + sha(f"{digest}:{counts[digest]}:{nonce}".encode())
            if token.casefold() not in reserved:
                break
            nonce += 1
        reserved.add(token.casefold())
        proposals.append(dict(position=pos, record_sha256=digest, proposed_tvg_id=token))
        if logo:
            logos[logo].append(dict(position=pos, name=name, name_hint=name_hint(name)))
    candidates = [
        dict(logo_url_sha256=sha(logo.encode()), occurrences=rows,
             publisher_verified=False, application_allowed=False)
        for logo, rows in sorted(logos.items())
        if len({r["name_hint"] for r in rows}) > 1
    ]
    return dict(playlist_sha256=expected_sha256, proposed_ids=proposals,
                shared_logo_candidates=candidates, skipped_positions=skipped,
                playlist_modified=False, publication_allowed=False,
                epg_enabled=False, xmltv_enabled=False)
