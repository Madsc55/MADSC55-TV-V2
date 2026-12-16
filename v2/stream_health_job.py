"""GitHub MAIN-only read-only health job entrypoint.

Probe and archive are separate jobs. The probe never receives S3 credentials;
the archive never fetches a stream URL. A missing durable configuration never
authorizes candidates, or counts as a completed durable dry-run day.
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from v2 import stream_health_monitor as policy
from v2.stream_health_runner import run_day, encode_report
from v2.stream_health_history_store import (DailyStore, REPO, validate_report,
                                                  validate_source, weekly_review, durable_progress, strict_json)

def source_from_env(env,root,*,command=subprocess.check_output):
    if (env.get("GITHUB_REPOSITORY")!=REPO or env.get("GITHUB_REF")!="refs/heads/main"
            or env.get("GITHUB_EVENT_NAME")!="schedule" or env.get("GITHUB_RUN_ATTEMPT")!="1"
            or env.get("STREAM_HEALTH_DRY_RUN_ENABLED")!="true"):
        raise ValueError("Scheduled MAIN dry-run authorization required")
    source=dict(repository=REPO,ref="refs/heads/main",event="schedule",
                head_sha=env.get("GITHUB_SHA"),run_id=int(env.get("GITHUB_RUN_ID","0")),run_attempt=1)
    validate_source(source)
    if command(["git","rev-parse","HEAD"],cwd=root,text=True).strip()!=source["head_sha"]:
        raise ValueError("Checkout revision mismatch")
    if command(["git","status","--porcelain","--untracked-files=no"],cwd=root,text=True).strip():
        raise ValueError("Tracked repository files changed")
    return source

def write_output(path,obj,root,temp):
    path=Path(path).absolute()
    base=Path(temp).resolve()
    root=Path(root).resolve()
    if (base==root or root in base.parents or base not in path.resolve().parents
            or any(p.is_symlink() for p in (path,*path.parents))):
        raise ValueError("Output must be outside repository in runner temp")
    path.parent.mkdir(parents=True,exist_ok=True)
    data=encode_report(obj)
    with path.open("xb") as handle:
        handle.write(data)

def probe_job(root,temp,env):
    from v2.package6_setup_security import playlist_integrity
    from v2.active_target_tv_audit import current_audit_exclusions
    from v2.full_playlist_av_decode import get_local_ffmpeg
    from v2.playlist_parts_manager import PLAYLIST
    source=source_from_env(env,root)
    state=json.loads((root/"v2/tasks/state.json").read_bytes())["owner_system_first_plan_20261208"]
    if any(state.get(k) is not False for k in ("channel_search_enabled","channel_transfer_enabled",
                                            "section2_enabled","scheduler_enabled")):
        raise ValueError("Existing discovery and publishing holds must remain closed")
    integrity=playlist_integrity(root)
    blocked,complete=current_audit_exclusions(root,env,temp,allow_empty_archive=True)
    if complete and not get_local_ffmpeg():
        raise ValueError("Local decoder unavailable")
    today=dt.datetime.now(dt.timezone.utc).date().isoformat()
    raw_path=root/PLAYLIST.name
    report=run_day(raw_path.read_bytes,expected_sha256=integrity["playlist_sha256"],
                     today=today,blocked=blocked,archive_complete=complete)
    if playlist_integrity(root)!=integrity or source_from_env(env,root)!=source:
        raise ValueError("Canonical inputs changed")
    write_output(temp/"stream-health-daily"/"daily.json",{"source":source,"report":report},root,temp)
    print("Read-only observations:",report["scope_records"],"unique URLs:",report["unique_urls"])

def configured_store(env):
    names=("STREAM_HEALTH_S3_BUCKET","STREAM_HEALTH_S3_REGION","STREAM_HEALTH_S3_ACCESS_KEY",
           "STREAM_HEALTH_S3_SECRET_KEY","STREAM_HEALTH_HISTORY_KEY")
    if not all(env.get(key) for key in names):
        return None
    region=env[names[1]]
    if not re.fullmatch(r"[a-z]{2}(?:-gov)?-[a-z]+-\d",region):
        raise ValueError("Invalid history storage region")
    import boto3
    from botocore.config import Config
    # A dedicated client must never fall back to another AWS credential source.
    client=boto3.client("s3",region_name=region,
        aws_access_key_id=env[names[2]],aws_secret_access_key=env[names[3]],
        config=Config(connect_timeout=8,read_timeout=20,retries={"total_max_attempts":2},
                      s3={"addressing_style":"virtual"},proxies={}))
    return DailyStore(client,env[names[0]],env[names[4]].encode())

def archive_job(root,temp,env):
    source=source_from_env(env,root)
    path=temp/"stream-health-daily"/"daily.json"
    if any(p.is_symlink() for p in (path,*path.parents)):
        raise ValueError("Symlinked daily input")
    with path.open("rb") as handle:
        wrapper=strict_json(handle.read(8*1024*1024+1))
    if not isinstance(wrapper,dict) or set(wrapper)!={"source","report"} or wrapper["source"]!=source:
        raise ValueError("Daily artifact is not from this MAIN run")
    report=validate_report(wrapper["report"])
    from v2.package6_setup_security import playlist_integrity
    if report["playlist_sha256"]!=playlist_integrity(root)["playlist_sha256"]:
        raise ValueError("Daily artifact playlist mismatch")
    today=dt.datetime.now(dt.timezone.utc).date()
    if policy.day(report["date"]) not in {today,today-dt.timedelta(days=1)}:
        raise ValueError("Daily artifact calendar mismatch")
    store=configured_store(env)
    if store is None:
        result={"durable_readback_verified":False,"candidate_count":0,"automatic_move_allowed":False,
                "completed_durable_dry_run_day":False,"dry_run_progress":{"consecutive_complete_durable_days":0,"fourteen_days_verified":False},"reason":"DEDICATED_HISTORY_STORAGE_NOT_CONFIGURED"}
    else:
        receipt=store.append(report,source)
        weekly=weekly_review(store,report["date"])
        progress=durable_progress(store,report["date"])
        result=dict(receipt,completed_durable_dry_run_day=report["archive_complete"] is True,
                    dry_run_progress=progress,evaluation=weekly,automatic_move_allowed=False)
    if source_from_env(env,root)!=source:
        raise ValueError("Tracked repository files changed")
    write_output(temp/"stream-health-result"/"storage-and-review.json",result,root,temp)
    print("Durable history readback verified:",result["durable_readback_verified"])

def storage_preflight(env):
    """Owner-local read-only check, while the scheduled dry-run remains held.

    It verifies bucket configuration and date-key read/absence only. It never
    writes objects, scans streams, generates a receipt or counts a dry-run day.
    """
    if env.get("GITHUB_ACTIONS","").lower()=="true" or env.get("STREAM_HEALTH_DRY_RUN_ENABLED")=="true":
        raise ValueError("Local storage preflight requires the dry-run held")
    store=configured_store(env)
    if store is None:
        raise ValueError("Dedicated history storage not configured")
    store.read(dt.datetime.now(dt.timezone.utc).date().isoformat())
    print("Storage configuration and current date read verified; write/readback and archive acceptance pending")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("probe","archive","storage-preflight"))
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    try:
        if args.mode=="storage-preflight":
            storage_preflight(os.environ)
            return 0
        temp=Path(os.environ["RUNNER_TEMP"]).resolve()
        (probe_job if args.mode=="probe" else archive_job)(root,temp,os.environ)
        return 0
    except Exception:
        # Never print a raw transport/cloud/credential exception.
        print("Stream health dry-run blocked by an input or safety check",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
