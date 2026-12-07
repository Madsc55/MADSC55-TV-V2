"""Fixed owner command: move independently verified clear target streams to the archive prefix.
No broad stream scan, deletion, metadata lookup, or automated repository write.
"""
import argparse
import re
import ssl
import subprocess
import http.client
import json
from pathlib import Path
from urllib.parse import urlsplit, urljoin
from collections import Counter
from v2.playlist_parts_manager import PLAYLIST, PARTS, MANIFEST, checksum, split_records, category
from v2.channel_command_engine import key, record_url, record_name
from v2.package_a_transaction import mandatory_category_blocks
from v2.paket3_scoped_checkpoint import prepare, FOREIGN
from v2.stage1_metadata_refresh import fetch, directory_index, directory_match, playlist_rows
from v2.stage2_unified_runner import publisher_identity
from v2.block3_turkic_admission import ORIGINS, allowed, verified
from v2.clear_stream_policy import manifest_status
from shared_url_safe_probe import bounded_get, SafeFetchError, owner_iptv_scope, vetted_target
from v2.shared_url_safe_probe import SafeFetchError as PackageSafeFetchError
from v2.turkish_hls_safe_segments import parse_hls_media_playlist
from v2.foreign_archive_apply import materialize
from v2.owner_physical_pr import verify_payloads
from nonforeign_fresh_full import review
from yedekler_quality_review import get_quality_decoder

def candidates(raw, index, blocked):
    records=split_records(raw)[1]
    for row in playlist_rows(raw):
        if row.get("invalid") or key(row.get("group",""))!=FOREIGN:
            continue
        url=row["url"]
        sha=checksum(url.encode())
        if sha in blocked or record_name(records[row["position"]-1])=="GS TV (576P)":
            continue
        if not urlsplit(url).path.lower().endswith(".m3u8"):
            continue
        match=directory_match(row,index)
        if not match:
            continue
        origin=str(index[0][match[0].split("@",1)[0]][0].get("country","")).upper()
        if origin not in ORIGINS:
            continue
        yield dict(row,url_sha256=sha,provider="official_tv",origin=origin)

def error_code(exc):
    # Never include arbitrary exception text (it may contain a private URL).
    if isinstance(exc, (TimeoutError, subprocess.TimeoutExpired)):
        return "TIMEOUT"
    if isinstance(exc, ssl.SSLError):
        return "TLS_ERROR"
    if isinstance(exc, (SafeFetchError, PackageSafeFetchError)):
        code=str(exc)
        return code if re.fullmatch(r"[A-Z][A-Z0-9_]{0,63}",code) else "SAFE_FETCH_ERROR"
    if isinstance(exc, ValueError):
        code=str(exc)
        return code if re.fullmatch(r"[A-Z][A-Z0-9_]{0,63}",code) else "VALIDATION_REJECTED"
    if isinstance(exc, http.client.HTTPException):
        return "HTTP_PROTOCOL_ERROR"
    if isinstance(exc, OSError):
        return "CONNECTION_OR_IO_ERROR"
    return "UNKNOWN_ERROR"

def retry_public_read(read, *args):
    # Retry only transient transport failures; never retry policy blocks.
    for attempt in range(2):
        try:
            return read(*args)
        except (SafeFetchError,PackageSafeFetchError, ValueError, OSError, TimeoutError, http.client.HTTPException) as exc:
            if attempt or error_code(exc) not in {"TIMEOUT","CONNECTION_OR_IO_ERROR","FETCH_FAILED","HTTP_PROTOCOL_ERROR"}:
                raise

def retry_publisher_read(url, limit, timeout):
    return retry_public_read(fetch,url,limit,max(timeout,12))

def parse_owner_clear_media(data, url):
    """Owner-only HLS compatibility; the separate locked capture policy is unchanged."""
    from decimal import Decimal, InvalidOperation
    if manifest_status(data)!="CLEAR" or len(data)>65536:
        raise SafeFetchError("HLS_NOT_CLEAR")
    try:
        text=data.decode("utf-8-sig")
    except UnicodeError:
        raise SafeFetchError("INVALID_HLS_TEXT") from None
    if any(ord(ch)<32 and ch not in "\r\n" for ch in text) or "\x7f" in text:
        raise SafeFetchError("INVALID_HLS_TEXT")
    lines=[line.strip() for line in text.splitlines() if line.strip()]
    if not lines or lines[0]!="#EXTM3U":
        raise SafeFetchError("INVALID_HLS_HEADER")
    origin=urlsplit(url)
    segments=[]
    pending=False
    target=False
    end=False
    duration=Decimal(0)
    for line in lines[1:]:
        if end:
            raise SafeFetchError("INVALID_HLS_END")
        if pending:
            if line.startswith("#") or len(line)>4096 or any(ord(ch)<=32 or ch=="\\" for ch in line):
                raise SafeFetchError("INVALID_HLS_SEGMENT")
            ref=urlsplit(line)
            if ref.fragment or ref.username is not None or ref.password is not None or not ref.path:
                raise SafeFetchError("INVALID_HLS_SEGMENT")
            dest=urljoin(url,line)
            p=urlsplit(dest)
            if (p.scheme,p.hostname,p.port or (443 if p.scheme=="https" else 80)) != (origin.scheme,origin.hostname,origin.port or (443 if origin.scheme=="https" else 80)):
                raise SafeFetchError("UNVERIFIED_SEGMENT_ORIGIN")
            if "%" in ref.path or any(x in line.lower() for x in ("%0a","%0d","%00")):
                raise SafeFetchError("INVALID_HLS_SEGMENT")
            segments.append(dest)
            if len(segments)>256:
                raise SafeFetchError("HLS_SEGMENT_LIMIT")
            pending=False
        elif line.startswith("#EXTINF:"):
            try:
                value=Decimal(line[8:].split(",",1)[0])
            except InvalidOperation:
                raise SafeFetchError("INVALID_HLS_DURATION") from None
            if "," not in line or not value.is_finite() or not 0<value<=120:
                raise SafeFetchError("INVALID_HLS_DURATION")
            duration+=value
            if duration>14400:
                raise SafeFetchError("HLS_DURATION_LIMIT")
            pending=True
        elif re.fullmatch(r"#EXT-X-TARGETDURATION:[0-9]{1,3}",line):
            if target or not 1<=int(line.split(":")[1])<=120:
                raise SafeFetchError("INVALID_HLS_TARGET_DURATION")
            target=True
        elif line=="#EXT-X-ENDLIST":
            end=True
        elif (line in {"#EXT-X-INDEPENDENT-SEGMENTS","#EXT-X-DISCONTINUITY","#EXT-X-GAP","#EXT-X-KEY:METHOD=NONE"}
              or re.fullmatch(r"#EXT-X-(?:VERSION|MEDIA-SEQUENCE|DISCONTINUITY-SEQUENCE):[0-9]{1,15}",line)
              or re.fullmatch(r"#EXT-X-PLAYLIST-TYPE:(?:VOD|EVENT)",line)
              or re.fullmatch(r"#EXT-X-PROGRAM-DATE-TIME:[0-9TtZz:+.\-]{10,40}",line)):
            continue
        else:
            raise SafeFetchError("UNSUPPORTED_HLS_MEDIA_TAG")
    if pending or not target or not segments:
        raise SafeFetchError("INCOMPLETE_HLS_MEDIA")
    return tuple(segments)

def clear_hls_tree(url, read=None):
    """Prove every advertised variant clear before admission; never fetch keys."""
    read = read or (lambda u: retry_public_read(
        lambda address,limit,timeout: bounded_get(address,limit,timeout,return_final=True),
        u,65536,12))
    visited=set()
    def visit(address,depth):
        if depth>2 or len(visited)>=16 or address in visited:
            raise SafeFetchError("HLS_TREE_LIMIT")
        visited.add(address)
        data,final=read(address)
        status=manifest_status(data)
        if status=="ENCRYPTED":
            raise SafeFetchError("ENCRYPTED_HLS_UNSUPPORTED")
        if status=="CLEAR":
            parse_owner_clear_media(data,final)
            return
        try:
            lines=[line.strip() for line in data.decode("utf-8-sig").splitlines() if line.strip()]
        except UnicodeError:
            raise SafeFetchError("UNKNOWN_HLS_FORMAT") from None
        if not lines or lines[0]!="#EXTM3U":
            raise SafeFetchError("UNKNOWN_HLS_FORMAT")
        pending=False
        variants=[]
        for line in lines[1:]:
            if pending:
                if line.startswith("#"):
                    raise SafeFetchError("INVALID_HLS_MASTER")
                variants.append(urljoin(final,line))
                pending=False
            elif line.startswith("#EXT-X-STREAM-INF:"):
                pending=True
            elif line=="#EXT-X-INDEPENDENT-SEGMENTS" or re.fullmatch(r"#EXT-X-VERSION:[0-9]{1,2}",line):
                continue
            else:
                raise SafeFetchError("UNSUPPORTED_HLS_MASTER_TAG")
        if pending or not variants or len(variants)>8 or len(set(variants))!=len(variants):
            raise SafeFetchError("INVALID_HLS_MASTER")
        for variant in variants:
            if urlsplit(final).scheme=="https" and urlsplit(variant).scheme!="https":
                raise SafeFetchError("HTTPS_DOWNGRADE_BLOCKED")
            visit(variant,depth+1)
    visit(url,0)
    return True

def collect(raw, index, blocked, decoder):
    observations=[]
    counts=Counter()
    for row in candidates(raw,index,blocked):
        counts["catalogue_target"]+=1
        phase="publisher"
        try:
            # Owner-approved catalogue mode: candidates already require an exact,
            # unique directory URL and target origin; clear live AV remains mandatory.
            row.update(origin_review_verified=True,identity_evidence_verified=True,
                       identity_basis="EXACT_DIRECTORY_URL_OWNER_APPROVED",
                       publisher_url_confirmed=False)
            if not allowed(row,blocked):
                continue
            claims=index[1].get(row["url"],set())
            same_feed={url for url, other in index[1].items() if other==claims and len(claims)==1}
            with owner_iptv_scope(row["url"],blocked,same_feed):
                phase="initial_manifest"
                clear_hls_tree(row["url"])
                phase="av_decode"
                result=review(row,decoder,set())
                for rnd in result["rounds"]:
                    for e in rnd["evidence"]:
                        status=str(e.get("status","UNKNOWN"))
                        if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,63}",status):
                            status="UNKNOWN"
                        counts["av_status_"+status]+=1
                phase="final_manifest"
                clear_hls_tree(row["url"])
                if any("ENCRYPT" in str(e.get("status","")) or "DRM" in str(e.get("status","")) for rnd in result["rounds"] for e in rnd["evidence"]):
                    counts["not_clear_or_unknown"]+=1
                    continue
                result.update(row,encryption_status="CLEAR",encryption_evidence_verified=True,encryption_url_sha256=row["url_sha256"])
                if verified(result,blocked):
                    observations.append(result)
                else:
                    counts["av_unverified"]+=1
        except (SafeFetchError,PackageSafeFetchError,ValueError,OSError,TimeoutError,http.client.HTTPException,subprocess.TimeoutExpired) as exc:
            counts[phase+"_"+error_code(exc)]+=1
    return observations,dict(counts)

def proposal(raw, observations, blocked):
    # This command does not replay the separate 384-row historical queue.
    return prepare(raw,raw,[],observations,blocked,checksum(raw),expected_pending=0)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--locked",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    old=json.loads(MANIFEST.read_text())
    payloads=[(PARTS/e["file"]).read_bytes() for e in old["entries"]]
    if any(checksum(b)!=e["sha256"] for b,e in zip(payloads,old["entries"])) or bytes.fromhex(old["header_hex"])+b"".join(payloads)!=raw:
        raise ValueError("Current physical parts mismatch")
    blocked=mandatory_category_blocks(a.locked.read_bytes())
    index=directory_index(*(json.loads(fetch("https://iptv-org.github.io/api/"+n+".json",25_000_000)) for n in ("channels","streams")),[])
    decoder=get_quality_decoder()
    if not decoder:
        raise ValueError("Local decoder unavailable")
    observations,counts=collect(raw,index,blocked,decoder)
    result,auth,parts,manifest,receipt=proposal(raw,observations,blocked)
    materialize(a.output,(result,auth,parts,manifest))
    files={str(f.relative_to(a.output)):f.read_bytes() for f in a.output.rglob("*") if f.is_file()}
    verify_payloads(files,checksum(raw))
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical source changed")
    receipt.update(counts=counts,verified=len(observations),base_sha256=checksum(raw),result_sha256=checksum(result),physical_verified=True,published=False,scope="exact official target-country catalogue matches only")
    (a.output/"owner-prefix-receipt.json").write_text(json.dumps(receipt,sort_keys=True))
    print(json.dumps({k:v for k,v in receipt.items() if k!="queue"},sort_keys=True))

if __name__=="__main__":
    main()
