"""Shared read-only verification of the setup checkpoint in all three ledgers."""
import re

REPO = "Madsc55/MADSC55-TV-V2"


def setup_evidence(state, continuation, order, playlist_sha):
    """Match the recorded MAIN checkpoint across all ledgers, without inferring live acceptance."""
    record = state["setup_main_checkpoint"]
    head = record["main"]
    runs = record["successful_push_runs"]
    names = ("Offline CI", "V2 Main Production Security Gate", "Package A source setup receipts")
    if (not isinstance(head, str) or not re.fullmatch(r"[a-f0-9]{40}", head)
            or not isinstance(runs, dict) or set(runs) != set(names)
            or any(type(n) is not int or n <= 0 for n in runs.values()) or len(set(runs.values())) != 3
            or not re.fullmatch(r"[a-f0-9]{64}", record["playlist_sha256"])
            or record["parts"] != 22 or type(record["records"]) is not int or record["records"] < 1
            or record.get("production_accepted") is not False):
        raise ValueError("Invalid setup checkpoint")
    comparison = record.get("protected_blob_comparison")
    if (record.get("reviewed_through") != head or not isinstance(comparison, dict)
            or comparison.get("head") != head or comparison.get("unchanged") != 24
            or not isinstance(comparison.get("base"), str)
            or not re.fullmatch(r"[a-f0-9]{40}", comparison["base"])
            or record.get("owner_1428") != "production_readback_pending"
            or record.get("drive_independent_restore") not in {"deferred", "blocked_missing_current_inputs"}
            or record.get("source_live_acceptance") is not False or record.get("final_905") != "open"):
        raise ValueError("Invalid setup scope or protected inventory")
    if record["drive_independent_restore"] == "blocked_missing_current_inputs":
        evidence = record.get("drive_input_evidence")
        if (not isinstance(evidence, dict) or evidence.get("scope") != "CURRENT_V2_ARCHIVES"
                or any(evidence.get(field) is not False for field in (
                    "current_ciphertexts_and_receipts_verified", "approved_destination_verified",
                    "real_backup_performed", "real_restore_performed"))):
            raise ValueError("Unverified current Drive evidence")
    base = "https://github.com/" + REPO + "/actions/runs/"
    links = " · ".join(f"[{name}]({base}{runs[name]})" for name in names)
    line = f"MAIN `{head}` · {links}"
    inventory_line = (f'{record["records"]} kayıt · {record["parts"]} parça · '
                      f'SHA-256 `{record["playlist_sha256"]}`')
    receipts = record.get("merged_prs")
    if not isinstance(receipts, dict) or not receipts:
        raise ValueError("Missing PR receipts")
    seen = set(runs.values())
    merges = set()
    for number, receipt in receipts.items():
        if (not isinstance(number, str) or not re.fullmatch(r"[1-9][0-9]*", number)
                or not isinstance(receipt, dict)
                or any(not isinstance(receipt.get(k), str) or not re.fullmatch(r"[a-f0-9]{40}", receipt[k])
                       for k in ("head", "merge"))
                or receipt["merge"] in merges or receipt["head"] == receipt["merge"]):
            raise ValueError("Invalid PR revision")
        merges.add(receipt["merge"])
        pr_runs = receipt.get("successful_pr_runs")
        if (not isinstance(pr_runs, dict) or set(pr_runs) != set(names)
                or any(type(n) is not int or n <= 0 or n in seen for n in pr_runs.values())
                or len(set(pr_runs.values())) != 3):
            raise ValueError("Invalid PR receipts")
        seen.update(pr_runs.values())
    if head not in merges:
        raise ValueError("Checkpoint does not identify a recorded merge")
    for ledger in (continuation, order):
        if ledger.count(line + "\n\n" + inventory_line + "\n") != 1:
            raise ValueError("Setup evidence differs between ledgers")
    return {"recorded_main": head, "recorded_push_runs": runs,
            "playlist_matches_checkpoint": playlist_sha == record["playlist_sha256"],
            "drive_independent_restore": record["drive_independent_restore"],
            "production_acceptance_inferred": False}


def official_setup_evidence(state, continuation, order):
    """Verify per-item repository evidence and the explicit remaining live scope.

    This is a ledger integrity check, not a claim of authenticated external
    restore, real stream tests or production/device acceptance.
    """
    import hashlib
    import json
    record=state["official_setup_review_20261223"]
    checkpoint=state["setup_main_checkpoint"]
    plan=state["owner_nine_step_plan_20261223"]
    original=state["owner_system_first_plan_20261208"]["items"]
    if [row["id"] for row in original]!=list(range(1,90)):
        raise ValueError("Invalid 89-item plan")
    excluded={37,49,55}
    active=set(range(1,63))-excluded
    external={row["id"] for row in original[:62] if row["final_reconciliation"]["category"]=="external"}
    items=record["items"]
    if (set(items)!={str(i) for i in active} or record["external_pending_ids"]!=sorted(external)
            or record["inactive_ids"]!=sorted(excluded) or record["recorded_main"]!=checkpoint["main"]
            or record["main_checks"]!=checkpoint["successful_push_runs"]
            or record.get("external_restore_verified") is not False
            or record.get("live_acceptance") is not False or record.get("production_accepted") is not False):
        raise ValueError("Missing or overstated technical evidence")
    for i in active:
        item=items[str(i)]
        row=original[i-1]
        if (item.get("offline_result")!="PASS" or item.get("scope")!="REPOSITORY_OFFLINE_CONTRACT"
                or not isinstance(item.get("tests"),list) or not item["tests"]
                or len(set(item["tests"]))!=len(item["tests"])
                or any(not isinstance(t,str) or not re.fullmatch(r"v2\.test_[A-Za-z0-9_]+\.[A-Za-z0-9_]+\.test_[A-Za-z0-9_]+",t) for t in item["tests"])
                or item.get("external_acceptance_pending")!=(i in external)
                or row.get("official_setup_evidence")!=item
                or row.get("status")!=("pending" if i in external else "completed")):
            raise ValueError("Per-item setup evidence differs from task ledger")
    if (plan.get("live_steps_locked")!=[7,8,9] or any(plan.get(k) is not False for k in
            ("channel_tests_enabled","channel_search_enabled","automatic_merge_enabled","physical_channel_writes_enabled"))
            or any(original[i-1]["status"]!="locked" for i in range(63,90))
            or any(row["status"]!="complete" for row in plan["steps"][:5])):
        raise ValueError("Setup-first hold changed")
    digest=hashlib.sha256(json.dumps(items,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    marker=f"SETUP-ITEM-EVIDENCE-20261223: {digest} | offline={len(items)} | external_pending={len(external)} | live_locked=27"
    if record["item_evidence_sha256"]!=digest or any(text.splitlines().count(marker)!=1 for text in (continuation,order)):
        raise ValueError("Three setup ledgers differ")
    # Historical setup snapshot stays locked; current OWNER scope is a separate
    # execution disposition, never an authorization or production acceptance.
    cancellation=state.get("owner_country_discovery_cancellation_20261223",{})
    from v2.owner_country_scope import CANCELLED_COUNTRIES
    runtime=cancellation.get("step8_runtime_scope",{})
    if (cancellation.get("status")!="OWNER_CANCELLED"
            or cancellation.get("existing_channels_unchanged") is not True
            or cancellation.get("turkey_discovery_retained") is not True
            or set(runtime.get("cancelled_country_codes",[]))!=CANCELLED_COUNTRIES
            or runtime.get("retained")!=["TR","TURKISH_LANGUAGE_DIASPORA"]
            or state["owner_system_first_plan_20261208"].get("hourly_scan_cancelled") is not True):
        raise ValueError("Current OWNER cancellation scope missing or changed")
    daily=state.get("owner_step7_daily_readonly_release_20261225",{})
    if (daily.get("owner_authorized") is not True or daily.get("readonly") is not True
            or any(daily.get(k) is not False for k in
                ("hourly","discovery","physical_writes","automatic_move","automatic_merge"))):
        raise ValueError("Daily observation is not the authorized read-only scope")
    effective={"historical_locked_ids":list(range(63,90)),
               "owner_cancelled_live_ids":[64,87],
               "remaining_live_locked_ids":[i for i in range(63,90) if i not in (64,87)],
               "partial_scope":{"63":{"retained":["TR"],"cancelled":["CY","CY-NORTH"]}},
               "owner_cancelled_country_codes":sorted(CANCELLED_COUNTRIES),
               "hourly_health_cancelled":True,"daily_readonly_observation_separate":True,
               "new_live_authorization":False}
    if state.get("owner_effective_execution_scope_20261226")!=effective:
        raise ValueError("Current execution scope differs from recorded OWNER disposition")
    return {"offline_contract_count":len(items),"technical_only_complete":len(active-external),
            "external_pending_ids":sorted(external),"inactive_ids":sorted(excluded),
            "live_locked_count":27,"effective_live_scope":effective,
            "remaining_live_locked_count":len(effective["remaining_live_locked_ids"]),
            "production_accepted":False,"item_evidence_sha256":digest}
