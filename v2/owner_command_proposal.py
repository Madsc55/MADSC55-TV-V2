#!/usr/bin/env python3
"""One-shot, owner-initiated proposal from a trusted local checkout.

No scheduled workflow, no channel discovery, no direct main write.
The existing command engine and all three required PR checks remain authoritative.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

from channel_command_engine import bind_git_blob_revision, prepare_owner_command, BatchCommandError
from playlist_parts_manager import PLAYLIST, ROOT, checksum

REPO = "Madsc55/MADSC55-TV-V2"
PLAYLIST_PATH = PLAYLIST.relative_to(ROOT).as_posix()
PARTS_PATH = "v2/playlists/parts"
REQUIRED = frozenset({"Offline CI", "V2 Main Production Security Gate",
                      "Package A source setup receipts"})
REMOTE_URLS = frozenset({
    "https://github.com/" + REPO, "https://github.com/" + REPO + ".git",
    "git@github.com:" + REPO + ".git", "ssh://git@github.com/" + REPO + ".git",
})
SAFE_PATH = re.compile(r"v2/playlists/parts/(?:00(?:[01][0-9]|2[01])\.m3u|manifest\.json)\Z")


def run(argv, cwd, *, capture=True):
    result = subprocess.run(argv, cwd=cwd, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None,
                            stderr=subprocess.PIPE if capture else None, timeout=600)
    return result.stdout.strip() if capture else ""


def allowed_paths(paths):
    return bool(paths) and all(
        p in {PLAYLIST_PATH, "v2/ibo_authorized_change.json",
              "v2/playlists/channel_status.json"} or SAFE_PATH.fullmatch(p)
        for p in paths)


def required_checks_pass(runs, head, *, event="pull_request"):
    """Require the latest attempt of EACH named workflow on the exact revision."""
    if event not in {"pull_request", "push"} or not isinstance(runs, list) or not isinstance(head, str) or not re.fullmatch(r"[a-f0-9]{40}", head):
        return False
    latest = {}
    for item in runs:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            return False
        if (item.get("name") not in REQUIRED or item.get("head_sha") != head
                or item.get("event") != event):
            continue
        name = item["name"]
        order = (item.get("run_number", 0), item.get("run_attempt", 0), item.get("id", 0))
        if any(type(n) is not int or n < 0 for n in order):
            return False
        if name in latest and order == latest[name][0] and latest[name][1] != item:
            return False
        if name not in latest or order > latest[name][0]:
            latest[name] = (order, item)
    return set(latest) == REQUIRED and all(
        row.get("status") == "completed" and row.get("conclusion") == "success"
        for _, row in latest.values())


def pr_checks_blocker(root, head, response, *, proposal=None, event="pull_request"):
    """Return a fixed diagnostic without exposing evidence or weakening the checks."""
    from v2.package6_setup_security import exact_head_job_checks

    def complete_page(doc, key):
        rows = doc.get(key) if isinstance(doc, dict) else None
        return (isinstance(rows, list) and type(doc.get("total_count")) is int
                and len(rows) == doc["total_count"])

    if not complete_page(response, "workflow_runs"):
        return "INCOMPLETE_WORKFLOW_INVENTORY"
    runs = response["workflow_runs"]
    if not required_checks_pass(runs, head, event=event):
        return "REQUIRED_WORKFLOWS_NOT_PASSED"
    selected = [r for r in runs if r["name"] in REQUIRED and r.get("event") == event
                and r.get("head_sha") == head]
    if any(type(r.get(key)) is not int or r[key] <= 0
           for r in selected for key in ("run_attempt", "run_number", "id")):
        return "INVALID_WORKFLOW_IDENTITY"

    if len({r["id"] for r in selected}) != len(selected):
        return "INVALID_WORKFLOW_IDENTITY"
    if event == "push" and (proposal is not None or any(row.get("head_branch") != "main" for row in selected)):
        return "UNVERIFIED_MAIN_ASSOCIATION"
    if proposal is not None:
        number, branch, base = proposal
        for row in selected:
            links = row.get("pull_requests")
            if (row.get("head_branch") != branch or not isinstance(links, list)
                    or not any(isinstance(link, dict) and link.get("number") == number
                               and isinstance(link.get("head"), dict)
                               and link["head"].get("sha") == head and link["head"].get("ref") == branch
                               and isinstance(link.get("base"), dict)
                               and link["base"].get("sha") == base and link["base"].get("ref") == "main"
                               for link in links)):
                return "UNVERIFIED_PR_ASSOCIATION"

    def jobs(run_id):
        page = json.loads(run(["gh", "api", "repos/" + REPO +
                               f"/actions/runs/{run_id}/jobs?filter=latest&per_page=100"], root))
        return page["jobs"] if complete_page(page, "jobs") else []

    return None if exact_head_job_checks(head, selected, jobs) else "UNVERIFIED_REQUIRED_JOBS"


def checked_pr_jobs(root, head, response, *, proposal=None):
    return pr_checks_blocker(root, head, response, proposal=proposal) is None


def validate_authorization(request):
    blob = request.get("expected_git_blob_sha") if isinstance(request, dict) else None
    if not isinstance(blob, str) or not re.fullmatch(r"[0-9a-f]{40}", blob):
        raise ValueError("Owner request requires the exact reviewed playlist blob SHA")
    reason = request.get("request")
    prefix = "OWNER_DIRECT_COMMAND:"
    if not isinstance(reason, str) or not reason.startswith(prefix) or not reason[len(prefix):].strip():
        raise ValueError("Explicit OWNER_DIRECT_COMMAND authorization required")


def preflight(data, request):
    validate_authorization(request)
    bind_git_blob_revision(data, request)
    return prepare_owner_command(data, request)


def main_sha(root):
    line = run(["git", "ls-remote", "--exit-code", "origin", "refs/heads/main"], root)
    sha, ref = line.split()
    if ref != "refs/heads/main" or not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Cannot verify remote main")
    return sha


def reuse_chat_proposal(work, branch, base):
    """Reuse a published proposal only if its parent and exact tree match."""
    ref = "refs/heads/" + branch
    advertised = run(["git", "ls-remote", "origin", ref], work)
    if not advertised:
        return None
    run(["git", "fetch", "--no-tags", "origin", ref], work)
    head = run(["git", "rev-parse", "FETCH_HEAD"], work)
    parents = run(["git", "show", "-s", "--format=%P", head], work)
    expected_tree = run(["git", "write-tree"], work)
    if parents != base or run(["git", "rev-parse", head + "^{tree}"], work) != expected_tree:
        raise ValueError("Existing chat proposal disagrees with the verified command")
    return head


def make_proposal(root, request, *, submit=False, proposal_branch=None, move_envelope=None):
    if isinstance(request, dict) and request.get("action") in {"batch", "rename", "logo", "url"} and submit:
        raise BatchCommandError("OWNER batch, rename, logo or URL requires the isolated chat proposal path")
    if run(["git", "remote", "get-url", "origin"], root) not in REMOTE_URLS:
        raise ValueError("Unexpected origin repository")
    if proposal_branch is not None and (submit or not re.fullmatch(r"owner/ibo-chat-[1-9][0-9]*", proposal_branch)):
        raise ValueError("Invalid chat proposal branch")
    if move_envelope is not None and (not proposal_branch or submit):
        raise ValueError("Reusable OWNER move requires authenticated chat path")
    if (submit or proposal_branch) and run(["git", "remote", "get-url", "--push", "origin"], root) not in REMOTE_URLS:
        raise ValueError("Unexpected push repository")
    run(["git", "fetch", "--no-tags", "origin", "refs/heads/main"], root)
    base = run(["git", "rev-parse", "FETCH_HEAD"], root)
    if base != main_sha(root):
        raise ValueError("Main changed while fetching; refuse stale request")
    # Random branch identity prevents collisions without overwriting existing refs.
    branch = proposal_branch or "owner/ibo-" + uuid.uuid4().hex
    with tempfile.TemporaryDirectory(prefix="owner-ibo-") as tmp:
        work = Path(tmp) / "checkout"
        run(["git", "worktree", "add", "--detach", str(work), base], root)
        try:
            scoped=None
            exact_payloads=None
            if submit or proposal_branch:
                from v2.package4_owner_metadata import require_owner_publication_release
                from v2.package3_common_engine import unique_checkpoint_keys
                from v2.owner_exact_quarantine_release import release_for
                state=json.loads((work/"v2/tasks/state.json").read_bytes(),object_pairs_hook=unique_checkpoint_keys)
                # The exact release is available only to the authenticated chat
                # proposal branch. No general physical or media release.
                scoped=release_for(state,request) if proposal_branch else None
                if move_envelope is not None:
                    from v2.owner_chat_move import candidate_payloads, parse_comment, get_comment
                    comment_id=int(proposal_branch.rsplit("-",1)[1])
                    verified=parse_comment(get_comment(comment_id),comment_id)
                    if verified!=move_envelope:
                        raise ValueError("OWNER comment changed")
                    request,exact_payloads=candidate_payloads(work,verified,base,state)
                elif scoped is None:
                    require_owner_publication_release(state)
            old = (work / PLAYLIST_PATH).read_bytes()
            bound, report, result_sha = preflight(old, request)
            request_path = Path(tmp) / "request.json"
            request_path.write_text(json.dumps(bound, ensure_ascii=False), encoding="utf-8")
            # Trusted reviewed main code, no shell expansion of request fields.
            if exact_payloads is not None:
                for path,data in exact_payloads.items():
                    (work/path).write_bytes(data)
            elif scoped is not None:
                from v2.owner_exact_quarantine_release import changed_payloads
                payloads=changed_payloads(work,old,bound,scoped)
                if {p:checksum(b) for p,b in payloads.items()}!=scoped["changed_file_sha256"]:
                    raise ValueError("ONE-SHOT OWNER payload differs from reviewed release")
                # All bytes are verified before any disposable worktree write;
                # no publication until the existing isolated branch path.
                for path, data in payloads.items():
                    (work/path).write_bytes(data)
            else:
                run([sys.executable, "-B", "v2/channel_command_engine.py", "--request",
                     str(request_path), "--apply"], work)
            if checksum((work / PLAYLIST_PATH).read_bytes()) != result_sha:
                raise ValueError("Prepared and applied playlist disagree")
            # Enforce the production layout even when Python assertions are disabled.
            verifier = ("import sys; sys.path.insert(0,'v2'); from playlist_parts_manager import "
                        "verified_parts,PARTS,PLAYLIST; rebuilt,manifest=verified_parts(PARTS); "
                        "sys.exit(0 if rebuilt==PLAYLIST.read_bytes() and "
                        "len(manifest['entries'])==22 else 1)")
            run([sys.executable, "-B", "-c", verifier], work)
            run(["git", "add", "--", PLAYLIST_PATH, PARTS_PATH,
                 "v2/ibo_authorized_change.json"], work)
            if (work / "v2/playlists/channel_status.json").exists():
                run(["git", "add", "--", "v2/playlists/channel_status.json"], work)
            changed = run(["git", "diff", "--cached", "--name-only"], work).splitlines()
            if not changed:
                if bound["action"] == "batch":
                    return {"status": "NO_CHANGE", "steps": report["steps"],
                            "result_sha256": result_sha}
                if bound["action"] in {"rename", "logo"}:
                    return {"status": "NO_CHANGE", "result_sha256": result_sha}
                return {"status": "NO_CHANGE", "preview": report}
            if not allowed_paths(changed):
                raise ValueError("Unexpected proposal paths")
            if run(["git", "diff", "--name-only"], work):
                raise ValueError("Unstaged tracked changes")
            if run(["git", "ls-files", "--others", "--exclude-standard"], work):
                raise ValueError("Unexpected untracked files")
            result = {"status": "PREVIEW", "base": base, "preview": report,
                      "result_sha256": result_sha, "changed_paths": changed}
            if not (submit or proposal_branch):
                return result
            if main_sha(root) != base:
                raise ValueError("Main changed before proposal; revalidate selection")
            if proposal_branch:
                existing = reuse_chat_proposal(work, branch, base)
                if existing:
                    return {"status": "BRANCH_PUSHED", "base": base, "head": existing,
                            "branch": branch, "result_sha256": result_sha, "reused": True}
            run(["git", "commit", "-m", "OWNER: reviewed canonical channel command"], work)
            head = run(["git", "rev-parse", "HEAD"], work)
            run(["git", "push", "origin", "HEAD:refs/heads/" + branch], work)
            if proposal_branch:
                return {"status": "BRANCH_PUSHED", "base": base, "head": head,
                        "branch": branch, "result_sha256": result_sha}
            url = run(["gh", "pr", "create", "--repo", REPO, "--base", "main",
                       "--head", branch, "--title", "OWNER: canonical channel command",
                       "--body", "Exact owner command; canonical bytes and parts validated. "
                       "All three required PR checks must pass before merge."], work)
            if not re.fullmatch(r"https://github\.com/Madsc55/MADSC55-TV-V2/pull/[1-9][0-9]*", url):
                raise ValueError("Proposal pushed; PR URL could not be verified")
            return {**result, "status": "PR_OPEN", "head": head, "pr": url}
        finally:
            run(["git", "worktree", "remove", "--force", str(work)], root)


def verify_merged_tree(root, merge, head, base):
    """Confirm MAIN contains the exact approved tree and merge parents."""
    if not isinstance(merge, str) or not re.fullmatch(r"[0-9a-f]{40}", merge):
        return False
    run(["git", "fetch", "--no-tags", "origin", "refs/heads/main"], root)
    run(["git", "merge-base", "--is-ancestor", merge, "FETCH_HEAD"], root)
    parents = run(["git", "show", "-s", "--format=%P", merge], root)
    if parents.split() not in ([base, head], [base]) or (
        run(["git", "rev-parse", merge + "^{tree}"], root)
        != run(["git", "rev-parse", head + "^{tree}"], root)
    ):
        return False
    # A later documentation commit is harmless; a later playlist or receipt
    # change means the reviewed OWNER result is no longer the MAIN readback.
    protected_changes = run(["git", "diff", "--no-renames", "--name-only",
                             merge, "FETCH_HEAD", "--", PLAYLIST_PATH, PARTS_PATH,
                             "v2/ibo_authorized_change.json",
                             "v2/playlists/channel_status.json"], root)
    return not protected_changes


def read_main_payload(root, merge, base):
    """Independently read exact MAIN Git blobs, not the local worktree or preview."""
    from v2.playlist_parts_manager import MAX_BYTES, MAX_MANIFEST_BYTES
    from v2.package6_setup_security import playlist_integrity
    from v2.setup_scope_guard import _unique

    for revision in (merge, base):
        if not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{40}", revision):
            raise ValueError("Invalid reviewed revision")
    current = main_sha(root)
    run(["git", "fetch", "--no-tags", "origin", "refs/heads/main"], root)
    if run(["git", "rev-parse", "FETCH_HEAD"], root) != current:
        raise ValueError("Main changed during payload readback")
    run(["git", "merge-base", "--is-ancestor", merge, current], root)
    protected = [PLAYLIST_PATH, PARTS_PATH, "v2/ibo_authorized_change.json", "v2/playlists/channel_status.json"]
    if run(["git", "diff", "--no-renames", "--name-only", merge, current, "--", *protected], root):
        raise ValueError("MAIN payload advanced after reviewed merge")
    expected = {PLAYLIST_PATH:64*1024*1024, "v2/ibo_authorized_change.json":2*1024*1024,
                PARTS_PATH+"/manifest.json":MAX_MANIFEST_BYTES}
    expected.update({f"{PARTS_PATH}/{i:04d}.m3u":MAX_BYTES for i in range(22)})

    def blobs(revision, names):
        lines=run(["git","ls-tree","-r",revision,"--",*names],root).splitlines()
        results={}
        for line in lines:
            meta, path=line.split("\t",1)
            mode,kind,oid=meta.split()
            if path not in names or path in results or mode!="100644" or kind!="blob" or not re.fullmatch(r"[a-f0-9]{40}",oid):
                raise ValueError("Unexpected MAIN payload object")
            size=int(run(["git","cat-file","-s",oid],root))
            if not 0<size<=names[path]:
                raise ValueError("MAIN payload object exceeds bound")
            data=subprocess.run(["git","cat-file","blob",oid],cwd=root,check=True,
                                stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120).stdout
            if len(data)!=size or hashlib.sha1(b"blob "+str(size).encode()+b"\0"+data).hexdigest()!=oid:
                raise ValueError("MAIN payload blob mismatch")
            results[path]=data
        if set(results)!=set(names):
            raise ValueError("MAIN payload is incomplete")
        return results

    # Reject extra numbered .m3u parts (including nonregular paths).
    listing=run(["git","ls-tree","-r","--name-only",current,"--",PARTS_PATH],root).splitlines()
    if {p for p in listing if p.endswith(".m3u")}!={p for p in expected if p.endswith(".m3u")}:
        raise ValueError("Unexpected MAIN parts inventory")
    data=blobs(current,expected)
    previous=blobs(base,{PLAYLIST_PATH:expected[PLAYLIST_PATH]})[PLAYLIST_PATH]
    authorization=json.loads(data["v2/ibo_authorized_change.json"],object_pairs_hook=_unique)
    if not isinstance(authorization,dict) or authorization.get("base_sha256")!=checksum(previous):
        raise ValueError("MAIN authorization is not bound to reviewed base")
    with tempfile.TemporaryDirectory(prefix="owner-main-readback-") as folder:
        target=Path(folder)
        for path,payload in data.items():
            dest=target/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(payload)
        receipt=playlist_integrity(target)
    if main_sha(root)!=current:
        raise ValueError("MAIN moved during byte readback")
    return {**receipt,"main_readback_commit":current,"base_sha256":checksum(previous),
            "authorization_sha256":checksum(data["v2/ibo_authorized_change.json"]),
            "manifest_sha256":checksum(data[PARTS_PATH+"/manifest.json"])}


def verify_finished_proposal(root, pr, head, base, merge):
    """Read back the exact completed merge, including all MAIN checks.

    A failed or interrupted readback is retryable; no second merge or write.
    """
    result = {"status": "MERGED_READBACK_UNVERIFIED", "pr": pr, "merge_commit": merge}
    try:
        if not verify_merged_tree(root, merge, head, base):
            return result
        runs = json.loads(run(["gh", "api", "--method", "GET", "repos/" + REPO + "/actions/runs",
                               "-f", "head_sha=" + merge, "-f", "event=push",
                               "-f", "per_page=100"], root))
        blocker = pr_checks_blocker(root, merge, runs, event="push")
        if blocker is not None:
            return {**result, "status": "MERGED_MAIN_CHECKS_NOT_PASSED", "reason": blocker}
        receipt = read_main_payload(root, merge, base)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        return result
    return {**result, "status": "MERGED", "physical_readback":receipt}


def finish_proposal(root, pr, head, base):
    """Merge a verified proposal only after all three exact-head PR runs pass.

    No admin bypass, force merge, protection change or automatic retries.
    """
    if not re.fullmatch(r"https://github\.com/Madsc55/MADSC55-TV-V2/pull/[1-9][0-9]*", pr):
        raise ValueError("Unexpected PR URL")
    if not all(re.fullmatch(r"[0-9a-f]{40}", x) for x in (head, base)):
        raise ValueError("Invalid expected revision")
    if run(["git", "remote", "get-url", "origin"], root) not in REMOTE_URLS:
        raise ValueError("Unexpected origin repository")
    info = json.loads(run(["gh", "pr", "view", pr, "--repo", REPO, "--json",
                           "headRefOid,headRefName,baseRefName,baseRefOid,state,isCrossRepository,isDraft,mergeCommit"], root))
    if (info["headRefOid"] != head or info["baseRefName"] != "main"
            or (info["state"] == "OPEN" and info["baseRefOid"] != base)
            or not re.fullmatch(r"owner/ibo-(?:chat-[1-9][0-9]*|[0-9a-f]{32})", info["headRefName"])
            or info["state"] not in {"OPEN", "MERGED"} or info["isCrossRepository"] or info["isDraft"]):
        raise ValueError("PR identity changed")
    runs = json.loads(run(["gh", "api", "--method", "GET", "repos/" + REPO + "/actions/runs",
                           "-f", "head_sha=" + head, "-f", "event=pull_request",
                           "-f", "per_page=100"], root))
    proposal = (int(pr.rsplit("/", 1)[1]), info["headRefName"], base)
    blocker = pr_checks_blocker(root, head, runs, proposal=proposal)
    if blocker is not None:
        return {"status": "CHECKS_NOT_PASSED", "pr": pr, "reason": blocker}
    if info["state"] == "MERGED":
        return verify_finished_proposal(root, pr, head, base, (info.get("mergeCommit") or {}).get("oid"))
    run(["git", "fetch", "--no-tags", "origin", "refs/heads/" + info["headRefName"]], root)
    if (run(["git", "rev-parse", "FETCH_HEAD"], root) != head
            or run(["git", "show", "-s", "--format=%P", head], root) != base):
        raise ValueError("Proposal must be one commit on the reviewed base")
    changed = run(["git", "diff", "--no-renames", "--name-only", base, head], root).splitlines()
    if not allowed_paths(changed) or not {PLAYLIST_PATH, "v2/ibo_authorized_change.json",
                                          PARTS_PATH + "/manifest.json"}.issubset(changed):
        raise ValueError("Unexpected proposal inventory")
    if main_sha(root) != base:
        raise ValueError("Main changed; review proposal against new baseline")
    # Re-check the exact base release even when resuming a prepared PR.
    from v2.package4_owner_metadata import require_owner_publication_release
    from v2.package3_common_engine import unique_checkpoint_keys
    state = json.loads(run(["git", "show", base + ":v2/tasks/state.json"], root),
                       object_pairs_hook=unique_checkpoint_keys)
    from v2.owner_exact_quarantine_release import KEY, release_for
    scoped=None
    if KEY in state and info["headRefName"].startswith("owner/ibo-chat-"):
        receipt=json.loads(run(["git","show",head+":v2/ibo_authorized_change.json"],root),object_pairs_hook=unique_checkpoint_keys)
        scoped=release_for(state,receipt.get("command"))
    if scoped is None:
        from v2.owner_chat_move import policy_enabled,expected_from_base
        try:
            require_owner_publication_release(state)
        except ValueError:
            if not policy_enabled(state) or not info["headRefName"].startswith("owner/ibo-chat-"):
                raise
            expected=expected_from_base(root,base,info["headRefName"])
            if set(changed)!=set(expected):
                raise ValueError("Reusable OWNER scope differs")
            for path,data in expected.items():
                if subprocess.check_output(["git","show",head+":"+path],cwd=root,timeout=20)!=data:
                    raise ValueError("Reusable OWNER payload differs")
    else:
        if set(changed)!=set(scoped["changed_file_sha256"]):
            raise ValueError("One-shot OWNER scope differs")
        for path,digest in scoped["changed_file_sha256"].items():
            data=subprocess.run(["git","show",head+":"+path],cwd=root,check=True,stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE,timeout=120).stdout
            if checksum(data)!=digest:
                raise ValueError("One-shot OWNER payload differs")
    run(["gh", "pr", "merge", pr, "--repo", REPO, "--merge",
         "--match-head-commit", head], root)
    state = json.loads(run(["gh", "pr", "view", pr, "--repo", REPO,
                            "--json", "state,mergeCommit"], root))
    commit = (state.get("mergeCommit") or {}).get("oid")
    if state["state"] == "MERGED":
        return verify_finished_proposal(root, pr, head, base, commit)
    return {"status": "NOT_MERGED", "pr": pr, "merge_commit": commit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--request", help="JSON command file or - to read one command from stdin")
    mode.add_argument("--resume-pr", help="Exact existing OWNER PR URL; no new proposal")
    parser.add_argument("--expected-head", help="Exact previously reviewed proposal commit")
    parser.add_argument("--expected-base", help="Exact previously reviewed base commit")
    parser.add_argument("--submit", action="store_true", help="push one isolated proposal and open one PR")
    parser.add_argument("--publish", action="store_true",
                        help="also wait for PR checks in this foreground process and merge if safe")
    args = parser.parse_args()
    if args.resume_pr:
        if args.submit or args.publish or not args.expected_head or not args.expected_base:
            parser.error("--resume-pr requires both exact revisions and no new submission")
        final = finish_proposal(ROOT, args.resume_pr, args.expected_head, args.expected_base)
        print(json.dumps(final, ensure_ascii=False, indent=2), flush=True)
        return 0 if final["status"] == "MERGED" else 2
    if args.expected_head or args.expected_base:
        parser.error("Expected revisions are only for --resume-pr")
    if args.publish and not args.submit:
        parser.error("--publish requires --submit")
    if args.request == "-":
        request = json.load(sys.stdin)
    else:
        request = json.loads(Path(args.request).read_text(encoding="utf-8"))
    result = make_proposal(ROOT, request, submit=args.submit)
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)
    if args.publish and result["status"] == "PR_OPEN":
        run(["gh", "pr", "checks", result["pr"], "--repo", REPO, "--watch", "--fail-fast"],
            ROOT, capture=False)
        final = finish_proposal(ROOT, result["pr"], result["head"], result["base"])
        print(json.dumps(final, ensure_ascii=False, indent=2), flush=True)
        return 0 if final["status"] == "MERGED" else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
