"""Owner-only global read-only discovery. Missing archives permit metadata only."""
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
from v2.discover import candidate_pool, validate_sources, parse_inventory
from v2.package2_connectors import read_catalogue
from v2.package_a_transaction import authenticated_blocks
from v2.shared_url_identity import url_hashes
from v2.official_youtube_links import inspect, PUBLISHERS
from v2.package7_production_proposal import rights_registry, historical_blocks

def sha(data):
    return hashlib.sha256(data).hexdigest()

def require_context(env):
    expected={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REF":"refs/heads/main",
              "GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2","GITHUB_ACTOR":"Madsc55",
              "GITHUB_TRIGGERING_ACTOR":"Madsc55"}
    if any(env.get(k)!=v for k,v in expected.items()):
        raise ValueError("OWNER main manual dispatch required")

def sample_av(url, blocked):
    from v2.shared_url_safe_probe import owner_iptv_scope, sample_transport_stream
    from v2.stage2_unified_runner import local_measurement
    with owner_iptv_scope(url,blocked,{url}):
        data=sample_transport_stream(url)
    # Network fetch is bounded and pinned; the decoder accepts local pipe only.
    if not data or len(data)>72*1024*1024:
        raise ValueError("Invalid sample")
    metrics=local_measurement(data,"mpegts")
    flags={}
    for stream,key in (("v","video_decoded"),("a","audio_decoded")):
        result=subprocess.run(["/usr/bin/ffmpeg","-nostdin","-v","error","-threads","1",
            "-protocol_whitelist","pipe","-f","mpegts","-i","pipe:0","-map","0:"+stream+":0",
            "-t","8","-f","null","-"],input=data,stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,timeout=25,check=False)
        flags[key]=result.returncode==0
    return dict(flags,measurements=metrics,sample_sha256=sha(data),
                language_verified=False,continuous_playback_verified=False)

def run(root,env,report,*,reader=read_catalogue,probe=sample_av,youtube=inspect):
    from v2.setup_scope_guard import require_setup_release
    require_setup_release("discovery",root=root)
    require_context(env)
    skip=env.get("SKIP_ARCHIVE_LOCK","true")
    if skip not in ("true","false"):
        raise ValueError("Invalid archive mode")
    limit=int(env.get("MAX_CANDIDATES","30"))
    if not 1<=limit<=300:
        raise ValueError("Candidate limit must be 1..300")
    raw=(root/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
    backup=(root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes()
    live,_=parse_inventory(raw.decode("utf-8-sig"))
    backups,_=parse_inventory(backup.decode("utf-8-sig"))
    report["playlist_sha256"]=sha(raw)
    blocked=None
    try:
        from v2.package8_repository_inputs import sealed_runtime_inputs
        resolved, a, b, decisions = sealed_runtime_inputs(root, env)
        blocked=(authenticated_blocks(a,b,resolved["V2_ARCHIVE_PASSPHRASE"])|set(decisions)
                 |historical_blocks(root,Path(env["RUNNER_TEMP"])))
    except (ValueError,KeyError,OSError):
        if skip!="true":
            raise
    report["archives_authenticated"]=blocked is not None
    # Metadata-only fallback uses known current inventory but is not an
    # authenticated exclusion decision. Never call media with missing archives.
    try:
        rights=rights_registry(env)
    except (ValueError,KeyError,TypeError):
        rights={}
    sources=validate_sources(json.loads((root/"v2/config/sources.json").read_text())["sources"])
    loaded=[]
    scopes={}
    cooldowns={}
    for source in sources:
        name=source["id"]
        scopes[name]=source.get("scope","world")
        try:
            content,rows=reader(source["connector"],source["url"],cooldowns=cooldowns)
            loaded.append((name,content))
            report["sources"].append(dict(id=name,scope=scopes[name],status="METADATA_OBSERVED",records=len(rows)))
        except Exception:
            report["sources"].append(dict(id=name,scope=scopes[name],status="SOURCE_UNAVAILABLE"))
    pool,_=candidate_pool(loaded,live,scopes,blocked=blocked if blocked is not None else frozenset(),backup_text=backups)
    # All catalogue candidates reported by hash; only independently authorized
    # and archive-checked media gets a bounded sample. No URL or token exported.
    for row in pool:
        url=row["url"]
        h=sha(url.encode())
        entry=dict(url_sha256=h,source_ids=row["source_ids"],name=row["name"][:300],
                   status="ARCHIVE_REVIEW_REQUIRED" if blocked is None else "RIGHTS_REVIEW_REQUIRED")
        grant=rights.get(h)
        if blocked is not None and grant and grant["expires_at"]>time.time() and not url_hashes(url)&blocked:
            if report["media_attempted"]>=limit:
                entry["status"]="MEDIA_LIMIT_PENDING"
            else:
                report["media_attempted"]+=1
                try:
                    entry["sample"]=probe(url,blocked)
                    entry["status"]="SAMPLE_OBSERVED"
                except Exception:
                    entry["status"]="MEDIA_UNVERIFIED"
        report["candidates"].append(entry)
    for publisher in PUBLISHERS:
        try:
            observed=youtube(publisher)
            report["youtube"].append(dict(publisher=publisher[0],status=observed["status"],live_av_verified=False))
        except Exception:
            report["youtube"].append(dict(publisher=publisher[0],status="UNVERIFIED",live_av_verified=False))
    report["complete_global_coverage"]=False
    report["all_media_verified"]=False
    report["status"]="REPORT_COMPLETE_WITH_PENDING_ACCEPTANCE"

def main():
    report=dict(status="PREFLIGHT",sources=[],candidates=[],youtube=[],media_attempted=0,
                playlist_modified=False,publication_authorized=False,scheduler_enabled=False,
                epg_enabled=False,xmltv_enabled=False,production_accepted=False)
    try:
        run(Path(__file__).resolve().parents[1],os.environ,report)
    except Exception:
        report["status"]="PREFLIGHT_OR_REVIEW_BLOCKED"
        raise SystemExit("Global report blocked") from None
    finally:
        target=Path(os.environ["RUNNER_TEMP"])/"paket-c-global-discovery-report.json"
        target.write_text(json.dumps(report,ensure_ascii=False,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    main()
