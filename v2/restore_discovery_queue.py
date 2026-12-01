"""Download only the previous trusted encrypted queue; never expose plaintext."""
import json
import os
from pathlib import Path
import subprocess
from v2.discovery_metadata_queue import select_previous_artifact

def api(path):
    return subprocess.check_output(["gh","api",path,"--paginate","--slurp"],stderr=subprocess.DEVNULL)

LIVE_TAGS=("[stage2-unified-live]", "[group1-live-acceptance]", "[group2-live-acceptance]")

def tagged(run):
    message=run.get("head_commit",{}).get("message", "") or ""
    return any(tag in run.get("display_title", "") or tag in message for tag in LIVE_TAGS)

def main():
    repo=os.environ["GITHUB_REPOSITORY"]
    if repo!="Madsc55/MADSC55-TV-V2":
        raise ValueError("Unexpected repository")
    run=int(os.environ["GITHUB_RUN_ID"])
    pages=json.loads(api(f"repos/{repo}/actions/workflows/ci.yml/runs?branch=main&event=push&per_page=100"))
    runs=[r for page in pages for r in page["workflow_runs"] if tagged(r)]
    def artifacts(run_id):
        pages=json.loads(api(f"repos/{repo}/actions/runs/{int(run_id)}/artifacts?per_page=100"))
        return [a for page in pages for a in page["artifacts"]]
    selected=select_previous_artifact(runs,run,artifacts)
    if selected is None:
        print("No prior queue artifact found")
        return
    root=Path(os.environ["RUNNER_TEMP"])
    path=root/"previous-queue.zip"
    with path.open("xb") as out:
        subprocess.run(["gh","api",f"repos/{repo}/actions/artifacts/{int(selected['id'])}/zip"],stdout=out,stderr=subprocess.DEVNULL,check=True)
    (root/"previous-queue.sha256").write_text(selected["digest"].removeprefix("sha256:"))
    print("Prior encrypted queue downloaded")

if __name__=="__main__":
    main()
