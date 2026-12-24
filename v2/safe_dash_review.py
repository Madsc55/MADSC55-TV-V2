"""Bounded clear DASH SegmentList sampling, with local-only FFmpeg.
Unsupported MPD layouts, protection and incomplete samples fail closed.
No live access at import, no channel admission or playlist publication.
"""
import os
import math
import re
import subprocess
import xml.etree.ElementTree as ET
from urllib.parse import urljoin, urlsplit
from v2.shared_url_safe_probe import vetted_target, PinnedHTTPS, SafeFetchError
from v2.shared_url_identity import url_hashes

MAX_MPD = 256000
MAX_FRAGMENT = 8 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
MAX_SEGMENTS = 12

def local(tag):
    return tag.rsplit("}", 1)[-1]

def children(node, name):
    return [c for c in node if local(c.tag) == name]

def one(node, name):
    rows = children(node, name)
    if len(rows) != 1:
        raise ValueError("Unsupported DASH structure")
    return rows[0]

def same_origin(root, ref, blocked):
    if not isinstance(ref, str) or not ref or len(ref) > 2048 or any(ord(c) <= 32 or c == "\\" for c in ref):
        raise ValueError("Invalid DASH reference")
    u = urljoin(root, ref)
    a, b = urlsplit(root), urlsplit(u)
    if (a.scheme != "https" or b.scheme != "https" or not a.hostname
            or a.hostname != b.hostname or a.port not in (None, 443)
            or b.port not in (None, 443) or b.username is not None
            or b.password is not None or b.fragment or url_hashes(u) & blocked):
        raise ValueError("DASH origin or exclusion violation")
    return u

def plan_mpd(data, root, blocked):
    if blocked is None:
        raise ValueError("Authenticated exclusions required")
    same_origin(root, root, blocked)
    if not isinstance(data, bytes) or not 0 < len(data) <= MAX_MPD:
        raise ValueError("Invalid MPD size")
    text = data.decode("utf-8-sig")
    if "<!" in text or "<?" in text.replace('<?xml version="1.0" encoding="UTF-8"?>', "", 1):
        raise ValueError("XML declarations or entities unsupported")
    mpd = ET.fromstring(text)
    if local(mpd.tag) != "MPD" or mpd.get("type", "static") not in {"static", "dynamic"}:
        raise ValueError("Invalid MPD")
    forbidden = {"ContentProtection","pssh","SegmentTemplate","SegmentBase","Location","PatchLocation","UTCTiming","BaseURL","EventStream"}
    for node in mpd.iter():
        if local(node.tag) in forbidden or any(local(k) in {"href","default_KID","mediaRange","range","indexRange","index"} for k in node.attrib):
            raise ValueError("Protected or unsupported MPD feature")
    period = one(mpd, "Period")
    tracks = {}
    for adaptation in children(period, "AdaptationSet"):
        kind = adaptation.get("contentType") or adaptation.get("mimeType", "").split("/")[0]
        if kind not in {"video", "audio"}:
            continue
        if kind in tracks:
            raise ValueError("Ambiguous DASH tracks")
        rep = one(adaptation, "Representation")
        mime = rep.get("mimeType", adaptation.get("mimeType", ""))
        if mime != kind + "/mp4":
            raise ValueError("Unsupported DASH media")
        lists = children(rep, "SegmentList") + children(adaptation, "SegmentList")
        if len(lists) != 1:
            raise ValueError("Unsupported DASH segment layout")
        seg = lists[0]
        init = one(seg, "Initialization").get("sourceURL")
        refs = children(seg, "SegmentURL")
        if not 1 <= len(refs) <= 2000:
            raise ValueError("Invalid DASH segment inventory")
        tracks[kind] = [same_origin(root, init, blocked)] + [
            same_origin(root, x.get("media"), blocked) for x in refs[-MAX_SEGMENTS:]]
    if set(tracks) != {"video", "audio"}:
        raise ValueError("Both DASH tracks required")
    return tracks

def fetch_complete(url, limit, timeout=8):
    scheme, host, port, ip, path = vetted_target(url)
    if scheme != "https" or port != 443:
        raise SafeFetchError("HTTPS_REQUIRED")
    conn = PinnedHTTPS(host, port, ip, timeout)
    try:
        conn.request("GET", path, headers={"Accept-Encoding":"identity"})
        res = conn.getresponse()
        length = res.getheader("Content-Length")
        if (res.status != 200 or res.getheader("Content-Encoding","identity").lower() != "identity"
                or length is None or not length.isdecimal() or not 0 < int(length) <= limit):
            raise SafeFetchError("DASH_INCOMPLETE_RESPONSE")
        raw = res.read(limit + 1)
        if len(raw) != int(length):
            raise SafeFetchError("DASH_INCOMPLETE_RESPONSE")
        return raw
    finally:
        conn.close()

def validate_fragment(data, init):
    """Reject manifests, unknown boxes and declared protected sample entries."""
    if not isinstance(data, bytes) or not 8 <= len(data) <= MAX_FRAGMENT:
        raise ValueError("Invalid fMP4")
    allowed = {b"ftyp", b"moov", b"styp", b"moof", b"mdat", b"sidx", b"free", b"emsg", b"prft"}
    tags = set()
    offset = 0
    while offset < len(data):
        if len(data)-offset < 8:
            raise ValueError("Truncated fMP4 box")
        size = int.from_bytes(data[offset:offset+4], "big")
        tag = data[offset+4:offset+8]
        if size < 8 or offset+size > len(data) or tag not in allowed:
            raise ValueError("Unsupported fMP4 box")
        tags.add(tag)
        offset += size
    if any(x in data for x in (b"pssh", b"sinf", b"encv", b"enca", b"senc", b"tenc", b"saiz", b"saio")):
        raise ValueError("Potentially protected fMP4")
    if not ({b"ftyp",b"moov"} <= tags if init else {b"moof",b"mdat"} <= tags):
        raise ValueError("Incomplete fMP4")
    return data

def decode_track(data, kind, *, seconds=60, runner=subprocess.run):
    if kind not in {"video","audio"} or type(seconds) is not int or not 1 <= seconds <= 60:
        raise ValueError("Invalid local decode settings")
    filt = "showinfo" if kind == "video" else "ashowinfo"
    cmd = ["/usr/bin/ffmpeg","-nostdin","-hide_banner","-nostats","-loglevel","info",
           "-threads","1","-protocol_whitelist","pipe","-f","mov","-i","pipe:0",
           "-map","0:" + kind[0] + ":0","-vf" if kind=="video" else "-af",filt,
           "-t",str(seconds+0.5),"-f","null","pipe:1"]
    result = runner(cmd,input=data,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,
                    timeout=seconds+30,check=False,env={"PATH":"/usr/bin:/bin","LANG":"C"})
    logs = result.stderr.decode("utf-8",errors="replace")
    times=[]
    invalid=False
    for line in logs.splitlines():
        if "Parsed_"+filt not in line:
            continue
        match=re.search(r"\bpts_time:(\S+)",line)
        if not match:
            continue
        try:
            value=float(match.group(1))
        except (ValueError,OverflowError):
            invalid=True
            continue
        if not math.isfinite(value):
            invalid=True
            continue
        times.append(value)
    span=max(times)-min(times) if len(times)>1 else 0
    if not math.isfinite(span):
        invalid=True
        span=0
    steps=[b-a for a,b in zip(times,times[1:])]
    contiguous=(not invalid and len(times)>=3 and all(0<step<=0.5 for step in steps))
    decoded=result.returncode==0 and len(times)>1 and not invalid
    return {"decoded":decoded,"seconds":round(span,3),
            "contiguous_timestamps":contiguous,
            "full_sample":decoded and contiguous and span>=seconds-0.5}

def review_dash(url, blocked, *, read=fetch_complete, runner=subprocess.run, seconds=60):
    """Explicit selected-URL review only; independent tracks are not A/V sync proof."""
    if blocked is None:
        raise ValueError("Authenticated exclusions required")
    same_origin(url,url,blocked)
    if type(seconds) is not int or not 1<=seconds<=60:
        raise ValueError("Invalid sample duration")
    plan = plan_mpd(read(url,MAX_MPD),url,blocked)
    budget = MAX_TOTAL
    evidence = {}
    for kind, refs in plan.items():
        chunks=[]
        for i, ref in enumerate(refs):
            if budget <= 0:
                raise ValueError("DASH byte budget exceeded")
            raw=read(ref,min(MAX_FRAGMENT,budget))
            if len(raw)>budget:
                raise ValueError("DASH byte budget exceeded")
            chunks.append(validate_fragment(raw,i==0))
            budget-=len(raw)
        evidence[kind]=decode_track(b"".join(chunks),kind,seconds=seconds,runner=runner)
    return {"status":"LOCAL_DASH_TRACKS_OBSERVED","tracks":evidence,
            "av_sync_verified":False,"production_accepted":False}


def review_selected_dash(row,blocked,*,read=fetch_complete,runner=subprocess.run,seconds=60):
    """Require independent target and rights evidence before DASH network access."""
    from v2.block3_turkic_admission import ORIGINS
    from v2.shared_url_identity import normalized_url
    if (blocked is None or not normalized_url(row.get("url"))
            or row.get("origin") not in ORIGINS
            or any(row.get(k) is not True for k in ("origin_review_verified","identity_evidence_verified","distribution_rights_verified"))
            or url_hashes(row["url"]) & blocked):
        raise ValueError("Unreviewed DASH source")
    return review_dash(row["url"],blocked,read=read,runner=runner,seconds=seconds)
