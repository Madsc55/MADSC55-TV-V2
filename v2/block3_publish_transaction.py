"""Connector-driven publication transaction; no direct main write or CI bypass."""
from v2.block3_publication import prepare_publication
from v2.block3_live_connections import merge_eligible
from v2.playlist_parts_manager import checksum
from v2.package_a_transaction import authenticated_blocks

def publish(raw, candidates, expected_sha, output, connector, *, deleted, dedup, secret, backup_raw=None):
    """Connector must implement revision-bound proposal creation and PR opening.
    The authenticated owner connector, not a workflow token, owns publication.
    """
    if checksum(raw)!=expected_sha:
        raise ValueError("Stale source")
    blocked = authenticated_blocks(deleted, dedup, secret)
    if not isinstance(backup_raw,bytes):
        raise ValueError("Independent YEDEKLER inventory required")
    from v2.discover import parse_inventory
    parse_inventory(backup_raw.decode("utf-8-sig"))
    from v2.package6_setup_security import guarded_inventory_candidates
    candidates=guarded_inventory_candidates(candidates,raw,backup_raw,deleted=deleted,dedup=dedup,secret=secret)
    report=prepare_publication(raw,candidates,blocked,expected_sha,output,backup_raw=backup_raw)
    if not report["added"]:
        return {"status":"NO_CHANGE","added":0}
    proposal=connector.open_proposal(output,expected_sha)
    if proposal.get("base")!="main" or not proposal.get("head_sha") or not proposal.get("number"):
        raise ValueError("Unbound proposal")
    return {"status":"PR_OPEN","number":proposal["number"],"head_sha":proposal["head_sha"],"added":report["added"]}

def finish(connector, number, expected_head):
    pr=connector.get_pr(number)
    runs=connector.get_runs(expected_head)
    if pr.get("number")!=number or pr.get("base")!="main" or not merge_eligible(pr,runs,expected_head):
        return {"status":"WAITING_FOR_GATES"}
    result=connector.merge(number,expected_head)
    if result.get("merged") is not True:
        raise ValueError("Merge not confirmed")
    return {"status":"MERGED","sha":result["sha"]}
