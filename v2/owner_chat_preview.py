"""Read one authenticated GitHub inbox event and preview an OWNER command."""
import json
import os
import re
from collections import Counter
from pathlib import Path

from channel_command_engine import bind_git_blob_revision, operate
from owner_command_proposal import PARTS_PATH, REPO, ROOT, PLAYLIST, make_proposal, preflight
from v2.owner_universal_engine import canonical_alias, group_key
from playlist_parts_manager import category, checksum, inventory, split_records, verified_parts

ISSUE = 1428
PREFIX = "/owner-preview "



STATUS_LEDGER = "owner_plan_20261205"  # Retained for existing status consumers.
CURRENT_STATUS_LEDGER = "owner_system_first_plan_20261208"


ORDERED_FIELDS = {"action", "source", "target", "channels", "range", "position"}
ORDERED_OPERATIONS = {"copy", "move", "reorder"}


def reject_duplicate_fields(fields):
    result = {}
    for key, value in fields:
        if key in result:
            raise ValueError("Duplicate field in OWNER command")
        result[key] = value
    return result


def protected_category(value):
    return isinstance(value, str) and canonical_alias(group_key(value)) in {"yabanci arsivi", "calismayanlar"}


def allowed_ordered_command(cmd):
    if (not isinstance(cmd, dict) or not set(cmd) <= ORDERED_FIELDS
            or not isinstance(cmd.get("action"), str) or cmd["action"] not in ORDERED_OPERATIONS
            or not isinstance(cmd.get("source"), str) or not cmd["source"].strip()
            or protected_category(cmd["source"]) or protected_category(cmd.get("target"))):
        return False
    if cmd["action"] != "reorder" and not isinstance(cmd.get("target"), str):
        return False
    if "channels" in cmd:
        choices = cmd["channels"]
        if (not isinstance(choices, list)
                or not all(isinstance(choice, str) or
                           (isinstance(choice, dict) and set(choice) in ({"name"}, {"position"}))
                           for choice in choices)):
            return False
    return True


def preview_ordered(raw, request):
    """Apply verified single-command rules in memory, without staging or writing."""
    if not isinstance(request, dict) or set(request) - {
        "commands", "expected_git_blob_sha", "expected_sha256", "request",
    }:
        raise ValueError("Invalid ordered OWNER preview")
    blob = request.get("expected_git_blob_sha")
    reason = request.get("request")
    commands = request.get("commands")
    if not isinstance(blob, str) or not re.fullmatch(r"[0-9a-f]{40}", blob):
        raise ValueError("Ordered preview requires the exact playlist blob")
    if not isinstance(reason, str) or not reason.startswith("OWNER_DIRECT_COMMAND:") or not reason.removeprefix("OWNER_DIRECT_COMMAND:").strip():
        raise ValueError("Explicit OWNER authorization required")
    if not isinstance(commands, list) or not 2 <= len(commands) <= 10:
        raise ValueError("Ordered preview requires 2 to 10 commands")
    if not all(allowed_ordered_command(cmd) for cmd in commands):
        raise ValueError("Unsupported ordered OWNER preview command")

    bound = bind_git_blob_revision(raw, request)
    working = raw
    steps = []
    def protected_records(data):
        return [record for record in split_records(data)[1] if protected_category(category(record))]

    original_protected = protected_records(raw)
    for index, command in enumerate(commands, 1):
        expected = bound["expected_sha256"] if index == 1 else checksum(working)
        working, _, report = operate(working, {**command, "request": reason,
                                               "expected_sha256": expected})
        if protected_records(working) != original_protected:
            raise ValueError("Ordered preview would modify protected records")
        steps.append({"step": index, "action": command["action"],
                      "before_total": report["before_total"], "after_total": report["after_total"]})
    return {"status": "ORDERED_PREVIEW", "base_sha256": bound["expected_sha256"],
            "result_sha256": checksum(working), "steps": steps,
            "playlist_written": False, "proposal_pushed": False}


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
    return {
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
        request = json.loads(body[len(prefix):])
        if not isinstance(request, dict) or not set(request) <= {
            "action", "source", "target", "channels", "range", "position",
            "expected_git_blob_sha", "expected_sha256", "request",
        } or request.get("action") not in {"copy", "move", "reorder"}:
            raise ValueError("Unsupported chat proposal command")
        comment_id = comment["id"]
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
    _, report, result_sha = preflight(raw, request)
    return {"status": "PREVIEW", "before_total": report["before_total"],
            "after_total": report["after_total"], "result_sha256": result_sha}


if __name__ == "__main__":
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    print(json.dumps(handle(event, propose=os.environ.get("OWNER_CHAT_PROPOSE") == "1"), indent=2))
