"""Owner-triggered, bounded official catalogue discovery using existing admission.
Only authenticated archive inputs; never test known/locked URLs; never publish main.
"""
import argparse,json,hashlib
from pathlib import Path
from urllib.parse import urlsplit
from v2.stage1_metadata_refresh import fetch,directory_index,target_directory_channel,directory_match
from v2.stage2_unified_runner import publisher_identity
from v2.clear_stream_policy import manifest_status,reject_encrypted_candidates
from v2.shared_url_safe_probe import bounded_get
from v2.turkish_hls_safe_segments import parse_hls_media_playlist
from v2.block3_turkic_admission import allowed,verified
from package_a_transaction import authenticated_blocks,materialize_transaction
from channel_command_engine import record_url
from playlist_parts_manager import PLAYLIST,split_records,checksum
from nonforeign_fresh_full import review
from yedekler_quality_review import get_quality_decoder

def run(raw,archives,secret,locked,output,limit=1):
    blocked=authenticated_blocks(archives["deleted"],archives["dedup"],secret)|set(locked)
    known={record_url(r) for r in split_records(raw)[1]}
    channels=json.loads(fetch("https://iptv-org.github.io/api/channels.json",25000000))
    streams=json.loads(fetch("https://iptv-org.github.io/api/streams.json",25000000))
    index=directory_index(channels,streams,[])
    decoder=get_quality_decoder()
    if not decoder:
        raise ValueError("System decoder missing")
    rows=[]
    tried=0
    for url,claims in index[1].items():
        if tried>=limit:
            break
        if url in known or checksum(url.encode()) in blocked or not urlsplit(url).path.lower().endswith(".m3u8"):
            continue
        if len(claims)!=1:
            continue
        cid,_=next(iter(claims))
        entries=index[0].get(cid,[])
        if len(entries)!=1 or not target_directory_channel(entries[0]):
            continue
        channel=entries[0]
        origin=str(channel.get("country","")).upper()
        # First live step deliberately restricted to corroborated target-country publishers.
        if origin not in {"TR","AZ","TM","KZ","UZ","KG"}:
            continue
        row=dict(url=url,url_sha256=checksum(url.encode()),name=channel["name"],provider="official_tv",origin=origin)
        try:
            if not publisher_identity(row,index).get("publisher_url_confirmed"):
                continue
            row.update(origin_review_verified=True,identity_evidence_verified=True)
            if not allowed(row,blocked):
                continue
            tried+=1
            manifest=bounded_get(url,65536,6)
            state=manifest_status(manifest)
            if state=="ENCRYPTED":
                rows.append(dict(row,encryption_status="ENCRYPTED"))
                continue
            if state!="CLEAR":
                continue
            parse_hls_media_playlist(manifest,url)
            result=review(row,decoder,set())
            # Recheck the clear media playlist after the three independent AV rounds.
            end=bounded_get(url,65536,6)
            if manifest_status(end)=="ENCRYPTED" or any("ENCRYPT" in str(e.get("status","")) or "DRM" in str(e.get("status","")) for rnd in result["rounds"] for e in rnd["evidence"]):
                rows.append(dict(row,encryption_status="ENCRYPTED"))
                continue
            parse_hls_media_playlist(end,url)
            result.update(row,encryption_status="CLEAR",encryption_evidence_verified=True,encryption_url_sha256=row["url_sha256"])
            if verified(result,blocked):
                rows.append(result)
        except (ValueError,OSError,TimeoutError):
            continue
    spec=dict(authority="OWNER_DIRECT_COMMAND",request="Owner clear Turkish/Turkic discovery to existing YEDEKLER",action="admit",expected_sha256=checksum(raw))
    receipt=materialize_transaction(raw,spec,secret,archives,output,rows)
    receipt["attempted"]=tried
    receipt["added"]=receipt["records_after"]-receipt["records_before"]
    receipt["main_unchanged"]=True
    (output/"receipt.json").write_text(json.dumps(receipt,sort_keys=True))
    return receipt

def main():
    import os
    p=argparse.ArgumentParser()
    p.add_argument("--archives",type=Path,required=True)
    p.add_argument("--locked",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--limit",type=int,default=1)
    a=p.parse_args()
    secret=os.environ.pop("V2_ARCHIVE_PASSPHRASE","")
    raw=PLAYLIST.read_bytes()
    from v2.full_autonomous_pipeline import HISTORICAL_MANIFEST_SHA256
    locked_bytes=a.locked.read_bytes()
    if checksum(locked_bytes)!=HISTORICAL_MANIFEST_SHA256:
        raise ValueError("Locked inventory mismatch")
    queue=json.loads(locked_bytes)["retry_queue"]
    if len(queue)!=685:
        raise ValueError("Incomplete locked inventory")
    blocked={row["url_sha256"] for row in queue}
    quarantine=json.loads(Path("v2/archives/test001_quarantined_48.json").read_text())["entries"]
    if len(quarantine)!=48:
        raise ValueError("Incomplete quarantine")
    blocked.update(checksum(row["url"].encode()) for row in quarantine)
    archives={n:(a.archives/(n+".enc")).read_bytes() for n in ("deleted","dedup")}
    receipt=run(raw,archives,secret,blocked,a.output,min(3,max(1,a.limit)))
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed")
    print(json.dumps(receipt,sort_keys=True))

if __name__=="__main__":
    main()
