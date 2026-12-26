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
                                                  history_key, next_chain, private_report, seal, unseal)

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

STEP7_DAILY_RELEASE = "owner_step7_daily_readonly_release_20261225"
STEP7_DAY3_SIGNED_SHA = "9515c19d88d17725026a2bcec1de2697fbc3c265908f7b11bfcadcdeea60ba51"


def require_step7_daily_release(root,today):
    """Only existing-scope signed observations, never a general scheduler release."""
    from v2.step7_existing_health import SHA
    policy.day(today)
    ledger=strict_json((root/"v2/tasks/state.json").read_bytes(),limit=8*1024*1024)
    expected=dict(owner_authorized=True,readonly=True,not_before_utc="2026-12-26",
                  playlist_sha256=SHA,records=1589,unique_urls=1226,
                  foreign_tail_excluded=41,discovery=False,physical_writes=False,
                  automatic_move=False,automatic_merge=False,hourly=False,
                  day3_signed_sha256=STEP7_DAY3_SIGNED_SHA)
    if ledger.get(STEP7_DAILY_RELEASE)!=expected or today<expected["not_before_utc"]:
        raise ValueError("Specific daily read-only OWNER release missing")
    state=ledger["owner_system_first_plan_20261208"]
    plan=ledger["owner_nine_step_plan_20261223"]
    scope=ledger["owner_scope_20261222"]
    day3=ledger["owner_step7_third_day_signed_health_20261225"]
    if (any(state.get(k) is not False for k in ("channel_search_enabled",
              "channel_transfer_enabled","section2_enabled","scheduler_enabled"))
            or state.get("hourly_scan_cancelled") is not True
            or plan.get("technical_setup_complete") is not True
            or any(plan.get(k) is not False for k in ("channel_search_enabled",
                 "automatic_merge_enabled","physical_channel_writes_enabled"))
            or scope.get("channel_discovery_on_hold") is not True
            or scope.get("channel_testing_on_hold") is not True
            or day3.get("run_id")!=51691215616 or day3.get("signed_current_day") is not True
            or day3.get("signed_receipt_sha256")!=STEP7_DAY3_SIGNED_SHA
            or day3.get("physical_changes")!=0):
        raise ValueError("Existing OWNER safety holds or third-day evidence changed")
    from v2.secure_archive import _read_regular_bounded
    signed=_read_regular_bounded(root/"v2/reports/stream-health-history/2026-12-25-step7-day3-signed.json",2*1024*1024)
    if policy.digest(signed)!=STEP7_DAY3_SIGNED_SHA:
        raise ValueError("Signed third-day evidence changed")
    return expected


def daily_music_only_addresses(rows):
    """Never fetch a known music-only category or explicitly music-branded source."""
    # Keep the occurrence in the report as unsupported; do not infer health.
    music=re.compile(r"(?i)(?:\bM[ÜU]Z[İI]K\b|\bMUSIC\b|\bKRAL(?:\s*POP)?\b|\bPOWER\s*(?:T[ÜU]RK|AKUST[İI]K|TV)\b)")
    return {row["url_sha256"] for row in rows
            if policy.category_key(row["category"])=="MUZIK"
            or music.search(row["channel"])}


def current_daily_scope(root,raw):
    """Preserve the approved network scope after the exact authorized two-record move.

    Historical receipts remain byte-bound to their original revision. No
    historical position or health result is carried forward as new evidence.
    """
    from collections import Counter
    from v2.step7_existing_health import SHA,selection,scope_selection,historical_snapshot
    from v2.owner_exact_quarantine_release import KEY, release_for,verify_move,verify_release_files
    from v2.playlist_parts_manager import checksum
    if checksum(raw)==SHA:
        eligible,rows,skips=selection(raw)
        return raw,eligible,rows,skips
    ledger=strict_json((root/"v2/tasks/state.json").read_bytes(),limit=8*1024*1024)
    row=ledger.get(KEY,{})
    command=row.get("command")
    if release_for(ledger,command) is None or checksum(raw)!=row["result_sha256"]:
        from v2.owner_chat_move import SAFE_ACTIVE,QUARANTINE,policy_enabled
        from v2.channel_command_engine import grouped,set_label
        from v2.playlist_parts_manager import verified_parts
        if not policy_enabled(ledger):
            raise ValueError("Daily read-only playlist scope changed")
        # Reject a tampered or unbound current revision before reading historical evidence.
        rebuilt,manifest=verified_parts(root/"v2/playlists/parts")
        receipt=strict_json((root/"v2/ibo_authorized_change.json").read_bytes(),limit=1024*1024)
        if (rebuilt!=raw or len(manifest["entries"])!=22 or
                receipt.get("result_sha256")!=checksum(raw) or
                receipt.get("operation")!="move" or receipt.get("owner_override") is not True):
            raise ValueError("Daily move scope or receipt changed")
        previous=historical_snapshot(root)
        previous_header,old_groups,_=grouped(previous)
        current_header,new_groups,_=grouped(raw)
        moving=SAFE_ACTIVE|{QUARANTINE}
        if previous_header!=current_header or list(old_groups)!=list(new_groups):
            raise ValueError("Daily categories or header changed")
        for group,records in old_groups.items():
            if group not in moving and new_groups[group]!=records:
                raise ValueError("Daily protected records changed")
        def movable_identity(groups):
            return Counter(set_label(r,"") for group,records in groups.items()
                           if group in moving for r in records)
        if movable_identity(old_groups)!=movable_identity(new_groups):
            raise ValueError("Daily movable identity changed")
        from v2.step7_existing_health import policy
        # Derive counts from actual policy keys rather than hard-coded old ranks.
        from v2.playlist_parts_manager import split_records,category
        counts=Counter(policy.category_key(category(r)) for r in split_records(raw)[1])
        active_count=sum(counts[k] for k in policy.ACTIVE|policy.FAVORITES if k!="YEDEKLER")
        quarantine_count=counts[policy.QUARANTINE]
        if active_count+quarantine_count!=515:
            raise ValueError("Daily scope total changed")
        _,old_rows,old_skips=selection(previous)
        eligible,rows,skips=scope_selection(raw,expected_sha=checksum(raw),
                                           active_count=active_count,quarantine_count=quarantine_count)
        def addresses(items):
            return Counter((r["url_sha256"],r["channel"]) for r in items)
        if (addresses(old_rows)!=addresses(rows) or old_skips!=skips or
                daily_music_only_addresses(old_rows)!=daily_music_only_addresses(rows)):
            raise ValueError("Daily network scope changed")
        return previous,eligible,rows,skips
    previous=historical_snapshot(root)
    replayed,_=verify_move(previous,command,row)
    if replayed!=raw or not verify_release_files(root,list(row["changed_file_sha256"]),ledger):
        raise ValueError("Unverified OWNER move for daily scope")
    _,old_rows,old_skips=selection(previous)
    eligible,rows,skips=scope_selection(raw,expected_sha=row["result_sha256"],
                                       active_count=374,quarantine_count=141)
    def addresses(items):
        return Counter((r["url_sha256"],r["channel"]) for r in items)
    if addresses(old_rows)!=addresses(rows) or old_skips!=skips:
        raise ValueError("OWNER move changed approved network scope")
    return previous,eligible,rows,skips


def probe_step7_job(root,temp,env):
    """Resume only the previously approved exact inventory; no production mutation."""
    from v2.step7_existing_health import selection, existing_media_exclusions, retry_targets, DAY2_RECEIPT
    from v2.package6_setup_security import playlist_integrity
    from v2.playlist_parts_manager import PLAYLIST
    from v2.stream_health_runner import production_probe
    source=source_from_env(env,root)
    today=dt.datetime.now(dt.timezone.utc).date().isoformat()
    print("Step 7: checking the scheduled release and signed baseline", flush=True)
    release=require_step7_daily_release(root,today)
    print("Step 7: checking canonical parts and pre-move scope", flush=True)
    integrity=playlist_integrity(root)
    raw_path=root/PLAYLIST.name
    raw=raw_path.read_bytes()
    historical,eligible,rows,skips=current_daily_scope(root,raw)
    # The standing daily release authorizes this identical network scope.
    # Sign the actual current digest, never relabel historical observations.
    release=dict(release,playlist_sha256=policy.digest(raw))
    if (integrity["playlist_sha256"]!=release["playlist_sha256"]
            or len(rows)!=release["records"]
            or len({r["url_sha256"] for r in rows})!=release["unique_urls"]):
        raise ValueError("Daily read-only playlist scope changed")
    print("Step 7: checking encrypted exclusions and historical retry scope", flush=True)
    blocked=existing_media_exclusions(root,temp,env)
    retries=retry_targets(historical,(root/DAY2_RECEIPT).read_bytes())
    if not retries<={r["url_sha256"] for r in rows}:
        raise ValueError("Historical retry address no longer in approved scope")
    music_only=daily_music_only_addresses(rows)
    def probe(address,blocks,*,archive_complete):
        identity=policy.digest(address.encode())
        if identity in music_only:
            return policy.outcome(policy.UNCERTAIN,"unsupported")
        return production_probe(address,blocks,archive_complete=archive_complete,
                                extended=identity in retries)
    print("Step 7: collecting read-only observations", flush=True)
    report=run_day(raw_path.read_bytes,expected_sha256=release["playlist_sha256"],
                   today=today,blocked=blocked,archive_complete=True,eligible=eligible,probe=probe)
    if (playlist_integrity(root)!=integrity or source_from_env(env,root)!=source
            or report["scope_records"]!=release["records"] or report["skipped"]!=skips):
        raise ValueError("Daily read-only scope or integrity changed")
    write_output(temp/"stream-health-daily"/"daily.json",
                 {"source":source,"report":private_report(report)},root,temp)
    print("Read-only observations:",report["scope_records"],"unique URLs:",report["unique_urls"],
          "known music-only URLs left unmeasured:",len(music_only))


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

def verify_daily_inventory(root, report):
    """Bind the redacted upload to every approved occurrence before signing it.

    Internal totals alone cannot detect a missing record if a truncated report
    has internally consistent counters. Derive positions and hashes from MAIN.
    No network access or archive passphrase is needed by the signing job.
    """
    from v2.package6_setup_security import playlist_integrity
    from v2.playlist_parts_manager import PLAYLIST
    expected = require_step7_daily_release(root, report["date"])
    raw = (root / PLAYLIST.name).read_bytes()
    if (report["playlist_sha256"] != policy.digest(raw)
            or report["playlist_sha256"] != playlist_integrity(root)["playlist_sha256"]
            or report["archive_complete"] is not True
            or report["scope_records"] != expected["records"]
            or report["unique_urls"] != expected["unique_urls"]):
        raise ValueError("Daily artifact playlist or scope mismatch")
    _, _, rows, skipped = current_daily_scope(root, raw)
    occurrences = [dict({k: v for k, v in row.items() if k != "_url"},
                        channel="KAYIT", category=policy.category_key(row["category"]))
                   for row in rows]
    if report["records"] != occurrences or report["skipped"] != skipped:
        raise ValueError("Daily artifact occurrence mismatch")
    for identity in daily_music_only_addresses(rows):
        if report["observations"][identity]["samples"] != [policy.outcome(policy.UNCERTAIN, "unsupported")]:
            raise ValueError("Unexpected observation for excluded media")


def read_daily(root, temp, env):
    source = source_from_env(env, root)
    path = temp/"stream-health-daily"/"daily.json"
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Symlinked daily input")
    with path.open("rb") as handle:
        wrapper = strict_json(handle.read(8*1024*1024+1))
    if not isinstance(wrapper, dict) or set(wrapper) != {"source", "report"} or wrapper["source"] != source:
        raise ValueError("Daily artifact is not from this MAIN run")
    validate_source(wrapper["source"])
    report = validate_report(wrapper["report"])
    if private_report(report) != report:
        raise ValueError("Daily diagnostic is not redacted")
    verify_daily_inventory(root, report)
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
    # Independently persist today's actual signed observation even if the
    # separate scheduled chain must reset. Never backdate or sign old days.
    daily_signed=seal(report,source,key)
    if source_from_env(env, root) != source:
        raise ValueError("Tracked repository files changed")
    # Exclusive creation, with exact signed bytes for upload and readback.
    write_bytes(temp/"stream-health-history"/"history.json", snapshot, root, temp)
    write_bytes(temp/"stream-health-signed"/"daily-signed.json",daily_signed,root,temp)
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
    daily_original=_read_snapshot(temp/"stream-health-signed"/"daily-signed.json")
    daily_returned=_read_snapshot(temp/"stream-health-signed-readback"/"daily-signed.json")
    if daily_original!=daily_returned or unseal(daily_returned,key)!=dict(version=1,report=report,source=source):
        raise ValueError("Standalone signed daily readback mismatch")
    store = ArtifactHistory(returned, key)
    if store.payload["date"] != report["date"] or store.payload["source"] != source:
        raise ValueError("History artifact from another run")
    if not store.payload["reset"] and store.read(report["date"])[0]["report"] != report:
        raise ValueError("History artifact daily mismatch")
    result = review_summary(store, report["date"])
    result["daily_observations"] = daily_observation_summary(report)
    result["standalone_signed_day_verified"]=True
    print("STEP7_SCHEDULED_SINGLE_SIGNED_DAY_VERIFIED; previous manual days not authenticated")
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
    parser.add_argument("mode",choices=("prepare-exclusions","probe","probe-step7","archive","verify-history","storage-preflight"))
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
        {"prepare-exclusions": prepare_exclusion_artifact, "probe": probe_job, "probe-step7":probe_step7_job, "archive": archive_job, "verify-history": verify_archive_job}[args.mode](root,temp,os.environ)
        return 0
    except Exception:
        # Never print a raw transport/cloud/credential exception.
        print("Stream health dry-run blocked by an input or safety check",file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
