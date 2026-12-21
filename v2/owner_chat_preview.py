"""Read one authenticated GitHub inbox event and preview an OWNER command."""
import json
import os
import re
from collections import Counter
from pathlib import Path

from channel_command_engine import (bind_git_blob_revision, operate, validate_batch_commands,
                                    allowed_batch_command, protected_batch_category, BatchCommandError,
                                    RENAME_FIELDS, LOGO_FIELDS, URL_CHANGE_FIELDS)
from owner_command_proposal import PARTS_PATH, REPO, ROOT, PLAYLIST, make_proposal, preflight
from playlist_parts_manager import checksum, inventory, split_records, verified_parts

ISSUE = 1428
PREFIX = "/owner-preview "



STATUS_LEDGER = "owner_plan_20261205"  # Retained for existing status consumers.
CURRENT_STATUS_LEDGER = "owner_system_first_plan_20261208"


ORDERED_OPERATIONS = {"copy", "move", "reorder"}


def reject_duplicate_fields(fields):
    result = {}
    for key, value in fields:
        if key in result:
            raise ValueError("Duplicate field in OWNER command")
        result[key] = value
    return result


# Keep existing preview helpers as aliases; the core engine is authoritative.
protected_category = protected_batch_category
allowed_ordered_command = allowed_batch_command


def ordered_request(request):
    """Canonical batch envelope; caller must already have passed OWNER inbox authorization."""
    if not isinstance(request, dict) or set(request) - {
        "commands", "expected_git_blob_sha", "expected_sha256", "request",
    }:
        raise BatchCommandError("Invalid ordered OWNER command")
    blob = request.get("expected_git_blob_sha")
    reason = request.get("request")
    if not isinstance(blob, str) or not re.fullmatch(r"[0-9a-f]{40}", blob):
        raise BatchCommandError("Ordered command requires the exact playlist blob")
    if not isinstance(reason, str) or not reason.startswith("OWNER_DIRECT_COMMAND:") or not reason.removeprefix("OWNER_DIRECT_COMMAND:").strip():
        raise BatchCommandError("Explicit OWNER authorization required")
    validate_batch_commands(request.get("commands"))
    return {**request, "action": "batch", "owner_override": True}


def preview_ordered(raw, request):
    """Use the exact production replay engine, with no staging or writing."""
    bound = bind_git_blob_revision(raw, ordered_request(request))
    result, _, report = operate(raw, bound)
    return {"status": "ORDERED_PREVIEW", "base_sha256": bound["expected_sha256"],
            "result_sha256": checksum(result), "steps": report["steps"],
            "playlist_written": False, "proposal_pushed": False}


def single_request(request):
    if isinstance(request, dict) and request.get("action") == "rename":
        public_fields = RENAME_FIELDS - {"owner_override"}
        if not (public_fields - {"expected_sha256"} <= set(request) <= public_fields):
            raise BatchCommandError("Rename requires exact occurrence and display-name evidence")
        if (not isinstance(request.get("expected_git_blob_sha"), str)
                or not re.fullmatch(r"[a-f0-9]{40}", request["expected_git_blob_sha"])
                or not isinstance(request.get("expected_record_sha256"), str)
                or not re.fullmatch(r"[a-f0-9]{64}", request["expected_record_sha256"])
                or not isinstance(request.get("request"), str)
                or not request["request"].startswith("OWNER_DIRECT_COMMAND:")
                or not request["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()):
            raise BatchCommandError("Rename requires exact OWNER, playlist and record evidence")
        return {**request, "owner_override": True}
    if isinstance(request, dict) and request.get("action") == "logo":
        public_fields = LOGO_FIELDS - {"owner_override"}
        if not (public_fields - {"expected_sha256"} <= set(request) <= public_fields):
            raise BatchCommandError("Logo requires exact occurrence and display-name evidence")
        if (not isinstance(request.get("expected_git_blob_sha"), str)
                or not re.fullmatch(r"[a-f0-9]{40}", request["expected_git_blob_sha"])
                or not isinstance(request.get("expected_record_sha256"), str)
                or not re.fullmatch(r"[a-f0-9]{64}", request["expected_record_sha256"])
                or not isinstance(request.get("request"), str)
                or not request["request"].startswith("OWNER_DIRECT_COMMAND:")
                or not request["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()):
            raise BatchCommandError("Logo requires exact OWNER, playlist and record evidence")
        return {**request, "owner_override": True}
    if isinstance(request, dict) and request.get("action") == "url":
        public_fields = URL_CHANGE_FIELDS - {"owner_override"}
        if not (public_fields - {"expected_sha256"} <= set(request) <= public_fields):
            raise BatchCommandError("URL change requires exact occurrence and display-name evidence")
        if (not isinstance(request.get("expected_git_blob_sha"), str)
                or not re.fullmatch(r"[a-f0-9]{40}", request["expected_git_blob_sha"])
                or not isinstance(request.get("expected_record_sha256"), str)
                or not re.fullmatch(r"[a-f0-9]{64}", request["expected_record_sha256"])
                or not isinstance(request.get("request"), str)
                or not request["request"].startswith("OWNER_DIRECT_COMMAND:")
                or not request["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()):
            raise BatchCommandError("URL change requires exact OWNER, playlist and record evidence")
        return {**request, "owner_override": True}
    if not isinstance(request, dict) or not set(request) <= {
        "action", "source", "target", "channels", "range", "position",
        "expected_git_blob_sha", "expected_sha256", "request",
    } or request.get("action") not in ORDERED_OPERATIONS:
        raise BatchCommandError("Unsupported OWNER command; only move, copy, reorder, single rename, logo and URL preflight are supported")
    return request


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
    base = "https://github.com/" + REPO + "/actions/runs/"
    links = " · ".join(f"[{name}]({base}{runs[name]})" for name in names)
    line = f"MAIN `{head}` · {links}"
    inventory_line = (f'{record["records"]} kayıt · {record["parts"]} parça · '
                      f'SHA-256 `{record["playlist_sha256"]}`')
    for ledger in (continuation, order):
        if ledger.count(line + "\n\n" + inventory_line + "\n") != 1:
            raise ValueError("Setup evidence differs between ledgers")
    return {"recorded_main": head, "recorded_push_runs": runs,
            "playlist_matches_checkpoint": playlist_sha == record["playlist_sha256"],
            "production_acceptance_inferred": False}


def owner_status(root):
    """Keep historical task counts separate from verified current file inventory."""
    current = (root / PLAYLIST.name).read_bytes()
    rebuilt, manifest = verified_parts(root / PARTS_PATH)
    if current != rebuilt:
        raise ValueError("Canonical playlist does not match the verified parts")
    _, records = split_records(current)
    state = json.loads((root / "v2/tasks/state.json").read_text(encoding="utf-8"))
    counts = Counter(row["status"] for row in state[STATUS_LEDGER]["tasks"])
    current_plan = state[CURRENT_STATUS_LEDGER]
    items = current_plan["items"]
    count = current_plan["work_item_count"]
    if (not isinstance(items, list) or type(count) is not int or count <= 0
            or len(items) != count
            or any(not isinstance(row, dict) or type(row.get("id")) is not int
                   or not isinstance(row.get("status"), str) or not row["status"].strip()
                   for row in items)
            or {row["id"] for row in items} != set(range(1, count + 1))):
        raise ValueError("Invalid current OWNER task ledger")
    evidence = {}
    if "setup_main_checkpoint" in state or count == 89:
        evidence["setup_checkpoint"] = setup_evidence(
            state, (root / "DEVAM_NOTU.md").read_text(encoding="utf-8"),
            (root / "v2/tasks/REMAINING_EXECUTION_ORDER.md").read_text(encoding="utf-8"),
            checksum(current))
    return {
        **evidence,
        "status": "LEDGER_COUNTS",
        "task_ledger": STATUS_LEDGER,
        "tasks_by_status": dict(counts),
        "current_plan": {
            "task_ledger": CURRENT_STATUS_LEDGER,
            "recorded_items": count,
            "recorded_status_counts": dict(Counter(row["status"] for row in items)),
            "production_acceptance_inferred": False,
        },
        "playlist": {
            "sha256": checksum(current),
            "records": len(records),
            "parts": len(manifest["entries"]),
            "category_records": dict(inventory(records)),
            "device_verified": False,
        },
    }


def handle(event, *, propose=False):
    issue, comment = event["issue"], event["comment"]
    if (event.get("action") != "created" or event["repository"]["full_name"] != REPO
            or issue["number"] != ISSUE or "pull_request" in issue
            or event["sender"]["login"] != "Madsc55"
            or comment["user"]["login"] != "Madsc55"
            or comment["author_association"] != "OWNER"):
        raise ValueError("Unexpected OWNER inbox event")

    body = comment["body"]
    if propose:
        prefix = "/owner-propose "
        if len(body) > 8192 or not body.startswith(prefix):
            raise ValueError("Expected a bounded OWNER proposal")
        request = json.loads(body[len(prefix):], object_pairs_hook=reject_duplicate_fields)
        if isinstance(request, dict) and "commands" in request:
            request = ordered_request(request)
        else:
            request = single_request(request)
        comment_id = comment.get("id")
        if type(comment_id) is not int or comment_id < 1:
            raise ValueError("Invalid GitHub comment ID")
        return make_proposal(ROOT, request, proposal_branch=f"owner/ibo-chat-{comment_id}")
    if body.strip() == "/owner-status":
        return owner_status(ROOT)
    if len(body) > 8192 or not body.startswith(PREFIX):
        raise ValueError("Expected a bounded OWNER preview command")
    request = json.loads(body[len(PREFIX):], object_pairs_hook=reject_duplicate_fields)
    raw = PLAYLIST.read_bytes()
    if isinstance(request, dict) and "commands" in request:
        return preview_ordered(raw, request)
    _, report, result_sha = preflight(raw, single_request(request))
    return {"status": "PREVIEW", "before_total": report["before_total"],
            "after_total": report["after_total"], "result_sha256": result_sha}


if __name__ == "__main__":
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    try:
        result = handle(event, propose=os.environ.get("OWNER_CHAT_PROPOSE") == "1")
    except BatchCommandError as exc:
        print(json.dumps({"status": "REJECTED", "reason": str(exc)}))
        raise SystemExit(1) from None
    except Exception:
        # Do not disclose command text, selectors, raw URLs or subprocess output.
        print(json.dumps({"status": "REJECTED", "reason": "OWNER input or revision validation failed"}))
        raise SystemExit(1) from None
    print(json.dumps(result, indent=2))
