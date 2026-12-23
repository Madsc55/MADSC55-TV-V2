"""GitHub MAIN-only read-only health job entrypoint.

Probe and archive are separate jobs. The probe never receives the history key;
the archive never fetches a stream URL. A missing durable configuration never
authorizes candidates, or counts as a completed durable dry-run day.
"""
import argparse
import base64
import datetime as dt
import json
import io
import zipfile
from collections import Counter
import os
from pathlib import Path
import re
import subprocess
import sys

from v2 import stream_health_monitor as policy
from v2.stream_health_runner import run_day, encode_report
from v2.stream_health_history_store import (DailyStore, REPO, validate_report,
                                                  validate_source, weekly_review, durable_progress, strict_json,
                                                  ArtifactHistory, ARTIFACT_NAME, MAX_HISTORY,
                                                  history_key, next_chain, private_report)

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

def write_bytes(path,data,root,temp):
    path=Path(path).absolute()
    base=Path(temp).resolve()
    root=Path(root).resolve()
    if (base==root or root in base.parents or base not in path.resolve().parents
            or any(p.is_symlink() for p in (path,*path.parents))):
        raise ValueError("Output must be outside repository in runner temp")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as handle:
        handle.write(data)

def write_output(path,obj,root,temp):
    write_bytes(path,encode_report(obj),root,temp)


# This input artifact covers only the two revision-pinned reproduction
# snapshots defined by the existing Package 8 builder. It is not a claim
# about the independent legacy archive or historical decision-memory restore.
INPUT_ARTIFACT_DIR = "stream-health-exclusion-inputs"
INPUT_READBACK_DIR = "stream-health-exclusion-readback"

def snapshot_documents(root):
    from v2.package8_repository_inputs import NAMES, SNAPSHOTS
    from v2.playlist_parts_manager import split_records
    from v2.channel_command_engine import record_url
    from v2.secure_archive import _read_regular_bounded
    from v2.discovery_archive_readiness import MAX_ARCHIVE_BYTES
    results = {}
    for name, (relative, count, pin, schema) in zip(NAMES[:2], SNAPSHOTS):
        file = root / relative
        if any(p.is_symlink() for p in (file, *file.parents)):
            raise ValueError("Symlinked exclusion snapshot")
        raw = _read_regular_bounded(file, MAX_ARCHIVE_BYTES)
        records = split_records(raw)[1]
        if policy.digest(raw) != pin or len(records) != count:
            raise ValueError("Pinned exclusion snapshot mismatch")
        entries = {str(i): dict(record_b64=base64.b64encode(record).decode("ascii"),
                              record_sha256=policy.digest(record),
                              url_sha256=policy.digest(record_url(record).encode()),
                              reason="HISTORICAL_SNAPSHOT", source_sha256=pin)
                   for i, record in enumerate(records, 1)}
        results[name] = (dict(schema=schema, entries=entries), count, pin)
    if len(results) != 2:
        raise ValueError("Two pinned exclusions required")
    return results

def exclusion_secret(env):
    secret = env.get("V2_ARCHIVE_PASSPHRASE")
    if not isinstance(secret, str) or len(secret) < 16 or not secret.strip():
        raise ValueError("Archive authentication key required")
    return secret

def prepare_exclusion_artifact(root, temp, env):
    from v2.secure_archive import encrypt
    from v2.package_b_readonly_acceptance import archive_coverage
    from v2.discovery_archive_readiness import MAX_ARCHIVE_BYTES
    source = source_from_env(env, root)
    secret = exclusion_secret(env)
    docs = snapshot_documents(root)
    blobs = {name: encrypt(encode_report(doc), secret)
             for name, (doc, _, _) in docs.items()}
    if any(not 0 < len(blob) <= MAX_ARCHIVE_BYTES for blob in blobs.values()):
        raise ValueError("Archive ciphertext bounds")
    metadata = {name: {"sha256": policy.digest(blobs[name]), "records": count,
                       "snapshot_sha256": pin} for name, (_, count, pin) in docs.items()}
    auth = {name + "_SHA256": entry["sha256"] for name, entry in metadata.items()}
    coverage = archive_coverage(*blobs.values(), dict(auth, V2_ARCHIVE_PASSPHRASE=secret))
    if (coverage.get("all_record_hashes_covered") is not True
            or coverage.get("archived_record_counts") != [count for _, count, _ in docs.values()]):
        raise ValueError("Pinned archive coverage mismatch")
    if source_from_env(env, root) != source:
        raise ValueError("Tracked repository files changed")
    folder = temp / INPUT_ARTIFACT_DIR
    for name, blob in blobs.items():
        write_bytes(folder / (name + ".enc"), blob, root, temp)
    write_output(folder / "manifest.json", {"version": 1, "source": source, "archives": metadata}, root, temp)
    print("Pinned exclusion ciphertexts prepared:", len(blobs), "records:", sum(x[1] for x in docs.values()))

def verified_exclusion_inputs(root, temp, env, source):
    from v2.secure_archive import decrypt, _read_regular_bounded
    from v2.discovery_archive_readiness import MAX_ARCHIVE_BYTES
    from v2.package3_common_engine import unique_checkpoint_keys
    from v2.package_b_readonly_acceptance import archive_coverage
    secret = exclusion_secret(env)
    docs = snapshot_documents(root)
    names = set(docs)
    originals = temp / INPUT_ARTIFACT_DIR
    readback = temp / INPUT_READBACK_DIR
    expected_files = {name + ".enc" for name in names} | {"manifest.json"}
    def read_pair(filename, limit):
        paths = (originals / filename, readback / filename)
        if any(parent.is_symlink() for path in paths for parent in (path, *path.parents)):
            raise ValueError("Symlinked exclusion artifact")
        raw, returned = [_read_regular_bounded(path, limit) for path in paths]
        if not raw or raw != returned:
            raise ValueError("Exclusion artifact readback mismatch")
        return returned
    if any(not folder.is_dir() or {p.name for p in folder.iterdir()} != expected_files
           for folder in (originals, readback)):
        raise ValueError("Incomplete exclusion artifact")
    manifest = strict_json(read_pair("manifest.json", 8192))
    if (not isinstance(manifest, dict) or set(manifest) != {"version", "source", "archives"}
            or type(manifest["version"]) is not int or manifest["version"] != 1
            or manifest["source"] != source or not isinstance(manifest["archives"], dict)
            or set(manifest["archives"]) != names):
        raise ValueError("Untrusted exclusion artifact manifest")
    blobs = {}
    auth = {"V2_ARCHIVE_PASSPHRASE": secret}
    for name, (doc, count, pin) in docs.items():
        blob = read_pair(name + ".enc", MAX_ARCHIVE_BYTES)
        digest = policy.digest(blob)
        if manifest["archives"][name] != {"sha256": digest, "records": count, "snapshot_sha256": pin}:
            raise ValueError("Exclusion artifact digest or coverage mismatch")
        try:
            actual = json.loads(decrypt(blob, secret), object_pairs_hook=unique_checkpoint_keys)
        except Exception:
            raise ValueError("Exclusion artifact authentication failed") from None
        if actual != doc:
            raise ValueError("Exclusion artifact snapshot mismatch")
        blobs[name] = blob
        auth[name + "_SHA256"] = digest
    coverage = archive_coverage(*blobs.values(), auth)
    if (coverage.get("all_record_hashes_covered") is not True
            or coverage.get("archived_record_counts") != [count for _, count, _ in docs.values()]):
        raise ValueError("Pinned archive readback coverage mismatch")
    # In-memory adapter only: no Base64 archive is written into GitHub secrets,
    # process environment, logs, reports or artifacts. Reuse the existing
    # authenticated archive reader rather than treating a missing archive as
    # an empty one. The separate pinned historical exclusions remain required.
    resolved = dict(env, **auth)
    for name, blob in blobs.items():
        resolved[name + "_B64"] = base64.b64encode(blob).decode("ascii")
    return resolved

def probe_job(root,temp,env):
    from v2.package6_setup_security import playlist_integrity
    from v2.active_target_tv_audit import current_audit_exclusions
    from v2.full_playlist_av_decode import get_local_ffmpeg
    from v2.playlist_parts_manager import PLAYLIST
    source=source_from_env(env,root)
    ledger=json.loads((root/"v2/tasks/state.json").read_bytes())
    if ledger.get("owner_scope_20261222",{}).get("channel_testing_on_hold") is True:
        raise ValueError("OWNER setup-first hold: no live channel tests")
    state=ledger["owner_system_first_plan_20261208"]
    if any(state.get(k) is not False for k in ("channel_search_enabled","channel_transfer_enabled",
                                            "section2_enabled","scheduler_enabled")):
        raise ValueError("Existing discovery and publishing holds must remain closed")
    integrity=playlist_integrity(root)
    resolved=verified_exclusion_inputs(root,temp,env,source)
    blocked,complete=current_audit_exclusions(root,resolved,temp,allow_empty_archive=False)
    if complete is not True:
        raise ValueError("Authenticated exclusion inputs required")
    del resolved
    if complete and not get_local_ffmpeg():
        raise ValueError("Local decoder unavailable")
    today=dt.datetime.now(dt.timezone.utc).date().isoformat()
    raw_path=root/PLAYLIST.name
    report=run_day(raw_path.read_bytes,expected_sha256=integrity["playlist_sha256"],
                     today=today,blocked=blocked,archive_complete=complete)
    if playlist_integrity(root)!=integrity or source_from_env(env,root)!=source:
        raise ValueError("Canonical inputs changed")
    write_output(temp/"stream-health-daily"/"daily.json",{"source":source,"report":private_report(report)},root,temp)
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

def github_read(env, endpoint, *, limit):
    # gh receives only the read-only GitHub token, never the history key or
    # archive secrets. No command output or raw exception reaches logs.
    token = env.get("GH_TOKEN")
    if not token:
        raise ValueError("GitHub read token required")
    child = {k: env[k] for k in ("PATH", "HOME") if k in env}
    child.update(GH_TOKEN=token, GH_PROMPT_DISABLED="1")
    try:
        result = subprocess.run(["gh", "api", "--hostname", "github.com",
                                 "--method", "GET", endpoint],
                                env=child, capture_output=True, timeout=120, check=True)
        if not 0 < len(result.stdout) <= limit:
            raise ValueError("GitHub response bound")
        return result.stdout
    except Exception:
        raise ValueError("GitHub history read failed") from None

def _listed(raw, name):
    doc = strict_json(raw)
    if (not isinstance(doc, dict) or type(doc.get("total_count")) is not int
            or not isinstance(doc.get(name), list)
            or doc["total_count"] != len(doc[name]) or len(doc[name]) > 100):
        raise ValueError("Incomplete GitHub inventory")
    return doc[name]

def scheduled_source(run, date):
    if (run.get("event") != "schedule" or run.get("head_branch") != "main"
            or run.get("repository", {}).get("full_name") != REPO
            or run.get("head_repository", {}).get("full_name") != REPO
            or not isinstance(run.get("created_at"), str)
            or dt.datetime.fromisoformat(run["created_at"].replace("Z", "+00:00")).astimezone(
                dt.timezone.utc).date().isoformat() != date):
        raise ValueError("Untrusted scheduled workflow run")
    source = dict(repository=REPO, ref="refs/heads/main", event="schedule",
                  head_sha=run.get("head_sha"), run_id=run.get("id"),
                  run_attempt=run.get("run_attempt"))
    validate_source(source)
    return source

def dated_runs(read, date):
    policy.day(date)
    endpoint = (f"repos/{REPO}/actions/workflows/stream-health-monitor.yml/runs"
                f"?branch=main&event=schedule&created={date}&per_page=100")
    return _listed(read(endpoint, limit=8*1024*1024), "workflow_runs")

def assert_unique_run(read, date, source):
    runs = dated_runs(read, date)
    if len(runs) != 1 or scheduled_source(runs[0], date) != source:
        raise ValueError("Same-day or unverified scheduled run")

def previous_history(read, date, *, now):
    yesterday = (policy.day(date) - dt.timedelta(days=1)).isoformat()
    runs = dated_runs(read, yesterday)
    if len(runs) != 1:
        raise ValueError("Previous run absent or ambiguous")
    run = runs[0]
    source = scheduled_source(run, yesterday)
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        raise ValueError("Previous run incomplete")
    artifacts = _listed(read(f"repos/{REPO}/actions/runs/{source['run_id']}/artifacts?per_page=100",
                             limit=8*1024*1024), "artifacts")
    artifacts = [a for a in artifacts if a.get("name") == ARTIFACT_NAME]
    if len(artifacts) != 1:
        raise ValueError("Previous history artifact absent or ambiguous")
    artifact = artifacts[0]
    size, artifact_id = artifact.get("size_in_bytes"), artifact.get("id")
    expiry = dt.datetime.fromisoformat(artifact["expires_at"].replace("Z", "+00:00"))
    if (artifact.get("expired") is not False or expiry.tzinfo is None or expiry <= now
            or type(size) is not int or not 0 < size <= MAX_HISTORY + 1024*1024
            or type(artifact_id) is not int or artifact_id <= 0
            or artifact.get("workflow_run", {}).get("id") != source["run_id"]
            or artifact.get("workflow_run", {}).get("head_sha") != source["head_sha"]):
        raise ValueError("History artifact expired or untrusted")
    raw = read(f"repos/{REPO}/actions/artifacts/{artifact_id}/zip", limit=MAX_HISTORY + 1024*1024)
    if len(raw) != size:
        raise ValueError("Incomplete artifact download")
    # Read in memory; never extract paths, symlinks or arbitrary ZIP members.
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if (len(entries) != 1 or entries[0].filename != "history.json"
                or not 0 < entries[0].file_size <= MAX_HISTORY):
            raise ValueError("Invalid history ZIP")
        blob = archive.read(entries[0])
    return blob, source

def read_daily(root, temp, env):
    source = source_from_env(env, root)
    path = temp/"stream-health-daily"/"daily.json"
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Symlinked daily input")
    with path.open("rb") as handle:
        wrapper = strict_json(handle.read(8*1024*1024+1))
    if not isinstance(wrapper, dict) or set(wrapper) != {"source", "report"} or wrapper["source"] != source:
        raise ValueError("Daily artifact is not from this MAIN run")
    report = validate_report(wrapper["report"])
    if private_report(report) != report:
        raise ValueError("Daily diagnostic is not redacted")
    from v2.package6_setup_security import playlist_integrity
    if report["playlist_sha256"] != playlist_integrity(root)["playlist_sha256"]:
        raise ValueError("Daily artifact playlist mismatch")
    today = dt.datetime.now(dt.timezone.utc).date()
    if policy.day(report["date"]) not in {today, today-dt.timedelta(days=1)}:
        raise ValueError("Daily artifact calendar mismatch")
    return report, source

def archive_job(root, temp, env):
    key = history_key(env.get("STREAM_HEALTH_HISTORY_KEY", "").encode())
    report, source = read_daily(root, temp, env)
    read = lambda endpoint, **kw: github_read(env, endpoint, **kw)
    assert_unique_run(read, report["date"], source)
    try:
        blob, prior_source = previous_history(read, report["date"], now=dt.datetime.now(dt.timezone.utc))
    except Exception:
        # Expired, missing, corrupted or ambiguous predecessor: write only
        # an authenticated reset (zero completed days), never today's receipt.
        blob, prior_source = None, None
    snapshot = next_chain(report, source, key, previous_blob=blob, previous_source=prior_source)
    if source_from_env(env, root) != source:
        raise ValueError("Tracked repository files changed")
    # Exclusive creation, with exact signed bytes for upload and readback.
    write_bytes(temp/"stream-health-history"/"history.json", snapshot, root, temp)
    print("History checkpoint prepared; durable verification pending")

def _read_snapshot(path):
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Symlinked history snapshot")
    with path.open("rb") as handle:
        raw = handle.read(MAX_HISTORY + 1)
    if not 0 < len(raw) <= MAX_HISTORY:
        raise ValueError("History snapshot bounds")
    return raw

def daily_observation_summary(report):
    """Summarize exact observations without exposing URLs, hosts, or record identifiers."""
    validate_report(report)
    observations = report["observations"]
    # Recompute classified reasons from validated samples so older signed
    # receipts also retain their original DNS/connection/TLS/timeout evidence.
    outcomes = {identity: policy.aggregate(item["samples"]) for identity,item in observations.items()}
    by_url = list(outcomes.values())
    by_record = [outcomes[row["url_sha256"]] for row in report["records"]]
    hosts = {}
    for item in observations.values():
        hosts.setdefault(item["host"], set()).add(item["day_result"]["status"])
    return {"scope_records": report["scope_records"], "unique_urls": report["unique_urls"],
            "url_status_counts": dict(Counter(x["status"] for x in by_url)),
            "record_status_counts": dict(Counter(x["status"] for x in by_record)),
            "url_reason_counts": dict(Counter(x["reason"] for x in by_url)),
            "record_reason_counts": dict(Counter(x["reason"] for x in by_record)),
            "host_observation_counts": {"distinct": len(hosts),
                                        "mixed_status": sum(len(values) > 1 for values in hosts.values())},
            "skipped_counts": dict(report["skipped"]),
            "excluded_records": sum(report["skipped"].values())}


def review_summary(store, date):
    progress = durable_progress(store, date)
    weekly = weekly_review(store, date)
    # Never publish channel names, record identifiers, URLs or decision rows.
    # Favorites may remain manual observations in the policy, never candidates.
    evaluation = {"weekly_evaluation": weekly["weekly_evaluation"],
                  "candidate_count": weekly["candidate_count"],
                  "manual_host_counts": dict(Counter(row["host"] for row in weekly.get("manual_decisions", []))),
                  "restore_host_counts": dict(Counter(row["host"] for row in weekly.get("restore_report", []))),
                  "candidate_host_counts": dict(Counter(row["host"] for row in weekly.get("candidates", [])))}
    if "url_comparison" in weekly:
        evaluation["url_comparison"] = weekly["url_comparison"]
    if "evaluation_scope" in weekly:
        evaluation["evaluation_scope"] = weekly["evaluation_scope"]
    return {"durable_readback_verified": True, "chain_reset": store.payload["reset"],
            "completed_durable_dry_run_day": progress["consecutive_complete_durable_days"] > 0,
            "dry_run_progress": progress, "evaluation": evaluation,
            "automatic_move_allowed": False, "automatic_merge_allowed": False}

def verify_archive_job(root, temp, env):
    key = history_key(env.get("STREAM_HEALTH_HISTORY_KEY", "").encode())
    report, source = read_daily(root, temp, env)
    original = _read_snapshot(temp/"stream-health-history"/"history.json")
    returned = _read_snapshot(temp/"stream-health-history-readback"/"history.json")
    if original != returned:
        raise ValueError("History artifact readback mismatch")
    store = ArtifactHistory(returned, key)
    if store.payload["date"] != report["date"] or store.payload["source"] != source:
        raise ValueError("History artifact from another run")
    if not store.payload["reset"] and store.read(report["date"])[0]["report"] != report:
        raise ValueError("History artifact daily mismatch")
    result = review_summary(store, report["date"])
    result["daily_observations"] = daily_observation_summary(report)
    if source_from_env(env, root) != source:
        raise ValueError("Tracked repository files changed")
    write_output(temp/"stream-health-result"/"storage-and-review.json", result, root, temp)
    print("Completed dry-run day:", result["completed_durable_dry_run_day"],
          "consecutive days:", result["dry_run_progress"]["consecutive_complete_durable_days"])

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
    parser.add_argument("mode",choices=("prepare-exclusions","probe","archive","verify-history","storage-preflight"))
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    try:
        if args.mode=="probe":
            from v2.setup_scope_guard import require_setup_release
            require_setup_release("media",root=root)
        if args.mode=="storage-preflight":
            storage_preflight(os.environ)
            return 0
        temp=Path(os.environ["RUNNER_TEMP"]).resolve()
        {"prepare-exclusions": prepare_exclusion_artifact, "probe": probe_job, "archive": archive_job, "verify-history": verify_archive_job}[args.mode](root,temp,os.environ)
        return 0
    except Exception:
        # Never print a raw transport/cloud/credential exception.
        print("Stream health dry-run blocked by an input or safety check",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
