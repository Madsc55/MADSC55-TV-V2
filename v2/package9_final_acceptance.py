"""Package 9: evidence-bound final acceptance, no scheduler or live mutation."""
import json
import re
import tempfile
from pathlib import Path
from v2.playlist_parts_manager import checksum, split_records, verified_parts
from v2.package6_setup_security import save_recovery, recover_to_isolated_file, exact_head_checks
from v2.ibo_device_acceptance import validate_category_report
from v2.stage1_metadata_refresh import attr
from v2.secure_archive import atomic_write

def device_review(raw, report, playback, *, read_evidence):
    """Validate device assertions and retrieve exact evidence bytes; human signoff remains required."""
    category = validate_category_report(report, raw)
    from collections import Counter
    inventory = split_records(raw)[1]
    records = {checksum(r): r for r in inventory}
    favorite_ids = (attr(r.splitlines()[0].decode(), "tvg-id") for r in inventory)
    id_counts = Counter(value.casefold() for value in favorite_ids if value)
    if not isinstance(playback, dict) or playback.get("playlist_sha256") != checksum(raw):
        raise ValueError("Stale device playback evidence")
    if playback.get("session_id") != report["session_id"]:
        raise ValueError("Device session mismatch")
    rows = playback.get("channels")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Missing real device samples")
    seen=set()
    ids=set()
    for row in rows:
        h=row.get("entry_sha256")
        if h not in records or h in seen:
            raise ValueError("Unknown or duplicate device record")
        seen.add(h)
        tvg=attr(records[h].splitlines()[0].decode(),"tvg-id")
        if not tvg or tvg!=row.get("tvg_id") or tvg in ids or id_counts[tvg.casefold()] != 1:
            raise ValueError("Ambiguous favorite identity")
        ids.add(tvg)
        if not all(row.get(k) is True for k in ("video_observed","audio_observed","favorite_roundtrip_observed")) or type(row.get("seconds")) is not int or row["seconds"]<60:
            raise ValueError("Incomplete device observation")
        evidence=row.get("evidence")
        if not isinstance(evidence,dict) or not isinstance(evidence.get("ref"),str) or not evidence["ref"]:
            raise ValueError("Missing device evidence")
        data=read_evidence(evidence["ref"])
        if not isinstance(data,bytes) or not data or len(data)>64*1024*1024 or checksum(data)!=evidence.get("sha256"):
            raise ValueError("Evidence bytes mismatch")
    return {"status":"HUMAN_REVIEW_REQUIRED" if category["status"]=="CATEGORY_COUNTS_MATCH_REQUIRES_HUMAN_REVIEW" else "CATEGORY_REVIEW_FAILED",
            "samples":len(rows),"playlist_sha256":checksum(raw),"production_accepted":False,"epg_tested":False}

def hourly_readiness(state, *, head, runs, archive_verified, device_verified):
    plan=state["owner_system_first_plan_20261208"]
    if plan.get("scheduler_enabled") is not False:
        raise ValueError("Scheduler must remain off")
    return {"manual_preflight_ready":exact_head_checks(head,runs) and archive_verified is True and device_verified is True,
            "scheduler_enabled":False,"health_interval_minutes":60,"live_run_executed":False}

def interruption_restore(raw, parts, secret):
    """Simulated interruption and isolated recovery with complete part reconstruction."""
    reconstructed, manifest=verified_parts(Path(parts))
    if reconstructed!=raw:
        raise ValueError("Parts mismatch")
    with tempfile.TemporaryDirectory(prefix="package9-recovery-") as directory:
        path=Path(directory)
        receipt=save_recovery(raw,path/"setup-recovery.enc",secret,checksum(raw))
        # An incomplete output is never accepted as a canonical file.
        partial=path/"interrupted.tmp"
        atomic_write(partial,raw[:len(raw)//2])
        if checksum(partial.read_bytes())==checksum(raw):
            raise ValueError("Invalid interruption simulation")
        result=recover_to_isolated_file(path/"setup-recovery.enc",path/"setup-recovered.m3u8",secret,receipt)
        if result["restored_sha256"]!=checksum(raw):
            raise ValueError("Restore mismatch")
    return {"status":"ISOLATED_RESTORE_VERIFIED","playlist_sha256":checksum(raw),
            "parts":len(manifest["entries"]),"external_restore_verified":False,"live_playlist_modified":False}

def final_evidence_template(head, raw):
    if not isinstance(head,str) or not re.fullmatch(r"[a-f0-9]{40}",head):
        raise ValueError("Invalid main revision")
    return {"issue":905,"head_sha":head,"playlist_sha256":checksum(raw),
            "items":{str(i):{"status":"PENDING","evidence_refs":[]} for i in range(85,90)},
            "required":["device AV and favorite roundtrip","device package integrity",
                        "hourly health production evidence","independent external restore",
                        "all 89 item evidence reconciliation and OWNER signoff"],
            "production_accepted":False,"issue_closed":False,"scheduler_enabled":False}


def common_hourly_preflight(state,report,*,head,runs,archive_verified,device_verified):
    """Planning only: a metadata receipt never enables a scheduler."""
    receipt=hourly_readiness(state,head=head,runs=runs,archive_verified=archive_verified,device_verified=device_verified)
    plan=state["owner_system_first_plan_20261208"]
    locked=all(plan.get(k) is False for k in ("section2_enabled","channel_search_enabled","scheduler_enabled"))
    complete=(report.get("status")=="METADATA_COMPLETE" and report.get("scheduler_enabled") is False
              and report.get("publication_allowed") is False)
    return dict(receipt,manual_preflight_ready=receipt["manual_preflight_ready"] and complete and locked,
                requires_explicit_owner_release=True, scheduler_enabled=False)


def setup_readiness(root,state,evidence,*,head,runs,expected_playlist_sha):
    from v2.package6_setup_security import merged_setup_readback,review_closure_evidence
    readback=merged_setup_readback(root,head=head,runs=runs,expected_playlist_sha=expected_playlist_sha)
    if state!=json.loads((Path(root)/"v2/tasks/state.json").read_text()):
        raise ValueError("Setup state does not match checkout")
    closure=review_closure_evidence(state,evidence)
    return {"readback":readback,"closure":closure,"scheduler_enabled":False,"production_accepted":False}


def hourly_activation_preflight(state, report, *, head, runs, playlist_sha256,
                               archive_receipt, device_receipt):
    """Revision-bound 60-minute readiness check; never creates or starts cron."""
    if not isinstance(playlist_sha256, str) or not re.fullmatch(r"[a-f0-9]{64}", playlist_sha256):
        raise ValueError("Exact playlist digest required")
    auth = state.get("owner_full_completion_authorization_20261212", {})
    exclusions = auth.get("excluded", {})
    if not all(exclusions.get(k) is True for k in ("epg", "xmltv", "epg_tvg_id")):
        raise ValueError("EPG/XMLTV exclusion required")
    archive_ok = (archive_receipt.get("status") == "ARCHIVE_INPUTS_AUTHENTICATED"
                  and archive_receipt.get("storage_provenance_verified") is True
                  and archive_receipt.get("playlist_sha256") == playlist_sha256
                  and archive_receipt.get("head_sha") == head)
    device_ok = (device_receipt.get("playlist_sha256") == playlist_sha256
                 and device_receipt.get("production_accepted") is True
                 and device_receipt.get("head_sha") == head)
    revision_ok = report.get("playlist_sha256") == playlist_sha256 and report.get("head_sha") == head
    receipt = common_hourly_preflight(state, report, head=head, runs=runs,
                                       archive_verified=archive_ok, device_verified=device_ok)
    authorized = auth.get("additional_reauthorized", {}).get("hourly_automation") is True
    return dict(receipt, manual_preflight_ready=receipt["manual_preflight_ready"] and revision_ok and authorized,
                playlist_sha256=playlist_sha256, owner_authorized=authorized,
                requires_explicit_owner_release=not authorized, scheduler_enabled=False,
                epg_enabled=False, xmltv_enabled=False, production_accepted=False)
