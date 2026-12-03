"""Offline owner-authorized prefix proposal; no stream access or deletion."""
import argparse, json, re, unicodedata
from collections import Counter
from pathlib import Path
from v2.playlist_parts_manager import PLAYLIST, PARTS, MANIFEST, checksum, split_records, category
from v2.channel_command_engine import key, record_url, record_name, parts_for
from v2.package_a_transaction import mandatory_category_blocks
from v2.foreign_archive_apply import materialize
from v2.owner_physical_pr import verify_payloads

COUNTRIES=set("tr tur turkey turkiye cy kktc nc az aze azerbaijan azerbaycan kz kaz kazakhstan kazakistan kg kgz kyrgyzstan kirgizistan uz uzb uzbekistan ozbekistan tm tkm turkmenistan".split())
LANGUAGES=set("tr tur turkish turkce az aze azerbaijani azerice kaz kazakh kazakca kir kyrgyz kirgizca uzb uzbek ozbekce tuk turkmen turkmence".split())
NAMES=re.compile(r"^(?:trt(?:\s+(?:1|2|3|4|haber|spor|cocuk|muzik|belgesel|turk|avaz|kurdi))?|atv turkiye|kanal d2?|show tv|star tv|now tv|tv8(?:\.5)?|a haber|a spor|haber turk|haberturk|cnn turk|ntv|beyaz tv|teve2|360 tv|ulusal kanal|halk tv|sozcu tv|tele1|kanal 7|benguturk|bengü türk|aztv|idman tv|medeniyyet tv|ictimai tv|xazar tv|xezer tv|kibris tv|brt[12]?|bayrak tv)(?:\s*\([^)]*\)|\s+(?:hd|sd|fhd|uhd|[0-9]{3,4}p))*$",re.I)
DENY=re.compile(r"\b(?:encrypted|drm|sifreli|scrambled|blocked|yasakli|widevine|playready|clearkey|biss|arabi|arabic|russian|hungarian|macarca|rusca|world)\b",re.I)
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s.casefold().replace("ı","i")) if not unicodedata.combining(c))
def eligible(record, blocked):
    if checksum(record_url(record).encode()) in blocked:
        return False
    name=norm(record_name(record))
    text=norm(record.decode("utf-8"))
    if DENY.search(text) or re.search(r"(?:#kodiprop|#extvlcopt).*?(?:license|key-system|decryption|drm)",text) or name.startswith("gs tv"):
        return False
    head=text.splitlines()[0]
    def tags(attr):
        match=re.search(r'\b'+attr+r'="([^"]*)"',head)
        return set(re.split(r"[,;|\s]+",match[1]))-{""} if match else set()
    country=tags("tvg-country")
    language=tags("tvg-language")
    if country and not country<=COUNTRIES or language and not language<=LANGUAGES:
        return False
    return bool(country or language or NAMES.fullmatch(name))
def prepare(raw,blocked):
    header,records=split_records(raw)
    idx=[i for i,r in enumerate(records) if key(category(r))==key("YABANCI ARŞİVİ")]
    if not idx or idx!=list(range(idx[0],idx[-1]+1)):
        raise ValueError("Noncontiguous foreign archive")
    selected=[i for i in idx if eligible(records[i],blocked)]
    chosen=set(selected)
    tail=[i for i in idx if i not in chosen]
    result=header+b"".join(records[:idx[0]]+[records[i] for i in selected+tail]+records[idx[-1]+1:])
    if Counter(split_records(result)[1])!=Counter(records):
        raise ValueError("Record conservation failed")
    parts,manifest=parts_for(result,checksum(raw))
    auth=dict(operation="reorder",request="OWNER_DIRECT_COMMAND: metadata-only Turkish/Turkic archive prefix; no live tests",channels=[record_name(records[i]) for i in selected],base_sha256=checksum(raw),result_sha256=checksum(result))
    if len(selected)>2500: raise ValueError("Authorization capacity exceeded")
    return result,auth,parts,manifest
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--locked",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    old=json.loads(MANIFEST.read_text())
    payloads=[(PARTS/e["file"]).read_bytes() for e in old["entries"]]
    if any(checksum(b)!=e["sha256"] for b,e in zip(payloads,old["entries"])) or bytes.fromhex(old["header_hex"])+b"".join(payloads)!=raw: raise ValueError("Canonical parts mismatch")
    proposal=prepare(raw,mandatory_category_blocks(a.locked.read_bytes()))
    materialize(a.output,proposal)
    verify_payloads({str(f.relative_to(a.output)):f.read_bytes() for f in a.output.rglob("*") if f.is_file()},checksum(raw))
    print(json.dumps(dict(selected=len(proposal[1]["channels"]),physical_change=raw!=proposal[0],published=False,live_tests=0,deleted=0)))
if __name__=="__main__":
    main()
