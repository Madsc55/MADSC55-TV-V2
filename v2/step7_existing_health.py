"""One OWNER-authorized, revision-bound existing-channel diagnostic.
No discovery, scheduling, publication, archive writes or permanent DEAD decisions.
"""
import datetime as dt
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

from v2 import stream_health_monitor as policy
from v2.stream_health_runner import inventory, metadata_scope, run_day, encode_report
from v2.stream_health_history_store import private_report, validate_source
from v2.playlist_parts_manager import ROOT, PLAYLIST, checksum, split_records, category
from v2.channel_command_engine import record_url
from v2.shared_url_identity import normalized_url
from v2.setup_scope_guard import _unique

SHA = "016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b"
RELEASE = "owner_step7_existing_review_20261223"
CONFIRM = "READ_ONLY_STEP7_EXISTING"
SCOPES = policy.ACTIVE | policy.FAVORITES | {policy.QUARANTINE}

def selection(raw):
    if checksum(raw) != SHA:
        raise ValueError("Step 7 authorization pinned to exact playlist")
    records = split_records(raw)[1]
    backups = [r for r in records if policy.category_key(category(r)) == "YEDEKLER"]
    counts = Counter(policy.category_key(category(r)) for r in records)
    if (len(backups) != 1224 or counts[policy.QUARANTINE] != 139
            or sum(counts[k] for k in policy.ACTIVE | policy.FAVORITES if k != "YEDEKLER") != 376):
        raise ValueError("Step 7 inventory mismatch")
    # Exact OWNER-confirmed foreign tail from #1484 and same-digest #1524
    # readback. Exclude its addresses from every selected occurrence.
    tail = backups[-41:]
    foreign = {normalized_url(record_url(r)) for r in tail}
    if None in foreign or "" in foreign:
        raise ValueError("Foreign inventory not fully parsed")
    def allowed(record):
        return metadata_scope(record) and normalized_url(record_url(record)) not in foreign
    rows, skips = inventory(raw, eligible=allowed)
    return allowed, rows, skips

def existing_release(state, env, *, confirmation=CONFIRM):
    plan = state["owner_nine_step_plan_20261223"]
    scope = state["owner_scope_20261222"]
    release = state.get(RELEASE, {})
    if (plan.get("technical_setup_complete") is not True
            or release.get("authorization") != CONFIRM
            or release.get("playlist_sha256") != SHA
            or release.get("foreign_tail_excluded") != 41
            or release.get("new_discovery") is not False
            or release.get("physical_write") is not False
            or scope.get("channel_discovery_on_hold") is not True
            or any(plan.get(k) is not False for k in
                   ("channel_search_enabled", "automatic_merge_enabled", "physical_channel_writes_enabled"))
            or env.get("GITHUB_REPOSITORY") != "Madsc55/MADSC55-TV-V2"
            or env.get("GITHUB_ACTOR") != "Madsc55"
            or env.get("GITHUB_TRIGGERING_ACTOR") != "Madsc55"
            or env.get("GITHUB_REF") != "refs/heads/main"
            or env.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
            or env.get("GITHUB_RUN_ATTEMPT") != "1"
            or confirmation not in (CONFIRM, "READ_ONLY_STEP7_QUALITY")
            or (confirmation != CONFIRM and release.get("quality_authorization") != confirmation)
            or env.get("STEP7_CONFIRM") != confirmation
            or env.get("STEP7_PLAYLIST_SHA") != SHA):
        raise ValueError("Exact one-shot OWNER Step 7 authorization required")

def existing_media_exclusions(root, temp, env):
    """Reuse all authenticated rejection inputs on both existing-media routes."""
    from v2.package8_repository_inputs import sealed_runtime_inputs
    from v2.package_a_transaction import authenticated_blocks
    from v2.package7_production_proposal import historical_blocks
    resolved, deleted, dedup, decisions = sealed_runtime_inputs(root, env)
    return (historical_blocks(root, temp)
            | authenticated_blocks(deleted, dedup, resolved["V2_ARCHIVE_PASSPHRASE"])
            | set(decisions))

def main():
    from v2.package6_setup_security import playlist_integrity
    from v2.full_playlist_av_decode import get_local_ffmpeg
    from v2.stream_health_job import write_output
    state = json.loads((ROOT/"v2/tasks/state.json").read_bytes(), object_pairs_hook=_unique)
    existing_release(state, os.environ)
    head = subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, text=True).strip()
    source = dict(repository=os.environ["GITHUB_REPOSITORY"], ref=os.environ["GITHUB_REF"],
                  event=os.environ["GITHUB_EVENT_NAME"], head_sha=head,
                  run_id=int(os.environ["GITHUB_RUN_ID"]), run_attempt=1)
    validate_source(source)
    if head != os.environ["GITHUB_SHA"] or subprocess.check_output(
            ["git","status","--porcelain","--untracked-files=no"], cwd=ROOT, text=True).strip():
        raise ValueError("Unverified checkout")
    integrity = playlist_integrity(ROOT)
    raw = PLAYLIST.read_bytes()
    allowed, rows, skips = selection(raw)
    temp = Path(os.environ["RUNNER_TEMP"]).resolve()
    if temp == ROOT or ROOT in temp.parents or not temp.is_dir() or not get_local_ffmpeg():
        raise ValueError("Isolated decoder environment required")
    blocked = existing_media_exclusions(ROOT, temp, os.environ)
    os.environ.pop("V2_ARCHIVE_PASSPHRASE", None)
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    report = run_day(PLAYLIST.read_bytes, expected_sha256=SHA, today=today,
                     blocked=blocked, archive_complete=True, eligible=allowed)
    if (playlist_integrity(ROOT) != integrity or report["scope_records"] != len(rows)
            or report["skipped"] != skips):
        raise ValueError("Step 7 scope or integrity changed")
    write_output(temp/"step7-existing"/"daily.json",
                 {"source":source,"report":private_report(report)}, ROOT,temp)
    counts = Counter(report["observations"][r["url_sha256"]]["day_result"]["status"]
                     for r in report["records"])
    print("Existing records checked:", report["scope_records"], "distinct URLs:",
          report["unique_urls"], "record counts:", dict(counts),
          "permanent failure decisions: 0")

if __name__ == "__main__":
    main()
