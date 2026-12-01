"""Prepare owner-authorized metadata proposals without touching production."""
import re
from v2.stage1_metadata_refresh import metadata_patch, digest, playlist_rows
from v2.playlist_parts_manager import split_records
from v2.channel_command_engine import parts_for
from v2.group3_locked_reconcile import reconcile_artifact
from v2.block3_publish_transaction import finish

def prepare(raw, proposals, expected_sha, archive, *, authorized=False):
    if authorized is not True or digest(raw)!=expected_sha:
        raise ValueError("Owner authorization and current revision required")
    locked=reconcile_artifact(raw,archive)
    patch=metadata_patch(raw,proposals)
    header,records=split_records(raw)
    rows=playlist_rows(raw)
    for op in patch["operations"]:
        i=op["position"]-1
        group=rows[i].get("group","").upper()
        if "ARŞİV" in group or "ARSIV" in group or "YEDEKLER" in group:
            raise ValueError("Protected archive scope")
        block=records[i]
        head,sep,rest=block.partition(b"\n")
        if not sep:
            raise ValueError("Missing record body")
        for tag,field in op["fields"].items():
            if tag!="tvg-id":
                raise ValueError("Only missing tvg-id in this transaction")
            pattern=rb'(?<![\w-])'+tag.encode()+rb'=""'
            val=field["new"].encode("utf-8")
            head,n=re.subn(pattern,lambda _:tag.encode()+b'="'+val+b'"',head)
            if n!=1:
                raise ValueError("Expected one explicit empty tvg-id")
        records[i]=head+sep+rest
    result=header+b"".join(records)
    parts,manifest=parts_for(result,expected_sha)
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=result:
        raise ValueError("Parts mismatch")
    if len(split_records(result)[1])!=len(rows):
        raise ValueError("Record count changed")
    return {"playlist":result,"parts":parts,"manifest":manifest,"patch":patch,
            "locked_reconciliation":locked,"base_sha256":expected_sha,
            "result_sha256":digest(result),"published":False}

def open_review(connector, proposal, expected_base):
    """Use only the authorized connector; never write main or grant a token."""
    if proposal["base_sha256"]!=expected_base:
        raise ValueError("Stale proposal")
    if proposal["base_sha256"]==proposal["result_sha256"]:
        return {"status":"NO_CHANGE"}
    pr=connector.open_metadata_proposal(proposal,expected_base)
    if pr.get("base")!="main" or not pr.get("head_sha") or not pr.get("number"):
        raise ValueError("Unbound proposal")
    return {"status":"PR_OPEN","number":pr["number"],"head_sha":pr["head_sha"]}

def finish_review(connector,number,expected_head):
    return finish(connector,number,expected_head)


def live_evidence(raw, metadata_dir, archive):
    """Audit actual reviewed metadata and historical data; never assert publication."""
    import json
    from pathlib import Path
    from v2.current_playlist_checkpoint import verify
    verify(raw)
    root=Path(metadata_dir)
    report=json.loads((root/"metadata-report.json").read_text())
    proposals=json.loads((root/"verified-metadata-proposals.json").read_text())
    candidates=json.loads((root/"tvg-id-candidates.json").read_text())
    revision=digest(raw)
    if any(x.get("playlist_sha256")!=revision for x in (report,proposals,candidates)):
        raise ValueError("Stale metadata evidence")
    locked=reconcile_artifact(raw,archive)
    verified=[p for p in proposals["proposals"] if p.get("changes",{}).get("tvg_id")]
    prepared=prepare(raw,verified,revision,archive,authorized=True)
    total=len(candidates["candidates"])
    return {"playlist_sha256":revision,"tvg_id_candidates":total,
            "verified_tvg_id_records":len(verified),
            "metadata_proposal_operations":len(prepared["patch"]["operations"]),
            "proposal_result_sha256":prepared["result_sha256"],
            "guide_programmes":report["programmes"],"locked_reconciliation":locked,
            "playlist_modified":False,"published":False,"publication_pr_merged":False,
            "production_accepted":False}
