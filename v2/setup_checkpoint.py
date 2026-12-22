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
