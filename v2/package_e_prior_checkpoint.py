"""Download only a revision-bound successful MAIN receipt; no channel discovery."""
import json
import os
import subprocess
from pathlib import Path

def gh_json(args):
    return json.loads(subprocess.check_output(["gh", "api", *args], timeout=30))

def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted MAIN push required")
    repo = os.environ["GITHUB_REPOSITORY"]
    head = os.environ["GITHUB_SHA"]
    runs = gh_json([f"repos/{repo}/actions/workflows/package-a-source-receipts.yml/runs?branch=main&event=push&status=success&per_page=30"])["workflow_runs"]
    dest = Path(os.environ["RUNNER_TEMP"], "package-e-prior")
    for run in runs:
        sha = run["head_sha"]
        if sha == head or run["head_branch"] != "main" or run["event"] != "push" or run["conclusion"] != "success":
            continue
        if gh_json([f"repos/{repo}/compare/{sha}...{head}"])["status"] != "ahead":
            continue
        artifacts = gh_json([f"repos/{repo}/actions/runs/{run['id']}/artifacts"])["artifacts"]
        if not any(a["name"] == "package-a-source-receipts" and not a["expired"] for a in artifacts):
            continue
        subprocess.check_call(["gh","run","download",str(run["id"]),"--repo",repo,"--name","package-a-source-receipts","--dir",str(dest)], timeout=60)
        receipt = dest/"package-e-pagination.json"
        if not receipt.is_file() or receipt.stat().st_size > 20_000_000:
            raise ValueError("Missing or oversized pagination receipt")
        doc = json.loads(receipt.read_text())
        if doc.get("head") != sha or any(doc.get(k) is not False for k in ("channel_discovery","playlist_modified","publication_authorized")):
            raise ValueError("Untrusted receipt scope")
        print("Previous MAIN receipt verified; run", run["id"])
        return
    print("No eligible prior MAIN receipt; start fresh")

if __name__ == "__main__":
    main()
