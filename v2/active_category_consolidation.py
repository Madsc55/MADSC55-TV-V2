"""Exact OWNER consolidation of active categories on the reviewed playlist."""
from collections import Counter
from pathlib import Path
import re

from v2.channel_command_engine import record_name, record_url, set_label
from v2.playlist_parts_manager import category, checksum, verified_parts

BASE = "361e816c21f7c301b33671f3655296ddd01a865ad69f3441c1153fed28ad8525"
NATIONAL = "🇹🇷 ULUSAL-HEPSİ (365)"
SIDE = (
    "⭐ FAVORİLER (59)", "⭐ FAVORİLER 1 (55)", "⭐ FAVORİLER 2 (1)",
    "🎬 SİNEMA (4)", "📺 HABER (76)", "⚽️ SPOR (21)", "🌍 BELGESEL (9)",
    "🧸 ÇOCUK (20)", "🎧 MÜZİK (34)", "📍 YEREL (69)", "🕌 DİNİ (17)",
)
PROTECTED = {
    "🗂️ YEDEKLER (1224)", "ANA ARŞİV (1)", "TÜRK ARŞİVİ (446)",
    "YABANCI ARŞİVİ (15872)", "⚠️ ÇALIŞMAYANLAR (139)",
}
REQUEST = (
    "OWNER: ULUSAL-HEPSİ 365, diğer 11 kategoride birer TRT 1. "
    "Beş korunan kategori hariç 376 kayıt; farklı yayın adreslerini koru."
)


def consolidate(records):
    counts = Counter(map(category, records))
    expected = {label: int(label.rsplit("(", 1)[1][:-1])
                for label in (NATIONAL, *SIDE, *PROTECTED)}
    if counts != expected:
        raise ValueError("Unexpected source category inventory")

    national = [row for row in records if category(row) == NATIONAL]
    national_urls = {record_url(row) for row in national}
    masters = [row for row in national if record_name(row) == "TRT 1 1440P QHD"]
    if len(masters) != 1:
        raise ValueError("Expected exactly one national TRT 1 master")
    master = masters[0]
    master_url = record_url(master)
    remaining = {}
    for label in SIDE:
        rows = [row for row in records if category(row) == label]
        if any(record_url(row) not in national_urls or re.search(rb"(?im)^#EXTVLCOPT:program", row)
               for row in rows):
            raise ValueError("Distinct URL or program in a side category")
        matches = [row for row in rows if record_url(row) == master_url
                   and record_name(row) == "TRT 1 1440P QHD"]
        if len(matches) > 1:
            raise ValueError("Ambiguous TRT 1 membership")
        remaining[label] = set_label(matches[0] if matches else master, label.rsplit("(", 1)[0] + "(1)")

    result = []
    for row in records:
        label = category(row)
        if label not in SIDE:
            result.append(row)
        elif label in remaining:
            result.append(remaining.pop(label))
    if len(records) - len(result) != 354:
        raise ValueError("Unexpected removal count")
    return result


def verify_proposal(root, base, candidate, original, updated, spec):
    """Replay the exact cleanup and verify the published parts."""
    if (spec.get("operation") != "remove" or spec.get("request") != REQUEST
            or spec.get("channels") != list(SIDE) or checksum(base) != BASE):
        return False
    try:
        if consolidate(original) != updated:
            return False
        rebuilt, manifest = verified_parts(Path(root) / "v2/playlists/parts")
        return rebuilt == candidate and len(manifest["entries"]) == 22 and manifest["source_sha256"] == BASE
    except (OSError, TypeError, ValueError, KeyError):
        return False
