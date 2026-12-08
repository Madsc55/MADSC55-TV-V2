"""Owner-triggered, bounded official catalogue discovery using existing admission.
Owner-authorized legacy archive independence; preserve mandatory 685/48 exclusions.
"""
import argparse,json,hashlib
from pathlib import Path
from urllib.parse import urlsplit
from v2.stage1_metadata_refresh import fetch,directory_index
from v2.stage2_unified_runner import publisher_identity
from v2.owner_metadata_filter import TARGET, eligible_catalogue_channel, target_channel
from v2.shared_url_identity import normalized_url, url_hashes
from v2.clear_stream_policy import manifest_status,reject_encrypted_candidates
from v2.shared_url_safe_probe import bounded_get, SafeFetchError
from collections import Counter
from v2.turkish_hls_safe_segments import parse_hls_media_playlist
from v2.block3_turkic_admission import allowed,verified
from v2.block3_turkic_admission import admit
from foreign_archive_apply import materialize
from v2.clear_stream_policy import encrypted
from channel_command_engine import record_url
from playlist_parts_manager import PLAYLIST,split_records,checksum
from nonforeign_fresh_full import review
from yedekler_quality_review import get_quality_decoder

def run(raw,locked,output,limit=1, *, six_sources=False):
    if locked is None:
        raise ValueError('Mandatory exclusions missing')
    blocked=set(locked)
    known={record_url(r) for r in split_records(raw)[1]}
    known_identities = {normalized_url(url) for url in known}
    channels=json.loads(fetch("https://iptv-org.github.io/api/channels.json",25000000))
    streams=json.loads(fetch("https://iptv-org.github.io/api/streams.json",25000000))
    index=directory_index(channels,streams,[])
    decoder=get_quality_decoder()
    if not decoder:
        raise ValueError("System decoder missing")
    rows=[]
    tried=0
    publisher_checks=0
    failures=Counter()
    if six_sources:
        from v2.paket4_sources import collect
        candidates,provider_status=collect(index, blocked=blocked, excluded_urls=known)
    else:
        candidates=[(u,["official_tv"]) for u in index[1]]
        provider_status={"official_tv":{"status":"OBSERVED"}}
    for url,providers in candidates:
        if tried>=limit or publisher_checks>=min(40,limit*12):
            break
        channel = eligible_catalogue_channel(index, url)
        if channel is None or not target_channel(channel):
            continue
        if (normalized_url(url) in known_identities or url_hashes(url) & blocked
                or not urlsplit(url).path.lower().endswith(".m3u8")):
            continue
        origin = channel.get("country")
        # This live path remains restricted to target-country publishers.
        if origin not in TARGET:
            continue
        row=dict(url=url,url_sha256=checksum(url.encode()),name=channel["name"],provider=next((p for p in providers if p!="official_tv"),"official_tv"),origin=origin,source_providers=providers)
        try:
            publisher_checks+=1
            if not publisher_identity(row,index).get("publisher_url_confirmed"):
                failures["PUBLISHER_UNCONFIRMED"]+=1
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
        except SafeFetchError as exc:
            failures[str(exc)]+=1
            continue
        except (ValueError,OSError,TimeoutError) as exc:
            failures[type(exc).__name__]+=1
            continue
    # Owner explicitly retired legacy archive dependency. Never admit encrypted rows.
    rejected={r["url_sha256"] for r in rows if encrypted(r)}
    proposed,parts,manifest,stats=admit(raw,rows,blocked|rejected,checksum(raw))
    receipt=dict(operation="admit",request="Owner clear Turkish/Turkic discovery to existing YEDEKLER",base_sha256=checksum(raw),result_sha256=checksum(proposed),channels=[])
    materialize(output,(proposed,receipt,parts,manifest))
    receipt.update(attempted=tried,added=stats["added"],legacy_archive_required=True,mandatory_exclusions=len(blocked),encrypted_rejected=len(rejected),published=False)
    receipt["main_unchanged"]=True
    receipt["publisher_checks"]=publisher_checks
    receipt["candidate_failures"]=dict(failures)
    receipt["providers"]=provider_status
    receipt["six_sources_observed"]=six_sources and all(x["status"]=="OBSERVED" for x in provider_status.values())
    receipt["status"]="PROPOSAL_READY" if stats["added"] else "NO_VERIFIED_ADDITIONS"
    (output/"receipt.json").write_text(json.dumps(receipt,sort_keys=True))
    return receipt

def main():
    from v2.package7_manual_discovery import require_owner_context
    import os
    from pathlib import Path
    require_owner_context(os.environ, json.loads((Path(__file__).resolve().parent / "tasks/state.json").read_text(encoding="utf-8")))
    import os
    p=argparse.ArgumentParser()
    p.add_argument("--locked",type=Path,required=True)
    p.add_argument("--deleted-broken-archive", type=Path, required=True)
    p.add_argument("--dedup-archive", type=Path, required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--limit",type=int,default=1)
    a=p.parse_args()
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
    from v2.package_a_transaction import authenticated_blocks
    blocked.update(authenticated_blocks(a.deleted_broken_archive.read_bytes(),
                                        a.dedup_archive.read_bytes(),
                                        os.environ.get("V2_ARCHIVE_PASSPHRASE")))
    receipt=run(raw,blocked,a.output,min(3,max(1,a.limit)),six_sources=True)
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed")
    print(json.dumps(receipt,sort_keys=True))

if __name__=="__main__":
    main()
