"""Offline owner-authorized catalog reorder; matches are not AV/language proof."""
import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import unquote
from playlist_parts_manager import PLAYLIST, split_records, category, checksum
from channel_command_engine import record_name, parts_for
from foreign_archive_apply import materialize

def normalize(value):
    value = unicodedata.normalize("NFKD", value.casefold().replace("ı", "i"))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", "".join(
        c for c in value if not unicodedata.combining(c))).split())

COUNTRIES = """Türk|Türkiye|Turkey|Turkish|KKTC|Azerbaycan|Azerbaijan|Azərbaycan|Türkmenistan|Turkmenistan|Kazakistan|Kazakhstan|Özbekistan|Uzbekistan|Kırgızistan|Kyrgyzstan"""
CHANNELS = """TRT|ATV|Kanal D|Show|Star|NOW|FOX|TV8|Beyaz|Kanal 7|Ülke|A Haber|Halk|Sözcü|Tele1|KRT|Flash|Haber Global|CNN Türk|NTV|Habertürk|TGRT|Bloomberg HT|EKOTÜRK|24 TV|TVNET|A Spor|TRT Spor|beIN|S Sport|Tivibu|Smart Spor|FB TV|GS TV|BJK TV|Kral|Power|Dream|Number1|NR1|Minika|TLC|DMAX|AzTV|İctimai|Xezer|ARB|CBC|Space|Lider|BRT|Genç TV|Ada TV|Sim TV"""
# Generic international brand names can be false positives. Keep these
# distinguishable in the report; the user explicitly requested name matches.
AMBIGUOUS = set(map(normalize, "Show|Star|NOW|FOX|Halk|Flash|NTV|beIN|Power|Dream|TLC|DMAX|CBC|Space|Lider|BRT|ARB|ATV".split("|")))
TERMS = sorted(set(map(normalize, (COUNTRIES+"|"+CHANNELS).split("|"))), key=lambda x: (-len(x), x))
PATTERNS = [(term, re.compile(r"(?<![a-z0-9])"+r"\s*".join(map(re.escape, term.split()))+r"(?![a-z0-9])")) for term in TERMS]

def match(record):
    name = record_name(record)
    # Strip foreign provider prefixes, not country evidence elsewhere.
    label = normalize(re.sub(r"^(?:(?:DE|FR|US|NL|UK|RU|AR|TR|AZ):\s*)+", "", name, flags=re.I))
    urls = " ".join(line.decode("utf-8", "replace") for line in record.splitlines()
                    if line.lstrip().startswith((b"http://", b"https://")))
    url = normalize(unquote(urls))
    hits = [(term, field) for term, pattern in PATTERNS
            for field, value in (("name", label), ("url", url)) if pattern.search(value)]
    return hits

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="Separate proposal directory; canonical checkout is never overwritten.")
    args = parser.parse_args()
    raw = PLAYLIST.read_bytes()
    header, rows = split_records(raw)
    slots = [i for i, row in enumerate(rows)
             if category(row).startswith("YABANCI ARŞİVİ")]
    if not slots or slots != list(range(slots[0], slots[-1]+1)):
        raise ValueError("Missing or noncontiguous foreign archive")
    selected, remaining, report = [], [], []
    for i in slots:
        hits = match(rows[i])
        if hits:
            selected.append(rows[i])
            report.append({"position": i+1, "name": record_name(rows[i]),
                           "target_position": len(selected), "matches": hits,
                           "ambiguous_only": all(term in AMBIGUOUS for term, _ in hits)})
        else:
            remaining.append(rows[i])
    result = header+b"".join(rows[:slots[0]]+selected+remaining+rows[slots[-1]+1:])
    _, after = split_records(result)
    if Counter(after) != Counter(rows) or after[:slots[0]] != rows[:slots[0]] or after[slots[-1]+1:] != rows[slots[-1]+1:]:
        raise ValueError("Record or unrelated category changed")
    if result != raw:
        auth = dict(operation="reorder", base_sha256=checksum(raw), result_sha256=checksum(result),
                    request="USER_AUTHORIZED_CHANGE_MANIFEST: owner requested catalog name/URL matches at foreign archive prefix",
                    channels=[r["name"] for r in report])
        payloads, parts = parts_for(result, checksum(raw))
        if bytes.fromhex(parts["header_hex"])+b"".join(payloads[e["file"]] for e in parts["entries"]) != result:
            raise ValueError("Parts reconstruction mismatch")
        materialize(args.output, (result, auth, payloads, parts))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/"catalog-report.json").write_text(json.dumps(
        {"scanned": len(slots), "matched": len(report), "changed": result != raw,
         "evidence": "catalog name/URL only, not verified AV or language",
         "channels": report}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"scanned": len(slots), "matched": len(report), "changed": result != raw}))

if __name__ == "__main__":
    main()
