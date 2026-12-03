"""Offline owner-authorized prefix proposal; no stream access or deletion."""
import argparse, json, re, unicodedata
from collections import Counter, defaultdict
from v2.stage1_metadata_refresh import fetch
from v2.block3_turkic_admission import ORIGINS
from pathlib import Path
from v2.playlist_parts_manager import PLAYLIST, PARTS, MANIFEST, checksum, split_records, category
from v2.channel_command_engine import key, record_url, record_name, parts_for
from v2.package_a_transaction import mandatory_category_blocks
from v2.foreign_archive_apply import materialize
from v2.owner_physical_pr import verify_payloads

COUNTRIES=set("turk turkish tr tur turkey turkiye cy kktc nc az aze azerbaijan azerbaycan kz kaz kazakhstan kazakistan kg kgz kyrgyzstan kirgizistan uz uzb uzbekistan ozbekistan tm tkm turkmenistan".split())
LANGUAGES=set("turk turkic tr tur turkish turkce az aze azerbaijani azerice kaz kazakh kazakca kir kyrgyz kirgizca uzb uzbek ozbekce tuk turkmen turkmence".split())
NAMES=re.compile(r"^(?:trt(?:\s*(?:1|2|3|4|haber|spor|cocuk|muzik|belgesel|turk|avaz|kurdi|diyanet|eBA|world))?|atv(?:\s*(?:turkiye|avrupa))?|kanal\s*(?:d2?|7|a|b|24|26|32|33|35|42|43|55|56|58|60|68|70|73|76|80|99)|show(?:\s*tv|\s*max|\s*turk)?|star(?:\s*tv)?|now(?:\s*tv)?|fox(?:\s*tv)?|tv\s*8(?:\.5)?|a\s*(?:haber|spor|para|news|2)|haber\s*turk|cnn\s*turk|ntv(?:\s*spor)?|beyaz\s*tv|teve2|360(?:\s*tv)?|ulusal\s*kanal|halk\s*tv|sozcu(?:\s*tv)?|szc\s*tv|tele\s*1|beng[uü]\s*turk|ulke(?:\s*tv)?|24(?:\s*tv)|tgrt(?:\s*haber|\s*belgesel|\s*eu)?|be\s*in\s*(?:sports?|sport|movies|series|gurme|iz|box\s*office)(?:\s*[\w ]+)?|s\s*sport(?:\s*[12]|\s*plus)?|exxen(?:\s*spor)?|tivibu(?:\s*spor)?(?:\s*[0-9]+)?|dmax|tlc|minika\s*(?:cocuk|go)?|cartoon\s*network|disney\s*channel|diyanet\s*tv|semerkand\s*tv|dost\s*tv|mesaj\s*tv|meltem\s*tv|tv\s*net|tv\s*100|ekol\s*tv|flash\s*(?:tv|haber)|ak[it]t?\s*tv|cem\s*tv|cemre\s*tv|kral\s*(?:tv|pop)|power\s*turk|dream\s*turk|number\s*one\s*turk|t[aá]ytv|tay\s*tv|sportstv|fb\s*tv|bjk\s*tv|az\s*tv|idman(?:\s*tv)?|medeniyyet(?:\s*tv)?|ictimai(?:\s*tv)?|xazar\s*tv|xezer\s*tv|arb(?:\s*(?:24|gunes|tv))?|cbc\s*sport|atv\s*az|real\s*tv|space\s*tv|dalga\s*tv|dunya\s*tv|kibris\s*tv|brt\s*[12k]?|bayrak(?:\s*tv)?|genc\s*tv|ada\s*tv|sim\s*tv|kanal\s*t|kibris\s*genc\s*tv|qazaqstan|kazakh\s*tv|balapan|khabar(?:\s*24)?|qazsport|uzbekistan(?:\s*24)?|uzreport|yoshlar|sevimli|milliy\s*tv|mahalla|bolajon|sport\s*uz|alatoo\s*24|ktrk|ut rk|turkmenistan|altyn\s*asyr|yaslyk|miras|turkmen\s*owazy|ashgabat)(?:\s*\([^)]*\)|\s+(?:hd|sd|fhd|uhd|4k|[0-9]{3,4}p))*$",re.I)
TARGET=re.compile(r"(?<![a-z0-9])(?:tr|tur|turk|turkey|turkiye|turkish|turkce|az|aze|azerbaijan|azerbaycan|kktc|kibris|turkic|kz|kg|uz|tm)(?![a-z0-9])")
FOREIGN_TAG=re.compile(r"(?<![a-z0-9])(?:fr|de|us|uk|gb|ru|hu|in|ir|iq|sa|eg|pk|gr|it|es|pt|pl|nl|be|se|no|dk|fi|ro|bg|rs|hr|ua|cn|jp|kr|br|mx|ca|au|france|germany|english|french|german|russia)(?![a-z0-9])")
TURKISH_CHARS=re.compile(r"[ğüşıİöçĞÜŞÖÇ]")
DENY=re.compile(r"\b(?:encrypted|drm|sifreli|scrambled|blocked|yasakli|widevine|playready|clearkey|biss|arabi|arabic|russian|hungarian|macarca|rusca|world)\b",re.I)
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s.casefold().replace("ı","i")) if not unicodedata.combining(c))
def alias(s):
    s=norm(s)
    s=re.sub(r"\s*(?:\((?:[0-9]{3,4}[pi]|hd|sd|fhd|uhd|4k)\)|\[(?:not 24/7|geo-blocked)\]|(?:\s+)(?:[0-9]{3,4}[pi]|hd|sd|fhd|uhd|4k))\s*$","",s)
    return re.sub(r"[^a-z0-9]+","",s)
def catalogue(channels, streams):
    ids, names, urls=defaultdict(set),defaultdict(set),defaultdict(set)
    for row in channels:
        cid=row.get("id")
        if not cid: continue
        origin=row.get("country") or "UNKNOWN"
        ids[cid.casefold()].add(origin)
        for label in [row.get("name"),*(row.get("alt_names") or [])]:
            if isinstance(label,str) and alias(label): names[alias(label)].add(origin)
    for row in streams:
        if row.get("url"):
            urls[row["url"]].update(ids.get(str(row.get("channel")).casefold(),{"UNKNOWN"}))
    return ids,names,urls
def eligible(record, blocked, directory=None):
    if checksum(record_url(record).encode()) in blocked:
        return False
    original=record_name(record)
    name=norm(original)
    text=record.decode("utf-8")
    head=text.splitlines()[0]
    def attr(label):
        m=re.search(r'\b'+label+r'="([^"]*)"',head,re.I)
        return m[1] if m else ""
    def tags(label):
        return set(re.split(r"[,;|\s]+",norm(attr(label))))-{""}
    labels=" ".join([original,attr("tvg-name"),attr("tvg-id")])
    normalized=norm(labels)
    if DENY.search(normalized) or re.search(r"(?:#kodiprop|#extvlcopt).*?(?:license|key-system|decryption|drm)",norm(text)) or name.startswith("gs tv") or "kimligi dogrulanmadi" in normalized:
        return False
    country=tags("tvg-country")
    language=tags("tvg-language")
    if country and not country<=COUNTRIES or language and not language<=LANGUAGES:
        return False
    if FOREIGN_TAG.search(normalized) or re.search(r"\b(?:brazil|maldives|greece|italy|india|china|ukraine|denmark|czech republic|hungary|spain|portugal|canada|australia|indonesia|pakistan|thailand|vietnam|philippines|malaysia|bangladesh|georgia|armenia)\b",normalized):
        return False
    if directory is not None:
        ids,names,urls=directory
        exact=urls.get(record_url(record),set())
        identity=ids.get(attr("tvg-id").split("@",1)[0].casefold(),set())
        if exact and not exact<=ORIGINS or identity and not identity<=ORIGINS:
            return False
        if exact or identity:
            return True
        matches=names.get(alias(original),set()) | names.get(alias(attr("tvg-name")),set())
        if matches and matches<=ORIGINS:
            return True
        if matches and not matches&ORIGINS:
            return False
    if country or language or TARGET.search(normalized):
        return True
    # Dotted capital I is used in foreign archive transliteration and is not
    # nationality evidence. Ambiguous global brands require catalogue/region.
    if re.match(r"^(?:atv|star|now|fox|ntv|dmax|tlc|cartoon network|disney channel|space tv|real tv|be in|bein|show|360)(?:\s|$|\()",name):
        return False
    return bool(NAMES.fullmatch(name) or re.search(r"\b(?:turk|turkiye|azerbaycan|kibris|turkmen|kazak|kirgiz|ozbek)\w*\b",normalized))
def prepare(raw,blocked,directory=None):
    header,records=split_records(raw)
    idx=[i for i,r in enumerate(records) if key(category(r))==key("YABANCI ARŞİVİ")]
    if not idx or idx!=list(range(idx[0],idx[-1]+1)):
        raise ValueError("Noncontiguous foreign archive")
    selected=[i for i in idx if eligible(records[i],blocked,directory)]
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
    directory=catalogue(*(json.loads(fetch("https://iptv-org.github.io/api/"+n+".json",25_000_000)) for n in ("channels","streams")))
    proposal=prepare(raw,mandatory_category_blocks(a.locked.read_bytes()),directory)
    materialize(a.output,proposal)
    verify_payloads({str(f.relative_to(a.output)):f.read_bytes() for f in a.output.rglob("*") if f.is_file()},checksum(raw))
    print(json.dumps(dict(selected=len(proposal[1]["channels"]),physical_change=raw!=proposal[0],published=False,live_tests=0,deleted=0)))
if __name__=="__main__":
    main()
