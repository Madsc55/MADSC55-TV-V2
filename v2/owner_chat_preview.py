"""Read one authenticated GitHub inbox event and preview an OWNER command."""
import json
import os
from collections import Counter
from pathlib import Path

from owner_command_proposal import REPO, ROOT, PLAYLIST, preflight

ISSUE = 1428
PREFIX = "/owner-preview "


def handle(event):
    issue, comment = event["issue"], event["comment"]
    if (event.get("action") != "created" or event["repository"]["full_name"] != REPO
            or issue["number"] != ISSUE or "pull_request" in issue
            or event["sender"]["login"] != "Madsc55"
            or comment["user"]["login"] != "Madsc55"
            or comment["author_association"] != "OWNER"):
        raise ValueError("Unexpected OWNER inbox event")

    body = comment["body"]
    if body.strip() == "/owner-status":
        state = json.loads((ROOT / "v2/tasks/state.json").read_text(encoding="utf-8"))
        counts = Counter(row["status"] for row in state["owner_plan_20261205"]["tasks"])
        return {"status": "LEDGER_COUNTS", "tasks_by_status": dict(counts)}
    if len(body) > 8192 or not body.startswith(PREFIX):
        raise ValueError("Expected one bounded OWNER preview command")
    _, report, result_sha = preflight(PLAYLIST.read_bytes(), json.loads(body[len(PREFIX):]))
    return {"status": "PREVIEW", "before_total": report["before_total"],
            "after_total": report["after_total"], "result_sha256": result_sha}


if __name__ == "__main__":
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    print(json.dumps(handle(event), indent=2))
