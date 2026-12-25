"""Download only a revision-bound successful MAIN receipt; no channel discovery."""
import json
import hashlib
import os
import subprocess
import re
import time
from pathlib import Path

CODEBERG_ORIGIN = "https://codeberg.org"


def read_codeberg_row(path, member, head, *, expected_hash=None):
    path=Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size>20_000_000:
        raise ValueError("Invalid Codeberg receipt file")
    raw=path.read_bytes()
    if expected_hash is not None and hashlib.sha256(raw).hexdigest()!=expected_hash:
        raise ValueError("Codeberg receipt changed")
    doc=json.loads(raw)
    if (not isinstance(doc,dict) or not isinstance(head,str) or not re.fullmatch(r"[a-f0-9]{40}",head)
            or doc.get("head")!=head or any(doc.get(k) is not False for k in ("channel_discovery","playlist_modified","publication_authorized"))):
        raise ValueError("Invalid Codeberg receipt scope")
    rows=doc.get(member)
    if member not in {"credentials","providers"} or not isinstance(rows,list) or any(not isinstance(r,dict) for r in rows):
        raise ValueError("Invalid Codeberg receipt rows")
    matching=[r for r in rows if r.get("provider")=="codeberg"]
    if len(matching)!=1:
        raise ValueError("Missing/duplicate Codeberg row")
    row=matching[0]
    if member=="credentials":
        presence=row.get("presence")
        if not isinstance(presence,dict) or set(presence)!={"CODEBERG_READ_API_TOKEN"} or type(presence["CODEBERG_READ_API_TOKEN"]) is not bool:
            raise ValueError("Invalid Codeberg presence")
    if "retry_not_before" in row and (row.get("origin")!=CODEBERG_ORIGIN or row.get("status") not in {"HTTP_429","COOLDOWN_ACTIVE"}
            or type(row["retry_not_before"]) is not int or row["retry_not_before"]<=0
            or (member=="providers" and row.get("full_coverage_verified") is not False)):
        raise ValueError("Invalid Codeberg cooldown")
    if row.get("status")=="COOLDOWN_ACTIVE" and ("retry_not_before" not in row
            or (member=="providers" and (type(row.get("pages")) is not int or row["pages"]!=0
                or type(row.get("rows_observed")) is not int or row["rows_observed"]!=0 or row.get("continuation_verified") is not False))):
        raise ValueError("Invalid Codeberg cooldown-only receipt")
    return row


def prior_codeberg_cooldown(temp, *, clock=time.time):
    folder=Path(temp)/"package-e-prior"
    marker=folder/"pagination-provenance.json"
    if not marker.exists() and not marker.is_symlink():
        return 0
    if marker.is_symlink() or not marker.is_file() or marker.stat().st_size>4096:
        raise ValueError("Invalid pagination provenance")
    proof=json.loads(marker.read_bytes())
    if (not isinstance(proof,dict) or set(proof)!={"head","run","sha256"}
            or not isinstance(proof["sha256"],str) or not re.fullmatch(r"[a-f0-9]{64}",proof["sha256"])
            or type(proof["run"]) is not int or proof["run"]<=0):
        raise ValueError("Invalid pagination provenance")
    row=read_codeberg_row(folder/"package-e-pagination.json","providers",proof["head"],expected_hash=proof["sha256"])
    deadline=row.get("retry_not_before",0)
    if not deadline and row.get("status")=="HTTP_429":
        # Legacy receipts omit the server deadline. One conservative policy
        # hold is carried into the next receipt; it is not a server timestamp.
        from v2.discovery_provider_requests import retry_not_before
        return retry_not_before({},now=clock())
    return deadline if deadline>clock() else 0


def gh_json(args):
    return json.loads(subprocess.check_output(["gh", "api", *args], timeout=30))

def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted MAIN push required")
    repo = os.environ["GITHUB_REPOSITORY"]
    head = os.environ["GITHUB_SHA"]
    runs = gh_json([f"repos/{repo}/actions/workflows/package-a-source-receipts.yml/runs?branch=main&event=push&status=success&per_page=30"])["workflow_runs"]
    # Owner-reviewed historical terminal receipt; never treat the latest
    # partial run as a replacement for the verified historical baseline.
    baseline_run = 48796744605
    baseline_sha = "6db9658330e74b321f7186790b833ed3632873af"
    run = gh_json([f"repos/{repo}/actions/runs/{baseline_run}"])
    if (run["head_sha"] != baseline_sha or run["head_branch"] != "main" or
        run["event"] != "push" or run["conclusion"] != "success" or
        gh_json([f"repos/{repo}/compare/{baseline_sha}...{head}"])["status"] not in {"ahead","identical"}):
        raise ValueError("Historical baseline provenance mismatch")
    artifacts = gh_json([f"repos/{repo}/actions/runs/{baseline_run}/artifacts"])["artifacts"]
    if any(a["id"] == 16529495352 and a["name"] == "package-a-source-receipts" and not a["expired"] for a in artifacts):
        baseline_dest = Path(os.environ["RUNNER_TEMP"], "package-e-baseline")
        subprocess.check_call(["gh","run","download",str(baseline_run),"--repo",repo,"--name","package-a-source-receipts","--dir",str(baseline_dest)], timeout=60)
        receipt = baseline_dest/"package-e-pagination.json"
        if not receipt.is_file() or receipt.stat().st_size > 20_000_000:
            raise ValueError("Invalid historical receipt size")
        doc = json.loads(receipt.read_text())
        if doc.get("head") != baseline_sha or any(doc.get(k) is not False for k in ("channel_discovery","playlist_modified","publication_authorized")):
            raise ValueError("Historical receipt scope mismatch")
        github = next(r for r in doc["providers"] if r.get("provider") == "github")
        if github.get("rows_observed") != 14291 or github.get("pages") != 297 or len(github.get("slices",[])) != 21:
            raise ValueError("Historical receipt totals mismatch")
        print("Reviewed historical terminal baseline restored")
        # Also restore the latest independent MAIN receipt for provider cooldowns.
    # Expired artifact cannot silently certify historic totals.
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
        if receipt.is_symlink() or not receipt.is_file() or receipt.stat().st_size > 20_000_000:
            raise ValueError("Missing or oversized pagination receipt")
        doc = json.loads(receipt.read_text())
        if doc.get("head") != sha or any(doc.get(k) is not False for k in ("channel_discovery","playlist_modified","publication_authorized")):
            raise ValueError("Untrusted receipt scope")
        (dest/"pagination-provenance.json").write_text(json.dumps({
            "head":sha,"run":run["id"],"sha256":hashlib.sha256(receipt.read_bytes()).hexdigest(),
        }))
        # The source receipt is a sibling of the revision-verified pagination
        # receipt in the same successful ancestor run artifact. The marker
        # binds the exact bytes for the next local setup step.
        source = dest / "source-live-receipt.json"
        if source.is_file():
            if source.stat().st_size > 2_000_000:
                raise ValueError("Oversized prior source receipt")
            (dest / "source-provenance.json").write_text(json.dumps({
                "head": sha, "run": run["id"],
                "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            }))
        print("Previous MAIN receipt verified; run", run["id"])
        return
    print("No eligible prior MAIN receipt; start fresh")

if __name__ == "__main__":
    main()
