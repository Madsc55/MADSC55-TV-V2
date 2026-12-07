"""Read-only Section 1 closeout check for one repository checkout.

Exit 0 means ready for manual review, 2 means prerequisites are still open.
This check never closes tasks, publishes playlist bytes or runs live probes.
"""
import argparse
import json
from pathlib import Path
import re

from v2.ibo_import_visibility_audit import compare_observation, load_observation
from v2.playlist_parts_manager import PLAYLIST, ROOT, checksum, verified_parts

REQUIRED_STAGE1 = frozenset(range(1, 46))
CLOSEOUT = {44, 45}
SCOPE_ONLY = {
    "owner_deferred_to_section2_not_technical",
    "owner_scope_waiver_not_technical",
    "owner_scope_change",
}
VALID_TASK_STATES = {"pending", "in_progress", "blocked", "completed"}
DIGEST = re.compile(r"[a-f0-9]{64}")


def task_status(plan):
    tasks = plan["tasks"]
    if not isinstance(tasks, list) or any(
        not isinstance(row, dict) or type(row.get("id")) is not int or row["id"] < 1
        for row in tasks
    ):
        raise ValueError("Invalid task entries")
    ids = [row["id"] for row in tasks]
    if len(set(ids)) != len(ids) or not REQUIRED_STAGE1.issubset(ids):
        raise ValueError("Incomplete or duplicate first-section task ledger")
    stage = {row["id"]: row for row in tasks if row["id"] in REQUIRED_STAGE1}
    if any(row.get("status") not in VALID_TASK_STATES for row in stage.values()):
        raise ValueError("Unknown first-section task status")
    open_ids = sorted(number for number, row in stage.items() if row["status"] != "completed")
    scopes = {
        tag: sorted(number for number, row in stage.items() if row.get("acceptance") == tag
                    and row["status"] == "completed")
        for tag in sorted(SCOPE_ONLY)
    }
    return open_ids, scopes


LEGACY_GROUPS = frozenset({
    "administrative_scope", "offline_code", "historical_partial",
    "recorded_scoped_checks", "recorded_drive_restore", "cancelled_epg",
})


def legacy_evidence(state):
    """Expose recorded historical scope without giving it current acceptance credit."""
    crosswalk = state.get("legacy_acceptance_crosswalk_20261206")
    if crosswalk is None:
        return None
    archived = state["statuses"]
    if (not isinstance(archived, list)
            or any(not isinstance(row, dict) or type(row.get("id")) is not int for row in archived)
            or sorted(row["id"] for row in archived) != list(range(1, 35))):
        raise ValueError("Invalid archived task IDs")
    encoded = json.dumps(archived, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    if checksum(encoded) != crosswalk["archived_statuses_sha256"]:
        raise ValueError("Historical acceptance crosswalk is stale")
    groups = crosswalk["groups"]
    if (not isinstance(groups, dict) or set(groups) != LEGACY_GROUPS
            or any(not isinstance(ids, list) or not ids or any(type(i) is not int for i in ids)
                   for ids in groups.values())):
        raise ValueError("Invalid historical acceptance groups")
    if sorted(i for ids in groups.values() for i in ids) != list(range(1, 35)):
        raise ValueError("Historical IDs must be covered exactly once")
    return {
        "archived_task_count": len(archived),
        "groups": groups,
        "historical_cohorts_may_overlap": crosswalk["cohorts"],
        "cohorts_must_not_be_summed": True,
        "google_drive_restore_recorded": crosswalk["google_drive_restore_recorded"],
        "s3_restore_verified_by_historical_crosswalk": False,
        "device_acceptance_verified_by_historical_crosswalk": False,
        "current_production_acceptance_from_historical_crosswalk": False,
    }


def check(root, *, published_snapshot=None):
    root = Path(root)
    raw = (root / PLAYLIST.name).read_bytes()
    digest = checksum(raw)
    restored, manifest = verified_parts(root / "v2/playlists/parts")
    if restored != raw:
        raise ValueError("Canonical playlist differs from verified parts")
    receipt = load_observation((root / "v2/ibo_authorized_change.json").read_text(encoding="utf-8"))
    if (not isinstance(receipt, dict) or not isinstance(receipt.get("base_sha256"), str)
            or DIGEST.fullmatch(receipt["base_sha256"]) is None or receipt.get("result_sha256") != digest):
        raise ValueError("Physical change receipt does not bind this canonical playlist")

    state = load_observation((root / "v2/tasks/state.json").read_text(encoding="utf-8"))
    plan = state["owner_plan_20261205"]
    open_ids, scopes = task_status(plan)
    blockers = []
    if any(number not in CLOSEOUT for number in open_ids):
        blockers.append("SECTION1_TASKS_OPEN")
    if plan.get("section2_enabled") is not False or plan.get("hourly_automation_enabled") is not False:
        blockers.append("MANUAL_SCOPE_NOT_CONFIRMED")
    observation = state.get("section1_ibo_device_counts_20261206")
    audit = None
    if isinstance(observation, dict):
        audit = compare_observation(raw, {
            "playlist_sha256": observation["canonical_playlist_sha256"],
            "counts": observation["observed_categories"],
        })
    device = audit["device_observation"] if audit else {}
    if device.get("full_inventory_counts_match") is not True:
        blockers.append("CURRENT_DEVICE_COUNT_MATCH_NOT_CONFIRMED")
    observed_digest = None
    if published_snapshot is not None:
        # The operator supplies a separately downloaded file. Matching bytes
        # are not a device import result or a substitute for checking GitHub CI.
        observed_digest = checksum(Path(published_snapshot).read_bytes())
    if observed_digest is None:
        published_status = "NOT_PROVIDED"
        blockers.append("PUBLISHED_PLAYLIST_NOT_CHECKED")
    elif observed_digest != digest:
        published_status = "MISMATCH"
        blockers.append("PUBLISHED_PLAYLIST_DIGEST_MISMATCH")
    else:
        published_status = "MATCH"
    return {
        "status": "BLOCKED" if blockers else "READY_FOR_MANUAL_REVIEW",
        "blockers": blockers,
        "open_task_ids": open_ids,
        "historical_evidence": legacy_evidence(state),
        "administrative_scope_closures": scopes,
        "playlist_sha256": digest,
        "published_snapshot_sha256": observed_digest,
        "published_snapshot_status": published_status,
        "records": manifest["total_records"],
        "parts": len(manifest["entries"]),
        "device_count_status": device.get("status", "NO_OBSERVATION"),
        "format_warnings": len(audit["format_findings"]) if audit else None,
        "merged_checks_verified_by_this_tool": False,
        "production_accepted_by_this_tool": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--published-snapshot", type=Path,
                        help="Separately downloaded current playlist, compared without network or playback")
    args = parser.parse_args()
    result = check(args.root, published_snapshot=args.published_snapshot)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result["blockers"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
