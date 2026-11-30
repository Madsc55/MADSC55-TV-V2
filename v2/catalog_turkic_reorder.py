"""Lossless catalog-only Turkish/Turkic prefix proposal; not AV certification."""
import argparse
import re
import unicodedata
from collections import Counter
from pathlib import Path
from playlist_parts_manager import PLAYLIST, split_records, category, checksum
from channel_command_engine import parts_for, record_name, record_url
from foreign_archive_apply import materialize

def normalize(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s.casefold().replace("ı","i")) if not unicodedata.combining(c))

NAMES = "TRT|ATV|Kanal D|Show|Star|NOW|FOX|TV8|Beyaz|Kanal 7|Ülke|A Haber|Halk|Sözcü|Tele1|KRT|Flash|Haber Global|CNN Türk|NTV|Habertürk|TGRT|Bloomberg HT|EKOTÜRK|24 TV|TVNET|A Spor|TRT Spor|beIN|S Sport|Tivibu|Smart Spor|FB TV|GS TV|BJK TV|Kral|Power|Dream|Number1|NR1|Minika|TLC|DMAX|AzTV|AZ TV|İctimai|Xezer|ARB|CBC|Space|Lider|BRT|Genç TV|Ada TV|Sim TV|Türkiye|Türkçe|Türk|KKTC|Azerbaycan|Azerbaijan|Türkmenistan|Kazakistan|Özbekistan|Kırgızistan|Turkish|Turkic"
PATTERN = re.compile(r"(?<![a-z0-9])(?:"+"|".join(re.escape(normalize(x)).replace(r"\ ",r"[ _.-]*") for x in NAMES.split("|"))+r")(?![a-z0-9])")

def matches(record):
    return bool(PATTERN.search(normalize(record_name(record))) or PATTERN.search(normalize(record_url(record))))

def reorder(raw):
    header, records = split_records(raw)
    indices = [i for i,r in enumerate(records) if category(r).startswith("YABANCI ARŞİVİ")]
    if not indices or indices != list(range(indices[0],indices[-1]+1)):
        raise ValueError("Invalid archive slots")
    chosen = [i for i in indices if matches(records[i])]
    selected = set(chosen)
    result = header+b"".join(records[:indices[0]]+[records[i] for i in chosen]+[records[i] for i in indices if i not in selected]+records[indices[-1]+1:])
    if Counter(split_records(result)[1]) != Counter(records):
        raise ValueError("Record loss")
    return result,[record_name(records[i]) for i in chosen]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    result,names=reorder(raw)
    print("Catalog candidates:",len(names))
    if result==raw:
        return
    parts,manifest=parts_for(result,checksum(raw))
    auth=dict(base_sha256=checksum(raw),result_sha256=checksum(result),operation="reorder",request="USER_AUTHORIZED_CHANGE_MANIFEST: owner requested catalog name and URL matches, not AV verified",channels=names)
    materialize(a.output,(result,auth,parts,manifest))

if __name__=="__main__":
    main()
