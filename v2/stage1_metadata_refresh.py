#!/usr/bin/env python3
"""Read-only live metadata refresh. Outputs current XMLTV and exact evidence, never M3U.

Directory entries are hints. Empty fields can receive a proposal only after
an independent publisher page corroborates the exact stream URL and name.
The original playlist remains SHA-bound to the running foreign audit.
"""
import argparse
import gzip
import hashlib
import io
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from itertools import islice
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from v2.playlist_parts_manager import split_records, category
from v2.channel_command_engine import record_url
from v2.package2_evidence import assets, https_asset
from v2.shared_url_safe_probe import vetted_target, PinnedHTTPS, SafeFetchError
from v2.build_epg import programme_in_window
from v2.epg_integrity import parse_xmltv_time

ROOT = Path(__file__).resolve().parents[1]
PLAYLIST = ROOT / "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
API = "https://iptv-org.github.io/api/"
# Explicitly configured public feed URLs; never follow feed-supplied links.
# Primary Turkish guide published by epghost; remaining providers are ordered
# fallbacks, not competing declarations. Each must pass current exact-ID checks.
FEEDS = (
    "https://raw.githubusercontent.com/ahmethascelik/epghost/main/xmltv.xml",
)
BACKUP_FEEDS = (
    "https://raw.githubusercontent.com/trology85/iptv-epg-turkey/main/epg/turksat_epg.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_TR1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_TR3.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_CY1.xml.gz",
    "https://epgshare01.online/epgshare01/epg_ripper_KZ1.xml.gz",
    "https://www.open-epg.com/files/turkey2.xml.gz",
    "https://epg.today/free/rucis.xml.gz",
)
MAX_PUBLISHER_PAGES = 200

def digest(data):
    return hashlib.sha256(data).hexdigest()

def public_asset(url):
    if not https_asset(url):
        return False
    try:
        p = urlsplit(url)
        return not p.query and not p.fragment and not re.search(r'["<>]', url)
    except ValueError:
        return False

def fetch(url, limit, timeout=12):
    """Pinned public IP HTTPS, no redirects, credentials, query, range or truncation."""
    if not public_asset(url):
        raise ValueError("UNSAFE_ASSET_URL")
    scheme, host, port, ip, path = vetted_target(url)
    if scheme != "https" or port != 443:
        raise ValueError("UNSAFE_ASSET_TRANSPORT")
    connection = PinnedHTTPS(host, port, ip, timeout)
    try:
        connection.request("GET", path, headers={"Accept-Encoding": "identity",
            "User-Agent": "MADSC55-TV-V2-Metadata/1.0"})
        res = connection.getresponse()
        if res.status != 200:
            raise ValueError("ASSET_HTTP_" + str(res.status))
        if res.getheader("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("ASSET_ENCODING_UNSUPPORTED")
        length = res.getheader("Content-Length")
        if length is not None and (not length.isdecimal() or int(length) > limit):
            raise ValueError("ASSET_LENGTH_LIMIT")
        data = res.read(limit + 1)
        if not data or len(data) > limit or (length is not None and len(data) != int(length)):
            raise ValueError("ASSET_BODY_LIMIT")
        return data
    finally:
        connection.close()

def attr(head, key):
    matches = re.findall(r'(?<![\w-])' + re.escape(key) + r'="([^"]*)"', head)
    if len(matches) > 1:
        raise ValueError("DUPLICATE_METADATA_FIELD")
    return matches[0] if matches else ""

def playlist_rows(raw):
    _, blocks = split_records(raw)
    result = []
    for pos, block in enumerate(blocks, 1):
        try:
            head = block.splitlines()[0].decode("utf-8")
            # Keep name/country/language only as candidate hints.
            parts=re.split(r',(?=(?:[^"]*"[^"]*")*[^"]*$)',head,maxsplit=1)
            result.append({"position":pos, "record_sha256":digest(block),
                "name":parts[1].strip() if len(parts)==2 else "",
                "tvg_name":attr(head,"tvg-name"),
                "country":attr(head,"tvg-country"),"language":attr(head,"tvg-language"),
                "url":record_url(block), "group":category(block),
                "tvg_id":attr(head,"tvg-id"), "logo":attr(head,"tvg-logo")})
        except (ValueError, UnicodeError):
            # Preserve the record and explicitly report it as unparseable.
            result.append({"position":pos,"record_sha256":digest(block),
                "invalid":True})
    return result

def feed_xml(data):
    if data.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
            data = stream.read(100_000_001)
    if len(data) > 100_000_000 or b"<!ENTITY" in data.upper():
        raise ValueError("XMLTV_SIZE_OR_DTD")
    # Common XMLTV generators emit an inert standard declaration. Strip only
    # these exact literals before parsing; never resolve any external DTD.
    data=re.sub(br'<!DOCTYPE tv(?: SYSTEM ["\x27]xmltv\.dtd["\x27])?\s*>',b'',data,count=1)
    if b"<!DOCTYPE" in data.upper():
        raise ValueError("XMLTV_SIZE_OR_DTD")
    root = ET.fromstring(data)
    if root.tag != "tv":
        raise ValueError("NOT_XMLTV")
    return root

def collect_feed(root, wanted, now):
    """Exact unique declarations, with at least one currently airing programme."""
    counts = Counter(n.get("id") for n in root.findall("channel") if n.get("id") in wanted)
    declared = {cid for cid,n in counts.items() if n == 1}
    schedules = defaultdict(list)
    current = set()
    for p in root.findall("programme"):
        cid = p.get("channel")
        if cid not in declared or not programme_in_window(p, now, now + timedelta(days=4)):
            continue
        start, stop = parse_xmltv_time(p.get("start")), parse_xmltv_time(p.get("stop"))
        if start <= now < stop:
            current.add(cid)
        schedules[cid].append(p)
    return set(counts), {cid:schedules[cid] for cid in current}

def guide_key(value):
    """Normalize Turkish letters and terminal country/quality tags for EPG only."""
    if not isinstance(value,str):
        return ""
    value=unicodedata.normalize("NFKC",value).translate(str.maketrans({"İ":"i","ı":"i"})).casefold()
    value=unicodedata.normalize("NFKD",value)
    value="".join(c for c in value if not unicodedata.combining(c))
    for _ in range(4):
        value=re.sub(r"(?:[.@](?:tr|az|cy|tm|kz|uz|kg)|[\s._@(-]+(?:sd|hd|fhd|uhd|360p|480p|576p|720p|1080p|2160p)[)\]]*)\s*$","",value)
    return "".join(c for c in value if c.isalnum())


QUALITY_CLASSES = {"sd": {"sd", "360p", "480p", "576p"},
                   "hd": {"hd", "720p"}, "fhd": {"fhd", "1080p"},
                   "uhd": {"uhd", "2160p"}}


def xmltv_name_matches(root, labels_by_id, now):
    """Unique guide aliases only; keep distinct feed variants and publisher gate."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("UTC-aware guide clock required")
    now=now.astimezone(timezone.utc)
    by_id=defaultdict(list)
    by_key=defaultdict(set)
    owners=defaultdict(set)
    for cid,labels in labels_by_id.items():
        for label in [cid,*labels]:
            key=guide_key(label)
            if key:
                owners[key].add(cid.split("@",1)[0])
    for channel in root.findall("channel"):
        source_id=channel.get("id")
        if not source_id:
            continue
        by_id[source_id].append(channel)
        for label in [source_id,*[n.text for n in channel.findall("display-name")]]:
            key=guide_key(label)
            if key:
                by_key[key].add(source_id)
    matches={}
    for cid,labels in labels_by_id.items():
        if len(by_id[cid])==1:
            matches[cid]=cid
            continue
        if by_id[cid]:
            continue
        base,sep,variant=cid.partition("@")
        keys={guide_key(x) for x in [base,*labels]}-{""}
        hits=set()
        for key in keys:
            if owners[key]=={base}:
                hits.update(by_key[key])
        hits={x for x in hits if len(by_id[x])==1 and (x not in labels_by_id or x==cid)}
        if sep:
            # Do not silently substitute a different quality-specific guide.
            # Only explicit matching variant or a single unqualified station
            # guide shared by variants of the same catalogue station.
            explicit=set()
            neutral=set()
            requested = variant.casefold()
            compatible = next((values for values in QUALITY_CLASSES.values()
                               if requested in values), {requested})
            for source_id in hits:
                values=[source_id,*[n.text or "" for n in by_id[source_id][0].findall("display-name")]]
                tags=set()
                for value in values:
                    tags.update(re.findall(r"(?:^|[\s.@(_-])(sd|hd|fhd|uhd|360p|480p|576p|720p|1080p|2160p)(?=$|[\s.)_\]-])",value.casefold()))
                if tags and tags <= compatible and requested in tags:
                    explicit.add(source_id)
                elif not tags:
                    neutral.add(source_id)
            # Unqualified guides are not proof of a feed-specific identity.
            # Accept only when the feed's base ID is explicitly declared.
            hits=explicit or {x for x in neutral if x==base}
        if len(hits)==1:
            matches[cid]=next(iter(hits))
    reverse=defaultdict(set)
    for cid,source_id in matches.items():
        reverse[source_id].add(cid.split("@",1)[0])
    _,fresh=collect_feed(root,set(reverse),now)
    return {cid:(source_id,fresh[source_id]) for cid,source_id in matches.items()
            if len(reverse[source_id])==1 and source_id in fresh}


def xmltv_channel_level_hints(root, labels_by_id, now):
    """Find current station guides without establishing a particular feed variant."""
    base_labels = defaultdict(set)
    for channel_id, labels in labels_by_id.items():
        base_id, separator, _ = channel_id.partition("@")
        if separator:
            base_labels[base_id].update(labels)
    return xmltv_name_matches(root, base_labels, now)


def directory_index(channels, streams, logos):
    """Feed-specific, exact URL joins; conflicting or unknown mappings fail closed."""
    by_id = defaultdict(list)
    by_url = defaultdict(set)
    by_logo = defaultdict(list)
    for c in channels:
        if isinstance(c,dict) and isinstance(c.get("id"),str):
            by_id[c["id"]].append(c)
    for s in streams:
        if isinstance(s,dict) and isinstance(s.get("url"),str):
            cid, fid = s.get("channel"), s.get("feed")
            # Unknown or untyped claims must not disappear from ambiguity checks.
            if not isinstance(cid,str) or not cid or (fid is not None and not isinstance(fid,str)):
                by_url[s["url"]].add((None,None))
            else:
                by_url[s["url"]].add((cid,fid or None))
    for item in logos:
        if isinstance(item,dict) and isinstance(item.get("channel"),str):
            by_logo[item["channel"]].append(item)
    return by_id,by_url,by_logo

def normalized_label(value):
    # Preserve digits and language-specific letters; no fuzzy/transliterated matches.
    return " ".join(unicodedata.normalize("NFKC",value).casefold().split()) if isinstance(value,str) else ""

def tag_set(value):
    if isinstance(value,list):
        return {normalized_label(v) for v in value if isinstance(v,str) and v.strip()}
    if not isinstance(value,str):
        return set()
    return {normalized_label(v) for v in re.split(r"[,;|]",value) if v.strip()}

def name_index(index):
    by_id,_,_=index
    names=defaultdict(set)
    for cid,items in by_id.items():
        if len(items)!=1:
            continue
        c=items[0]
        for label in [c.get("name"),*(c.get("alt_names") or [])]:
            key=normalized_label(label)
            if key:
                names[key].add(cid)
    return names

def candidate_by_name(row,index,names,feed_ids=None):
    """Exact normalized name + explicit country; never sufficient for a patch."""
    by_id,by_url,by_logo=index
    # Never override conflicting or explicitly unknown stream claims.
    if by_url.get(row["url"]):
        return None
    labels={normalized_label(row.get(k)) for k in ("name","tvg_name")}-{""}
    countries=tag_set(row.get("country"))
    languages=tag_set(row.get("language"))
    if not labels or not countries:
        return None
    sets=[names.get(label,set()) for label in labels]
    if any(not x for x in sets):
        return None
    candidates=set.intersection(*sets)
    filtered=[]
    if feed_ids is None:
        feed_ids={cid for claims in by_url.values() for cid,fid in claims if fid}
    for cid in candidates:
        c=by_id[cid][0]
        if c.get("closed") or c.get("replaced_by") or not public_asset(c.get("website")):
            continue
        if not countries.intersection(tag_set(c.get("country"))):
            continue
        if languages and not languages.intersection(tag_set(c.get("languages"))):
            continue
        if row.get("tvg_id") and row["tvg_id"]!=cid:
            continue
        # A feed-specific ID cannot be inferred from a name alone.
        if cid in feed_ids:
            continue
        filtered.append(cid)
    if len(filtered)!=1:
        return None
    cid=filtered[0]
    c=by_id[cid][0]
    labels={x for x in [c.get("name"),*(c.get("alt_names") or [])] if isinstance(x,str) and x.strip()}
    logos={l["url"] for l in by_logo[cid] if l.get("in_use") is True
           and l.get("feed") in (None,"") and public_asset(l.get("url"))}
    return cid,c["website"],labels,logos

def directory_match(row, index):
    by_id,by_url,by_logo = index
    claims = by_url.get(row["url"],set())
    if len(claims) != 1:
        return None
    cid,fid = next(iter(claims))
    if cid is None or len(by_id.get(cid,[])) != 1:
        return None
    c = by_id[cid][0]
    if c.get("closed") or c.get("replaced_by") or not public_asset(c.get("website")):
        return None
    expected = cid + ("@" + fid if fid else "")
    if row["tvg_id"] and row["tvg_id"] != expected:
        return None
    aliases = c.get("alt_names")
    if isinstance(aliases, str):
        aliases = (aliases,)
    elif not isinstance(aliases, (list, tuple, set)):
        aliases = ()
    labels = {n.strip() for n in (c.get("name"), *aliases) if isinstance(n,str) and n.strip()}
    if not labels:
        return None
    logos = {l["url"] for l in by_logo[cid] if l.get("in_use") is True
             and l.get("feed") in (None,"",fid) and public_asset(l.get("url"))}
    return expected,c["website"],labels,logos

class PublisherPage(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.title = False
        self.labels = set()
        self.streams = set()
        self.images = set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self.title = True
        if tag == "meta" and a.get("property") == "og:title" and a.get("content"):
            self.labels.add(a["content"].strip())
        if tag in ("a","source","video"):
            value = a.get("href") if tag == "a" else a.get("src")
            if value:
                self.streams.add(urljoin(self.base,value))
        if tag == "img" and a.get("src") and a.get("alt"):
            self.images.add((urljoin(self.base,a["src"]),a["alt"].strip()))
    def handle_endtag(self, tag):
        if tag == "title":
            self.title = False
    def handle_data(self, data):
        if self.title and data.strip():
            self.labels.add(data.strip())

def metadata_failure_reason(error):
    """Report known transport and parser codes without including response text."""
    code = str(error)
    if isinstance(error, SafeFetchError) and code in {
        "DNS_UNVERIFIED", "PRIVATE_HOST", "PRIVATE_IP", "INVALID_URL", "UNSUPPORTED_PORT",
    }:
        return code
    if isinstance(error, ValueError) and re.fullmatch(
        r"ASSET_HTTP_[1-5][0-9]{2}|ASSET_(?:ENCODING_UNSUPPORTED|LENGTH_LIMIT|BODY_LIMIT)"
        r"|UNSAFE_ASSET_(?:URL|TRANSPORT)|XMLTV_SIZE_OR_DTD|NOT_XMLTV",
        code,
    ):
        return code
    return type(error).__name__


def confirm(row, match, active, read=fetch, decode_logo=None, *, diagnostics=None):
    """Never set verified flags on directory metadata alone."""
    expected, site, labels, logo_urls = match
    data = read(site, 2_000_000, 6)
    page = PublisherPage(site)
    page.feed(data.decode("utf-8", errors="strict"))
    label_matches = bool({normalized_label(label) for label in labels}
                         .intersection(normalized_label(label) for label in page.labels))
    stream_matches = row["url"] in page.streams
    if not label_matches or not stream_matches:
        if diagnostics is not None:
            missing = "LABEL_AND_STREAM" if not label_matches and not stream_matches else (
                "STREAM" if label_matches else "LABEL")
            diagnostics.append("PUBLISHER_" + missing + "_MISSING")
        return {}
    evidence = {"identity_evidence_verified":True,"observed_channel_id":expected}
    if not row["tvg_id"] and expected in active:
        evidence["epg"] = {"verified":True,"channel_id":expected,
                           "tvg_id":expected,"source_url":active[expected][0]}
    if not row["logo"] and decode_logo is not None:
        official = {url for url,alt in page.images if normalized_label(alt) in {normalized_label(x) for x in labels} and url in logo_urls
                    and urlsplit(url).hostname == urlsplit(site).hostname}
        if len(official) == 1:
            url = next(iter(official))
            try:
                payload = read(url, 4_000_000, 6)
                decode_logo(payload)
                evidence["logo"] = {"official_origin_verified":True,"content_verified":True,
                    "channel_id":expected,"url":url,"official_source_url":site,
                    "content_sha256":digest(payload)}
            except Exception:
                # A failed image must not erase separately verified EPG.
                pass
    values = assets(expected,evidence)
    changes = {key:val for key,val in values.items() if val is not None}
    if not changes:
        return {}
    return {"position":row["position"],"record_sha256":row["record_sha256"],
            "url_sha256":digest(row["url"].encode()),"changes":changes,
            "channel_id":expected,"publisher_page":site,
            "publisher_page_sha256":digest(data),"evidence":evidence}

def image_decode(data):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = 4_000_000
    with Image.open(io.BytesIO(data)) as im:
        if im.format not in {"PNG","JPEG","GIF","WEBP"} or im.width * im.height > 4_000_000:
            raise ValueError("UNSUPPORTED_LOGO")
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()

def guide_only_acceptance(row, match, active, matched_names, now):
    """Owner-approved guide association, not proof of broadcast or publisher identity."""
    cid=match[0]
    evidence=matched_names.get(cid)
    if not active_metadata_group(row.get("group")) or not evidence or cid not in active:
        return None
    source,programmes=active[cid]
    if source not in FEEDS+BACKUP_FEEDS or evidence.get("source_url")!=source:
        return None
    if not re.fullmatch(r"[a-f0-9]{64}",evidence.get("feed_sha256","")):
        return None
    provider=evidence.get("xmltv_channel_id")
    if not provider or not programmes or evidence.get("programmes")!=len(programmes):
        return None
    if row.get("tvg_id") not in ("",cid):
        return None
    if not all(p.get("channel")==provider and programme_in_window(p,now,now+timedelta(days=4)) for p in programmes):
        return None
    if not any(parse_xmltv_time(p.get("start"))<=now<parse_xmltv_time(p.get("stop")) for p in programmes):
        return None
    return {"position":row["position"],"record_sha256":row["record_sha256"],
            "channel_id":cid,"source_url":source,"xmltv_channel_id":provider,
            "feed_sha256":evidence["feed_sha256"],"programmes":len(programmes),
            "status":"ACCEPTED_GUIDE_ONLY","publisher_identity_verified":False,
            "automatic_apply":False}


def build_guide(active, rows, proposals, guide_only=()):
    existing = {r.get("tvg_id") for r in rows if r.get("tvg_id") in active}
    new = {p["changes"]["tvg_id"] for p in proposals if p["changes"].get("tvg_id")}
    root = ET.Element("tv",{"generator-info-name":"MADSC55-TV-V2 exact metadata refresh"})
    ids = sorted(existing | new | {p['channel_id'] for p in guide_only})
    for cid in ids:
        c = ET.SubElement(root,"channel",{"id":cid})
        ET.SubElement(c,"display-name").text = cid
    seen = set()
    for cid in ids:
        for p in active[cid][1]:
            key = (cid,parse_xmltv_time(p.get("start")),parse_xmltv_time(p.get("stop")),p.findtext("title"))
            if key in seen:
                continue
            seen.add(key)
            node = ET.SubElement(root,"programme",{"channel":cid,"start":p.get("start"),"stop":p.get("stop")})
            for name in ("title","sub-title","desc","category","episode-num"):
                for item in p.findall(name):
                    val = "".join(item.itertext()).strip()
                    if val:
                        ET.SubElement(node,name).text = val[:16000]
    return root, len(existing), len(new), len(seen)

def metadata_patch(raw, proposals):
    """SHA-bound metadata-only patch, with no playable URL or playlist writes."""
    _,blocks=split_records(raw)
    seen=set()
    operations=[]
    for p in proposals:
        pos=p["position"]
        if type(pos) is not int or not 1<=pos<=len(blocks) or pos in seen:
            raise ValueError("INVALID_PATCH_POSITION")
        seen.add(pos)
        block=blocks[pos-1]
        if digest(block)!=p["record_sha256"]:
            raise ValueError("STALE_PATCH_RECORD")
        url=record_url(block)
        if digest(url.encode())!=p["url_sha256"]:
            raise ValueError("STALE_PATCH_URL")
        head=block.splitlines()[0].decode("utf-8")
        expected=p["channel_id"]
        evidence=p["evidence"]
        if evidence.get("identity_evidence_verified") is not True or evidence.get("observed_channel_id")!=expected:
            raise ValueError("PATCH_IDENTITY_REQUIRED")
        allowed=assets(expected,evidence)
        fields={}
        for key,val in p["changes"].items():
            if key not in ("tvg_id","logo") or not isinstance(val,str) or not val or allowed.get(key)!=val:
                raise ValueError("INVALID_PATCH_FIELD")
            tag={"tvg_id":"tvg-id","logo":"tvg-logo"}[key]
            if attr(head,tag) or any(c in val for c in ('"','\r','\n','\x00')):
                raise ValueError("PATCH_OVERWRITE_OR_INVALID_VALUE")
            fields[tag]={"old":"","new":val}
        if fields:
            operations.append({"position":pos,"record_sha256":p["record_sha256"],
                               "url_sha256":p["url_sha256"],"fields":fields,
                               "publisher_page_sha256":p["publisher_page_sha256"]})
    return {"schema":1,"playlist_sha256":digest(raw),"record_count":len(blocks),
            "requires_fresh_evidence_and_explicit_authorization":True,
            "applied":False,"operations":operations}

def publisher_batches(groups, batch_count):
    remaining = iter(groups)
    for _ in range(batch_count):
        batch = list(islice(remaining, MAX_PUBLISHER_PAGES))
        if not batch:
            break
        yield batch


TARGET_COUNTRIES={"tr","az","kz","kg","uz","tm","cy"}
TARGET_LANGUAGES={"tur","tr","aze","az","kaz","kk","kir","ky","uzb","uz","tuk","tk"}

def target_directory_channel(c):
    countries=tag_set(c.get("country"))
    languages=tag_set(c.get("languages"))
    # Cyprus alone does not establish Northern Cyprus / Turkish broadcasting.
    return bool((countries & (TARGET_COUNTRIES-{"cy"})) or (languages & TARGET_LANGUAGES))

def turkish_metadata_channel(channel):
    """The owner limits playlist logos and EPG to Turkish stations."""
    return tag_set(channel.get("country")) == {"tr"}

# Explicit active categories from the canonical parts manifest. Unknown and
# hidden categories fail closed; never look up archived or backup records.
ACTIVE_METADATA_GROUPS = frozenset({
    "FAVORILER", "FAVORILER 1", "FAVORILER 2", "ULUSAL-HEPSI",
    "SINEMA", "HABER", "SPOR", "BELGESEL", "COCUK", "MUZIK", "YEREL", "DINI",
})

def active_metadata_group(group):
    if not isinstance(group,str):
        return False
    group=unicodedata.normalize("NFKD",group.translate(str.maketrans({"ı":"i","İ":"I"})))
    group="".join(c for c in group if not unicodedata.combining(c)).upper()
    group=re.sub(r"\s*\(\d+\)\s*$","",group)
    group=re.sub(r"^[^A-Z0-9]+","",group).strip()
    return group in ACTIVE_METADATA_GROUPS

def scoped_match(row,index,names,feed_ids,healthy):
    if not active_metadata_group(row.get("group")):
        return None
    if digest(row["url"].encode()) not in healthy:
        return None
    match=directory_match(row,index) or candidate_by_name(row,index,names,feed_ids)
    if not match:
        return None
    cid=match[0].split("@",1)[0]
    channels=index[0].get(cid,[])
    if len(channels)!=1 or not turkish_metadata_channel(channels[0]):
        return None
    return match

def metadata_scope(locked_inventory, observations):
    """No network until current mandatory exclusions and verified clear target evidence exist."""
    if locked_inventory is None:
        return set()
    from package_a_transaction import mandatory_category_blocks, verified_target
    blocked=mandatory_category_blocks(locked_inventory)
    return {row["url_sha256"] for row in observations if verified_target(row,blocked)}

def run(output, batch_count=1, history=None, fresh_av=(), *, require_programmes=True, match_display_names=True,
        locked_inventory=None, verified_scope=()):
    raw = PLAYLIST.read_bytes()
    from v2.stage2_unified_runner import history_urls
    from v2.current_playlist_checkpoint import verify
    verify(raw)
    if history is None:
        raise ValueError("REVIEWED_AV_HISTORY_REQUIRED")
    healthy=history_urls(history.read_bytes())
    from v2.discovery_metadata_queue import positive_av
    healthy.update(positive_av(fresh_av))
    authorized=metadata_scope(locked_inventory,list(fresh_av)+list(verified_scope))
    healthy.intersection_update(authorized)
    rows = playlist_rows(raw)
    valid = [r for r in rows if not r.get("invalid") and active_metadata_group(r.get("group")) and digest(r["url"].encode()) in healthy]
    now = datetime.now(timezone.utc)
    sources = []
    candidates = []
    exact_count=0
    name_count=0
    scoped=[]
    try:
        metadata = []
        for name in ("channels","streams","logos") if valid else ():
            payload = fetch(API + name + ".json",25_000_000)
            obj = json.loads(payload)
            if not isinstance(obj,list):
                raise ValueError("BAD_DIRECTORY")
            metadata.append(obj)
            sources.append({"source":API+name+".json","sha256":digest(payload),"status":"ok"})
        index = directory_index(*metadata) if valid else ({},{},{})
        names = name_index(index) if valid else {}
        # Bound feed-specific exclusion to a precomputed set rather than scanning per record.
        feed_ids={cid for claims in index[1].values() for cid,fid in claims if fid}
        for row in valid:
            match=scoped_match(row,index,names,feed_ids,healthy)
            if match is None:
                continue
            scoped.append((row,match))
            if not row["tvg_id"] or not row["logo"]:
                if directory_match(row,index) is not None:
                    exact_count+=1
                else:
                    name_count+=1
                candidates.append((row,match))
    except Exception as exc:
        sources.append({"source":"iptv-org-directory","status":"failed","error":type(exc).__name__})
        candidates = []
        scoped=[]
    # Record standard directory IDs as hints even if guide/publisher data is
    # unavailable. These are not verified patches and cannot mutate the playlist.
    id_candidates = [{"position":r["position"],"record_sha256":r["record_sha256"],
                      "url_sha256":digest(r["url"].encode()),"candidate_tvg_id":m[0],
                      "name_matches_directory":bool({normalized_label(r.get("name")),normalized_label(r.get("tvg_name"))}.intersection({normalized_label(n) for n in m[2]})-{""}),
                      "status":"UNVERIFIED_DIRECTORY_HINT"}
                     for r,m in scoped if not r["tvg_id"]]
    wanted = {m[0] for _,m in scoped}
    declarations = Counter()
    active = {}
    alias_evidence = {}
    channel_level_hints = set()
    labels_by_id = defaultdict(set)
    for _, m in scoped:
        labels_by_id[m[0]].update(m[2])
    def record_aliases(root, url, payload):
        if not match_display_names:
            return
        channel_level_hints.update(xmltv_channel_level_hints(root, labels_by_id, now))
        for cid, (source_id, progs) in xmltv_name_matches(root, labels_by_id, now).items():
            alias_evidence.setdefault(cid, []).append((url, source_id, progs, digest(payload)))
    for url in FEEDS if wanted else ():
        try:
            data = fetch(url,30_000_000,20)
            root = feed_xml(data)
            claimed, fresh = collect_feed(root,wanted,now)
            record_aliases(root, url, data)
            declarations.update(claimed)
            for cid,progs in fresh.items():
                active[cid] = (url,progs)
            sources.append({"source":url,"status":"ok","sha256":digest(data),"fresh_matching_ids":len(fresh),
                            "channel_count":len(root.findall("channel")),"programme_count":len(root.findall("programme")),
                            "current_programme_count":sum(programme_in_window(p,now,now+timedelta(seconds=1)) for p in root.findall("programme"))})
        except Exception as exc:
            sources.append({"source":url,"status":"failed","error":type(exc).__name__,
                            "reason":metadata_failure_reason(exc)})
    # Conflicting declarations across feeds are not silently merged.
    conflicting_ids = sum(declarations[cid] != 1 for cid in active)
    active = {cid:val for cid,val in active.items() if declarations[cid] == 1}
    # Ordered backup feeds cover missing exact IDs only. Never replace a
    # primary match or resolve a primary conflict by guessing.
    remaining = wanted - set(active) - {cid for cid,n in declarations.items() if n>1}
    for url in BACKUP_FEEDS:
        if not remaining:
            break
        try:
            data=fetch(url,30_000_000,20)
            root=feed_xml(data)
            _,fresh=collect_feed(root,remaining,now)
            record_aliases(root, url, data)
            for cid,progs in fresh.items():
                active[cid]=(url,progs)
            remaining.difference_update(fresh)
            sources.append({"source":url,"status":"ok","sha256":digest(data),"fresh_matching_ids":len(fresh)})
        except Exception as exc:
            sources.append({"source":url,"status":"failed","error":type(exc).__name__,
                            "reason":metadata_failure_reason(exc)})
    matched_names = {}
    for cid, observations in alias_evidence.items():
        if cid in active or declarations[cid] > 1:
            continue
        # Ordered feeds are fallbacks; conflicting provider IDs remain visible
        # but are not used to create an automatic proposal.
        if len({item[1] for item in observations}) != 1:
            continue
        url, source_id, progs, sha = observations[0]
        active[cid] = (url, progs)
        matched_names[cid] = {"source_url":url,"xmltv_channel_id":source_id,
                              "feed_sha256":sha,"programmes":len(progs),
                              "status":"CURRENT_XMLTV_NAME_MATCH_PUBLISHER_PENDING"}
    for candidate in id_candidates:
        base_id, separator, _ = candidate["candidate_tvg_id"].partition("@")
        if separator and base_id in channel_level_hints:
            candidate["channel_level_xmltv_hint"] = True
        match = matched_names.get(candidate["candidate_tvg_id"])
        if match:
            candidate["xmltv_match"] = match
    eligible = [(r,m) for r,m in scoped if not r["tvg_id"] or m[0] in active or (not r["logo"] and m[3])]
    # Deduplicate exact identical publisher checks by stream and channel, without
    # conflating the positions of duplicate playlist records.
    grouped = defaultdict(list)
    for r,m in eligible:
        grouped[(r["url"],m[0],r["tvg_id"],r["logo"])].append((r,m))
    def check(group):
        row, match = group[0]
        diagnostics = []
        try:
            proposal = confirm(row, match, active, decode_logo=image_decode, diagnostics=diagnostics)
            # Only an existing ID without an asset change needs the guide fallback.
            if not proposal and row["tvg_id"] and match[0] in active and not diagnostics:
                proposal = confirm(dict(row, tvg_id=""), match, active, diagnostics=diagnostics)
                if proposal:
                    proposal["changes"] = {}
            if not proposal:
                return [], diagnostics[-1] if diagnostics else "NO_VERIFIED_ASSET"
            return [dict(proposal, position=r["position"], record_sha256=r["record_sha256"])
                    for r, _ in group], "VERIFIED"
        except Exception as exc:
            return [], metadata_failure_reason(exc)

    proposals = []
    publisher_diagnostics = Counter()
    checked = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        for batch in publisher_batches(grouped.values(), batch_count):
            for verified, reason in pool.map(check, batch):
                proposals.extend(verified)
                publisher_diagnostics[reason] += 1
            checked += len(batch)
            print(f"Publisher groups checked: {checked}/{len(grouped)}", flush=True)
    verified_positions={p["position"] for p in proposals}
    proposals=[p for p in proposals if p["changes"]]
    proposals.sort(key=lambda p:p["position"])
    # Only independently unambiguous directory URL claims qualify for the
    # guide-only route. Name-only stream matches cannot bypass publisher review.
    guide_only=[]
    for row,match in scoped:
        if row["position"] in verified_positions or directory_match(row,index)!=match:
            continue
        accepted=guide_only_acceptance(row,match,active,matched_names,now)
        if accepted:
            guide_only.append(accepted)
    accepted_positions={p["position"] for p in guide_only}
    for candidate in id_candidates:
        if candidate["position"] in accepted_positions:
            candidate["status"]="ACCEPTED_GUIDE_ONLY_PUBLISHER_UNVERIFIED"
    guide,existing,new,programmes = build_guide(active,[r for r,_ in scoped if r["position"] in verified_positions],proposals,guide_only)
    if PLAYLIST.read_bytes() != raw:
        raise RuntimeError("PLAYLIST_CHANGED_DURING_REFRESH")
    report = {"schema":1,"created_utc":now.isoformat(),"playlist_sha256":digest(raw),
              "records":len(rows),"unparseable_records":sum(bool(r.get("invalid")) for r in rows),
              "inactive_category_excluded":sum(not r.get("invalid") and not active_metadata_group(r.get("group")) for r in rows),
              "scope":"REVIEWED_AV_TURKIC_DIRECTORY_AND_PUBLISHER_ONLY",
              "scope_candidates":len(scoped),"scope_excluded":len(rows)-len(scoped),
              "missing_tvg_id":sum(not r["tvg_id"] for r,_ in scoped),
              "unverified_tvg_id_candidates":len(id_candidates),
              "channel_level_xmltv_hint_candidates":sum(bool(x.get("channel_level_xmltv_hint")) for x in id_candidates),
              "current_xmltv_name_matched_candidates":sum("xmltv_match" in x for x in id_candidates),
              "current_xmltv_name_matched_programmes":sum(x["programmes"] for x in matched_names.values()),
              "missing_logo":sum(not r["logo"] for r,_ in scoped),
              "directory_exact_candidates":exact_count,"directory_name_country_candidates":name_count,
              "publisher_verification_diagnostics":dict(publisher_diagnostics),
              "publisher_checks_selected":checked,"publisher_checks_pending":len(grouped)-checked,
              "existing_exact_current_epg_ids":existing,"proposed_new_epg_ids":new,
              "proposed_tvg_id_records":sum("tvg_id" in p["changes"] for p in proposals),
              "proposed_logo_records":sum("logo" in p["changes"] for p in proposals),
              "programmes":programmes,"guide_only_accepted_records":len(guide_only),
              "guide_only_accepted_ids":len({p["channel_id"] for p in guide_only}),"sources":sources,
              "feed_diagnostics":{"feeds_ok":sum(s["status"]=="ok" for s in sources if s["source"] in FEEDS+BACKUP_FEEDS),
                  "feeds_failed":sum(s["status"]=="failed" for s in sources if s["source"] in FEEDS+BACKUP_FEEDS),
                  "wanted_ids":len(wanted),"active_unambiguous_ids":len(active),"conflicting_ids":conflicting_ids},
              "playlist_records_modified":0,"published":False,
              "policy":"Guide-only acceptance uses approved current XMLTV and exact catalogue URL; publisher verification remains required for metadata patches. No automatic playlist mutation."}
    output.mkdir(parents=True,exist_ok=False)
    (output/"metadata-report.json").write_text(json.dumps(report,indent=2)+"\n")
    (output/"verified-metadata-proposals.json").write_text(json.dumps({"playlist_sha256":digest(raw),"proposals":proposals},indent=2)+"\n")
    (output/"tvg-id-candidates.json").write_text(json.dumps({"playlist_sha256":digest(raw),"candidates":id_candidates,"automatic_apply":False},indent=2)+"\n")
    (output/"guide-only-acceptance.json").write_text(json.dumps({"playlist_sha256":digest(raw),"records":guide_only,"automatic_apply":False},indent=2)+"\n")
    (output/"metadata-only-patch.json").write_text(json.dumps(metadata_patch(raw,proposals),indent=2)+"\n")
    if programmes:
        ET.ElementTree(guide).write(output/"madsc-epg.xml",encoding="utf-8",xml_declaration=True)
    print(json.dumps({k:v for k,v in report.items() if k != "sources"}))
    if require_programmes and not programmes:
        raise SystemExit("No unambiguous currently airing exact-ID guide; no XMLTV published")
    return report

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--publisher-batches", type=int, choices=range(1, 11), default=1)
    parser.add_argument("--history",type=Path,required=True)
    parser.add_argument("--locked",type=Path)
    parser.add_argument("--verified-scope",type=Path)
    args = parser.parse_args()
    observations=json.loads(args.verified_scope.read_text()) if args.verified_scope else []
    run(args.output, args.publisher_batches,args.history,match_display_names=True,
        locked_inventory=args.locked.read_bytes() if args.locked else None,verified_scope=observations)

if __name__ == "__main__":
    main()
