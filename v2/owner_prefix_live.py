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
from urllib.parse import urlsplit
from collections import Counter
from v2.playlist_parts_manager import PLAYLIST, PARTS, MANIFEST, checksum, split_records, category
from v2.channel_command_engine import key, record_url, record_name
from v2.package_a_transaction import mandatory_category_blocks
from v2.paket3_scoped_checkpoint import prepare, FOREIGN
from v2.stage1_metadata_refresh import fetch, directory_index, directory_match, playlist_rows
from v2.stage2_unified_runner import publisher_identity
from v2.block3_turkic_admission import ORIGINS, allowed, verified
from v2.clear_stream_policy import manifest_status
from shared_url_safe_probe import bounded_get, SafeFetchError, owner_iptv_scope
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
                initial,initial_url=retry_public_read(lambda url,limit,timeout: bounded_get(url,limit,timeout,return_final=True),row["url"],65536,12)
                if manifest_status(initial)!="CLEAR":
                    counts["not_clear_or_unknown"]+=1
                    continue
                phase="initial_hls_policy"
                parse_hls_media_playlist(initial,initial_url)
                phase="av_decode"
                result=review(row,decoder,set())
                for rnd in result["rounds"]:
                    for e in rnd["evidence"]:
                        status=str(e.get("status","UNKNOWN"))
                        if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,63}",status):
                            status="UNKNOWN"
                        counts["av_status_"+status]+=1
                phase="final_manifest"
                final,final_url=retry_public_read(lambda url,limit,timeout: bounded_get(url,limit,timeout,return_final=True),row["url"],65536,12)
                if manifest_status(final)!="CLEAR" or any("ENCRYPT" in str(e.get("status","")) or "DRM" in str(e.get("status","")) for rnd in result["rounds"] for e in rnd["evidence"]):
                    counts["not_clear_or_unknown"]+=1
                    continue
                phase="final_hls_policy"
                parse_hls_media_playlist(final,final_url)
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
