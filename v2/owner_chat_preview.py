"""Read one authenticated GitHub inbox event and preview an OWNER command."""
import json
import os
from collections import Counter
from pathlib import Path

from owner_command_proposal import PARTS_PATH, REPO, ROOT, PLAYLIST, make_proposal, preflight
from playlist_parts_manager import checksum, inventory, split_records, verified_parts

ISSUE = 1428
PREFIX = "/owner-preview "



STATUS_LEDGER = "owner_plan_20261205"


def owner_status(root):
    """Keep historical task counts separate from verified current file inventory."""
    current = (root / PLAYLIST.name).read_bytes()
    rebuilt, manifest = verified_parts(root / PARTS_PATH)
    if current != rebuilt:
        raise ValueError("Canonical playlist does not match the verified parts")
    _, records = split_records(current)
    state = json.loads((root / "v2/tasks/state.json").read_text(encoding="utf-8"))
    counts = Counter(row["status"] for row in state[STATUS_LEDGER]["tasks"])
    return {
        "status": "LEDGER_COUNTS",
        "task_ledger": STATUS_LEDGER,
        "tasks_by_status": dict(counts),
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
        raise ValueError("Expected one bounded OWNER preview command")
    _, report, result_sha = preflight(PLAYLIST.read_bytes(), json.loads(body[len(PREFIX):]))
    return {"status": "PREVIEW", "before_total": report["before_total"],
            "after_total": report["after_total"], "result_sha256": result_sha}


if __name__ == "__main__":
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    print(json.dumps(handle(event, propose=os.environ.get("OWNER_CHAT_PROPOSE") == "1"), indent=2))
