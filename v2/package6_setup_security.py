"""Read-only setup acceptance and recovery guard for the 89-item OWNER plan.

A passing fixture suite is not evidence of live source, S3, or device acceptance.
No network probes, scheduler changes or playlist publication are performed here.
"""
import json
import re
from pathlib import Path
from v2.playlist_parts_manager import PLAYLIST, checksum, verified_parts, MAX_BYTES
from v2.secure_archive import atomic_write, encrypt, decrypt
from v2.shared_url_identity import normalized_url, url_hashes
from v2.package_a_transaction import authenticated_blocks

REQUIRED_CHECKS = {
    "Offline CI",
    "V2 Main Production Security Gate",
    "Package A source setup receipts",
}
SHA = re.compile(r"[a-f0-9]{64}")


def exact_head_checks(head, runs):
    if not isinstance(head, str) or not re.fullmatch(r"[a-f0-9]{40}", head):
        raise ValueError("Invalid commit identity")
    selected = {}
    events = set()
    if not isinstance(runs, (list, tuple)):
        raise ValueError("Exact-head workflow inventory required")
    for run in runs:
        if not isinstance(run, dict):
            raise ValueError("Malformed workflow record")
        name = run.get("name")
        if name not in REQUIRED_CHECKS or run.get("head_sha") != head:
            continue
        event = run.get("event")
        if event not in (None, "pull_request", "push"):
            return False
        events.add(event)
        if len(events) != 1:
            return False
        order = (run.get("run_number", 0), run.get("run_attempt", 0), run.get("id", 0))
        if any(type(n) is not int or n < 0 for n in order):
            raise ValueError("Malformed workflow order")
        if name in selected and order == selected[name][0] and run != selected[name][1]:
            raise ValueError("Conflicting workflow result")
        if name not in selected or order > selected[name][0]:
            selected[name] = (order, run)
    return set(selected) == REQUIRED_CHECKS and all(
        r.get("status") == "completed" and r.get("conclusion") == "success"
        for _, r in selected.values())



def exact_head_job_checks(head, runs, read_jobs):
    """Require the named jobs as well as successful latest exact-head workflows."""
    if not exact_head_checks(head, runs):
        return False
    expected = {
        "Offline CI": "offline-tests",
        "V2 Main Production Security Gate": "Verify suspended publishers, no cron and immutable IBO",
        "Package A source setup receipts": "offline-contract",
    }
    for workflow, job_name in expected.items():
        current = max((r for r in runs if r.get("head_sha")==head and r.get("name")==workflow),
                      key=lambda r:(r.get("run_number",0),r.get("run_attempt",0),r.get("id",0)))
        ident=current.get("id")
        if type(ident) is not int or ident<=0:
            return False
        jobs=read_jobs(ident)
        if not isinstance(jobs,(tuple,list)) or any(not isinstance(j,dict) for j in jobs):
            return False
        matches=[j for j in jobs if j.get("name")==job_name]
        if len(matches)!=1:
            return False
        job=matches[0]
        if type(job.get("run_id")) is not int or type(job.get("run_attempt")) is not int or job["run_attempt"] < 1:
            return False
        if job.get("status")!="completed" or job.get("conclusion")!="success" or job.get("run_id")!=ident:
            return False
        if job.get("head_sha")!=head or job.get("run_attempt")!=current.get("run_attempt",1):
            return False
    return True


def playlist_integrity(root, *, expected_parts=22):
    root = Path(root)
    playlist = root / PLAYLIST.name
    parts = root / "v2/playlists/parts"
    if any(p.is_symlink() for p in (playlist, *playlist.parents, parts, *parts.parents, parts / "manifest.json", *parts.glob("*.m3u"))):
        raise ValueError("Symlinked playlist input")
    from v2.secure_archive import _read_regular_bounded
    receipt_path = root / "v2/ibo_authorized_change.json"
    if any(p.is_symlink() for p in (receipt_path, *receipt_path.parents)):
        raise ValueError("Symlinked authorization receipt")
    raw = _read_regular_bounded(playlist, 64*1024*1024)
    restored, manifest = verified_parts(parts)
    if (type(expected_parts) is not int or expected_parts != 22 or restored != raw
            or [e["file"] for e in manifest["entries"]] != [f"{i:04d}.m3u" for i in range(22)]):
        raise ValueError("Canonical playlist/parts mismatch")
    if any((parts / e["file"]).stat().st_size > MAX_BYTES for e in manifest["entries"]):
        raise ValueError("Oversized playlist part")
    from v2.setup_scope_guard import _unique
    from v2.discover import parse_exclusion_inventory
    if len(parse_exclusion_inventory(raw.decode("utf-8-sig"))) != manifest["total_records"]:
        raise ValueError("Malformed canonical channel record")
    receipt = json.loads(_read_regular_bounded(receipt_path, 2*1024*1024),object_pairs_hook=_unique)
    if (not isinstance(receipt, dict) or receipt.get("result_sha256") != checksum(raw)
            or not isinstance(receipt.get("base_sha256"), str) or not SHA.fullmatch(receipt["base_sha256"])
            or manifest.get("source_sha256") not in (receipt["base_sha256"], receipt["result_sha256"])):
        raise ValueError("Authorization receipt not bound to playlist")
    return {"playlist_sha256": checksum(raw), "records": manifest["total_records"],
            "parts": len(manifest["entries"]), "playlist_modified": False}


def guarded_candidates(rows, existing_urls, *, deleted, dedup, secret):
    """Common last-mile exclusion; no row can grant itself publication authority."""
    from v2.block3_turkic_admission import verified, consistent_claims
    blocked = authenticated_blocks(deleted, dedup, secret)
    known = {normalized_url(url) for url in existing_urls}
    accepted = []
    for row in consistent_claims(rows, blocked):
        identity = normalized_url(row.get("url"))
        if identity is None or identity in known or url_hashes(row["url"]) & blocked:
            continue
        if not verified(row, blocked):
            continue
        known.add(identity)
        accepted.append(row)
    return accepted


def save_recovery(raw, destination, secret, expected_sha):
    from v2.secure_archive import MAX_INPUT
    if not isinstance(raw,bytes) or not 0<len(raw)<=MAX_INPUT or not isinstance(expected_sha,str) or not SHA.fullmatch(expected_sha) or checksum(raw) != expected_sha:
        raise ValueError("Stale or invalid recovery source")
    path = Path(destination)
    if path.name != "setup-recovery.enc" or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Unsafe recovery path")
    blob = encrypt(raw, secret)
    if decrypt(blob, secret) != raw:
        raise ValueError("Recovery roundtrip mismatch before write")
    atomic_write(path, blob)
    from v2.secure_archive import _read_regular_bounded
    confirmed=_read_regular_bounded(path,MAX_INPUT+128)
    if confirmed!=blob or decrypt(confirmed, secret) != raw:
        raise ValueError("Recovery roundtrip mismatch")
    return {"source_sha256": expected_sha, "recovery_sha256": checksum(confirmed)}


def recover_to_isolated_file(source, destination, secret, receipt):
    source, destination = Path(source), Path(destination)
    if source.name != "setup-recovery.enc" or destination.name != "setup-recovered.m3u8":
        raise ValueError("Only dedicated isolated recovery paths allowed")
    if not isinstance(receipt,dict) or any(not isinstance(receipt.get(k),str) or not SHA.fullmatch(receipt[k]) for k in ("source_sha256","recovery_sha256")):
        raise ValueError("Invalid recovery receipt")
    if destination.exists():
        raise FileExistsError("Recovery destination already exists")
    if any(p.is_symlink() for p in (source, destination, *source.parents, *destination.parents)):
        raise ValueError("Symlinked recovery path")
    from v2.secure_archive import _read_regular_bounded, MAX_INPUT
    blob = _read_regular_bounded(source, MAX_INPUT + 128)
    if checksum(blob) != receipt["recovery_sha256"]:
        raise ValueError("Recovery ciphertext mismatch")
    raw = decrypt(blob, secret)
    if checksum(raw) != receipt["source_sha256"]:
        raise ValueError("Recovery source mismatch")
    # Atomic creation deliberately preserves FileExistsError on collision.
    atomic_write(destination, raw)
    if _read_regular_bounded(destination,MAX_INPUT) != raw:
        raise ValueError("Recovery readback mismatch")
    return {"restored_sha256": checksum(raw), "live_playlist_modified": False}


def review_setup(state):
    plan = state["owner_system_first_plan_20261208"]
    rows = plan["items"]
    if any(type(r.get("id")) is not int for r in rows) or sorted(r["id"] for r in rows) != list(range(1, 90)):
        raise ValueError("Incomplete or duplicate task ledger")
    if any(plan.get(k) is not False for k in ("channel_search_enabled", "channel_transfer_enabled",
                                            "section2_enabled", "scheduler_enabled")):
        raise ValueError("Setup scope unlocked")
    if (plan.get("epg_cancelled") is not True or plan.get("hourly_scan_cancelled") is not True
            or plan.get("repair_publication_enabled") is not False):
        raise ValueError("Cancelled or held features reopened")
    if any(r["status"] != "locked" for r in rows if r["id"] > 62):
        raise ValueError("Section 2 task unlocked")
    inactive = {37:"cancelled",49:"suspended",55:"excluded"}
    for row in rows:
        ident = row["id"]
        if ident in inactive and row.get("final_reconciliation",{}).get("category") != inactive[ident]:
            raise ValueError("OWNER scope classification changed")
        if ident == 37 and row["status"] != "cancelled":
            raise ValueError("Cancelled scheduler task reopened")
    open_ids = [r["id"] for r in rows if r["id"] <= 62 and r["id"] not in inactive and r["status"] != "completed"]
    return {"open_ids": open_ids, "inactive_ids": sorted(inactive), "setup_complete": not open_ids,
            "section2_enabled": False, "production_accepted": False}


def guarded_inventory_candidates(rows,raw,backup_raw,*,deleted,dedup,secret):
    """Both production inventories and both archives must be readable before admission."""
    from v2.discover import parse_inventory, parse_exclusion_inventory
    if not isinstance(raw,bytes) or not isinstance(backup_raw,bytes):
        raise ValueError("Both independent inventories required")
    main=parse_exclusion_inventory(raw.decode("utf-8-sig"))
    backup=parse_exclusion_inventory(backup_raw.decode("utf-8-sig"))
    return guarded_candidates(rows,[r["url"] for r in main+backup],deleted=deleted,dedup=dedup,secret=secret)

def merged_setup_readback(root,*,head,runs,expected_playlist_sha,expected_parts=22,read_jobs=None):
    """Read-only exact revision acceptance; never treats fixtures as live acceptance."""
    if not exact_head_checks(head,runs) or any(
            row.get("event") != "push" for row in runs
            if row.get("head_sha") == head and row.get("name") in REQUIRED_CHECKS):
        raise ValueError("Three successful MAIN push workflows required")
    import subprocess
    actual=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,timeout=10).decode().strip()
    if actual!=head:
        raise ValueError("Checkout revision mismatch")
    protected = [PLAYLIST.name, "v2/playlists/parts", "v2/ibo_authorized_change.json",
                 "v2/tasks/state.json", "DEVAM_NOTU.md", "v2/tasks/REMAINING_EXECUTION_ORDER.md"]
    for flags in ([], ["--cached"]):
        subprocess.run(["git", "diff", "--quiet", "--no-ext-diff", *flags, head, "--", *protected],
                       cwd=root, check=True, timeout=30)
    selected = [r for r in runs if r.get("head_sha") == head and r.get("name") in REQUIRED_CHECKS]
    if (not callable(read_jobs)
            or any(r.get("head_branch") != "main" or any(
                type(r.get(key)) is not int or r[key] <= 0 for key in ("run_attempt", "run_number", "id"))
                   for r in selected)
            or len({r["id"] for r in selected}) != len(selected)
            or not exact_head_job_checks(head, selected, read_jobs)):
        raise ValueError("Incomplete MAIN job evidence")
    result=playlist_integrity(root,expected_parts=expected_parts)
    if result["playlist_sha256"]!=expected_playlist_sha:
        raise ValueError("Unexpected canonical playlist change")
    state=json.loads((Path(root)/"v2/tasks/state.json").read_text())
    scope=review_setup(state)
    from v2.setup_checkpoint import setup_evidence
    checkpoint = setup_evidence(
        state, (Path(root)/"DEVAM_NOTU.md").read_text(encoding="utf-8"),
        (Path(root)/"v2/tasks/REMAINING_EXECUTION_ORDER.md").read_text(encoding="utf-8"),
        result["playlist_sha256"])
    if (not checkpoint["playlist_matches_checkpoint"]
            or result["records"] != state["setup_main_checkpoint"]["records"]):
        raise ValueError("Setup checkpoint inventory differs from MAIN")
    return dict(result,head_sha=head,scope=scope,setup_checkpoint=checkpoint,live_acceptance=False)

def review_closure_evidence(state,evidence):
    """Do not close tasks merely because their implementation PR passed CI."""
    scope=review_setup(state)
    if not isinstance(evidence,dict):
        raise ValueError("Task evidence mapping required")
    missing=[]
    for row in state["owner_system_first_plan_20261208"]["items"]:
        if row["id"]>62 or row["id"] in scope["inactive_ids"]:
            continue
        proof=evidence.get(str(row["id"]),{})
        if not isinstance(proof,dict) or proof.get("verified") is not True or not proof.get("refs") or proof.get("scope")!="TECHNICAL_ACCEPTANCE":
            missing.append(row["id"])
    return dict(scope,missing_evidence=missing,closure_allowed=not missing and not scope["open_ids"])


def verify_setup_inventory(root,*,deleted,dedup,secret):
    from v2.discover import parse_inventory
    from v2.secure_archive import _read_regular_bounded
    root=Path(root)
    report=playlist_integrity(root)
    main=_read_regular_bounded(root/PLAYLIST.name,64*1024*1024)
    backup=_read_regular_bounded(root/"YEDEKLER_PLAYLISTESI.m3u8",64*1024*1024)
    if checksum(main)!=report["playlist_sha256"]:
        raise ValueError("Inventory changed during readback")
    parse_inventory(main.decode("utf-8-sig"))
    _,rows=parse_inventory(backup.decode("utf-8-sig"))
    blocked=authenticated_blocks(deleted,dedup,secret)
    return dict(report,backup_sha256=checksum(backup),backup_records=len(rows),
                deleted_sha256=checksum(deleted),dedup_sha256=checksum(dedup),excluded_hashes=len(blocked))


def verify_item_evidence(state, evidence, *, read_artifact, read_runs):
    """Check individual evidence bytes and exact-head CI, without creating closure claims."""
    import hashlib
    scope=review_setup(state)
    results={}
    for item in range(1,63):
        row=evidence.get(str(item),{})
        status="MISSING"
        if isinstance(row,dict) and row.get("scope")=="TECHNICAL_ACCEPTANCE":
            head=row.get("head_sha")
            refs=row.get("artifacts")
            if isinstance(head,str) and re.fullmatch(r"[a-f0-9]{40}",head) and isinstance(refs,list) and refs:
                if exact_head_checks(head,read_runs(head)):
                    status="EVIDENCE_BYTES_VERIFIED"
                    for ref in refs:
                        if not isinstance(ref,dict) or not isinstance(ref.get("sha256"),str) or not SHA.fullmatch(ref["sha256"]) or not isinstance(ref.get("ref"),str) or not ref["ref"]:
                            status="INVALID_EVIDENCE"
                            break
                        data=read_artifact(ref["ref"])
                        if not isinstance(data,bytes) or not 0<len(data)<=64*1024*1024 or hashlib.sha256(data).hexdigest()!=ref["sha256"]:
                            status="INVALID_EVIDENCE"
                            break
        results[str(item)]=status
    return {"items":results,"verified_bytes_count":sum(v=="EVIDENCE_BYTES_VERIFIED" for v in results.values()),
            "open_ids":scope["open_ids"],"technical_closure":False,"requires_independent_semantic_review":True}


PACKAGE4_EXTERNAL = {38:"physical OWNER command",44:"external publisher logo evidence",
                    46:"authenticated production archive",47:"authenticated production archive",
                    48:"private vault key",50:"authenticated decision ledger",
                    51:"independent production restore",52:"physical IBO device",
                    53:"physical IBO device",54:"physical IBO device"}
PACKAGE4_INACTIVE = {49:"suspended",55:"excluded"}

def reconcile_package4_ledgers(state, continuation, order):
    """Compare explicit per-item evidence classifications without asserting closure."""
    scope=review_setup(state)
    record=state["package4_offline_reconciliation_20261210"]
    rows=record["items"]
    expected={str(i) for i in range(38,63)}
    if not isinstance(rows,dict) or set(rows)!=expected:
        raise ValueError("Incomplete package 4 inventory")
    for ident,row in rows.items():
        i=int(ident)
        category=PACKAGE4_INACTIVE.get(i,"external_pending" if i in PACKAGE4_EXTERNAL else "repo_review_pending")
        if row.get("category")!=category or row.get("accepted") is not False:
            raise ValueError("Unsubstantiated package 4 acceptance")
        if i in PACKAGE4_EXTERNAL and row.get("dependency")!=PACKAGE4_EXTERNAL[i]:
            raise ValueError("External dependency mismatch")
    marker="PACKAGE4-20261210: "+",".join(str(i)+"="+rows[str(i)]["category"] for i in range(38,63))
    for ledger in (continuation,order):
        if not isinstance(ledger,str) or ledger.splitlines().count(marker)!=1:
            raise ValueError("Package 4 ledger mismatch")
    return {"items":len(rows),"external_pending":sorted(PACKAGE4_EXTERNAL),
            "inactive":sorted(PACKAGE4_INACTIVE),"setup_complete":scope["setup_complete"],
            "production_accepted":False}
