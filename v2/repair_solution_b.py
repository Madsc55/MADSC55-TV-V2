"""Controlled repair preparation; writes only to isolated private staging.
No canonical playlist publication, discovery, scheduled execution or archive edits.
"""
import os
from pathlib import Path
from collections import Counter
from v2.active_target_tv_audit import ACTIVE,BACKUP,require_manual
from v2.playlist_parts_manager import ROOT,checksum,split_records,category
from v2.channel_command_engine import key,record_url,_validate_url_occurrence
from v2.discover import entries,excluded_claim
from v2.owner_metadata_filter import excluded_record
from v2.mpts_program_evidence import record_program
from v2.shared_url_identity import normalized_url,url_hashes
from v2.repair_solution_a import url_proposal,verify_replacement,terminal_classification
from v2.approved_logo_fill import approved_entries,blank_logo_record
from v2.package4_owner_metadata import verify_logo_image

def eligible(record):
    if key(category(record)) not in ACTIVE|{BACKUP} or excluded_record(record) or record_program(record) is not None:
        return None
    rows=list(entries(record.decode("utf-8")))
    if len(rows)!=1 or excluded_claim(rows[0]) or rows[0].get("country","TR").upper()!="TR":
        return None
    return rows[0]

def execute(raw,state,env,request,*,blocked,authenticate,logo_registry,read_logo,staging,probe=None,backup_raw=None):
    require_manual(env,state)
    plan=state["owner_system_first_plan_20261208"]
    if (env.get("GITHUB_EVENT_NAME"),env.get("GITHUB_REF")) not in {("workflow_dispatch","refs/heads/main"),("push","refs/heads/owner/active-audit-request")} or plan.get("repair_publication_enabled") is not False or plan.get("existing_turkish_repair_enabled") is not True:
        raise ValueError("Explicit isolated OWNER repair required")
    if blocked is None or request.get("playlist_sha256")!=checksum(raw) or not authenticate(request):
        raise ValueError("Authenticated revision-bound request required")
    header,records=split_records(raw)
    operations=request.get("operations")
    if not isinstance(operations,list) or not 1<=len(operations)<=500:
        raise ValueError("Invalid batch")
    # Keep all out-of-scope occurrences and URLs immutable, even shared ones.
    scope=[eligible(r) for r in records]
    urls=[normalized_url(record_url(r)) for r in records]
    counts=Counter(urls)
    registry=approved_entries(logo_registry)
    changes={}
    replacement_identities=set()
    for op in operations:
        pos=op["position"]
        if type(pos) is not int or not 1<=pos<=len(records) or pos in changes:
            raise ValueError("Invalid or repeated position")
        i=pos-1
        rec=records[i]
        row=scope[i]
        ev=op.get("evidence",{})
        if not row or checksum(rec)!=op.get("record_sha256") or not urls[i] or url_hashes(row["url"])&blocked:
            raise ValueError("Protected occurrence")
        if not authenticate(ev) or ev.get("playlist_sha256")!=checksum(raw) or ev.get("record_sha256")!=checksum(rec) or ev.get("multiprogram") is not False or ev.get("origin")!="TR":
            raise ValueError("Independent non-MPTS evidence required")
        kind=op["operation"]
        if kind=="dedup":
            keep=op["keep_position"]
            if type(keep) is not int or not 1<=keep<=len(records) or keep==pos or not scope[keep-1] or records[keep-1]!=rec:
                raise ValueError("Only byte-identical same-category duplicates")
            if ev.get("identity_verified") is not True or ev.get("decoded_video") is not True or ev.get("decoded_audio") is not True:
                raise ValueError("Unverified duplicate")
            changes[pos]=None
        elif kind=="replace":
            if counts[urls[i]]!=1 or key(category(rec)) not in ACTIVE or ev.get("old_sample_status") not in {"NOT_WORKING_IN_SAMPLES","INTERMITTENT"}:
                raise ValueError("Protected or healthy original")
            backup=op["backup_position"]
            if type(backup) is not int or not 1<=backup<=len(records) or not scope[backup-1] or key(category(records[backup-1]))!=BACKUP:
                raise ValueError("Existing eligible backup required")
            new=scope[backup-1]["url"]
            if url_proposal(new)!=new or urls[backup-1]==urls[i] or counts[urls[backup-1]]!=1:
                raise ValueError("Ambiguous alternative")
            verify_replacement(row["name"],row["tvg_id"],new,ev,blocked=blocked,trusted_receipt=authenticate)
            if probe is None:
                from v2.repair_live_review import review_existing
                probe=review_existing
            observed=probe(new,blocked,evidence=ev,authenticate=authenticate)
            if observed["classification"]!="WORKING" or observed.get("multiprogram") is not False:
                raise ValueError("Fresh alternative AV evidence required")
            # Replace only the exact stream line, preserving every other byte.
            old=row["url"].encode()
            lines=rec.splitlines(keepends=True)
            indices=[j for j,line in enumerate(lines) if line.rstrip(b"\r\n")==old]
            if len(indices)!=1:
                raise ValueError("Ambiguous URL line")
            j=indices[0]
            lines[j]=new.encode()+lines[j][len(old):]
            changes[pos]=b"".join(lines)
        elif kind=="owner_url":
            # A signed exact OWNER command, not the public chat payload, supplies
            # this operation. Retain all original identity and review protections.
            command=op.get("command")
            if not isinstance(command,dict) or command.get("expected_sha256")!=checksum(raw) or command.get("action")!="url":
                raise ValueError("Exact revision-bound URL command required")
            selected, original=_validate_url_occurrence(raw,command)
            if selected!=i or original!=rec or counts[urls[i]]!=1 or ev.get("old_sample_status") not in {"NOT_WORKING_IN_SAMPLES","INTERMITTENT"}:
                raise ValueError("Protected or healthy original")
            if backup_raw is None:
                raise ValueError("Verified independent backup inventory required")
            backup_urls={normalized_url(record_url(r)) for r in split_records(backup_raw)[1]}
            new=command["new_url"]
            identity=normalized_url(new)
            if None in backup_urls or identity==urls[i] or identity in backup_urls or identity in replacement_identities:
                raise ValueError("Duplicate or invalid replacement")
            verify_replacement(row["name"],row["tvg_id"],new,ev,blocked=blocked,trusted_receipt=authenticate)
            if probe is None:
                from v2.repair_live_review import review_existing
                probe=review_existing
            observed=probe(new,blocked,evidence=ev,authenticate=authenticate)
            if observed["classification"]!="WORKING" or observed.get("multiprogram") is not False:
                raise ValueError("Fresh alternative AV evidence required")
            lines=rec.splitlines(keepends=True)
            original_url=record_url(rec).encode()
            matches=[j for j,line in enumerate(lines) if line.rstrip(b"\r\n")==original_url]
            if len(matches)!=1:
                raise ValueError("Ambiguous URL line")
            j=matches[0]
            lines[j]=new.encode()+lines[j][len(original_url):]
            changes[pos]=b"".join(lines)
            replacement_identities.add(identity)
        elif kind=="logo":
            if counts[urls[i]]!=1 or ev.get("identity_verified") is not True:
                raise ValueError("Protected logo record")
            entry=registry.get(checksum(rec))
            if not entry:
                raise ValueError("No approved publisher logo")
            image=read_logo(entry["logo_url"],2_000_000,8)
            if checksum(image)!=entry["logo_sha256"]:
                raise ValueError("Logo digest mismatch")
            verify_logo_image(image)
            changes[pos]=blank_logo_record(rec,entry)
        else:
            raise ValueError("Unsupported operation")
    for op in operations:
        if op["operation"]=="dedup" and op["keep_position"] in changes:
            raise ValueError("Retained duplicate must remain unchanged")
    result=header+b"".join(changes.get(i,r) for i,r in enumerate(records,1) if changes.get(i,r) is not None)
    if split_records(result)[1]!=[changes.get(i,r) for i,r in enumerate(records,1) if changes.get(i,r) is not None]:
        raise ValueError("Record integrity failure")
    target=Path(staging).resolve()
    if not target.is_dir() or target==ROOT or ROOT in target.parents:
        raise ValueError("External private staging required")
    def write_private(name,data):
        fd=os.open(target/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    write_private("before.m3u",raw)
    if checksum((target/"before.m3u").read_bytes())!=checksum(raw):
        raise ValueError("Snapshot verification failed")
    write_private("candidate.m3u",result)
    return dict(snapshot_sha256=checksum(raw),candidate_sha256=checksum(result),operations=len(changes),publication_authorized=False)
