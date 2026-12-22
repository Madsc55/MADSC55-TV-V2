"""Manual isolated staging only. Audit observations are not identity receipts."""
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import tempfile
from v2.active_target_tv_audit import require_manual
from v2.playlist_parts_manager import ROOT,PLAYLIST,checksum
from v2.repair_solution_b import execute
from v2.package_a_transaction import authenticated_blocks,mandatory_category_blocks
from v2.package4_owner_metadata import pinned_logo_reader

REQUEST="v2/tasks/CONTROLLED_TURKISH_REPAIR_REQUEST.json"

def authenticator(secret):
    if not isinstance(secret,bytes) or len(secret)<32:
        raise ValueError("Independent receipt signing key required")
    def verify(row):
        if not isinstance(row,dict) or not isinstance(row.get("signature"),str):
            return False
        payload=json.dumps({k:v for k,v in row.items() if k!="signature"},sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
        return hmac.compare_digest(hmac.new(secret,payload,hashlib.sha256).hexdigest(),row["signature"])
    return verify

def validate_request(request,raw):
    if request!={"confirmation":"STAGE_CONTROLLED_TURKISH_REPAIR","playlist_sha256":checksum(raw),"audit_run_id":48386639090}:
        raise ValueError("Exact current revision request required")

def run(raw,state,env,request,bundle,*,authenticate,blocked,logo_registry,staging,read_logo=pinned_logo_reader,backup_raw=None):
    require_manual(env,state)
    validate_request(request,raw)
    if not authenticate(bundle) or bundle.get("playlist_sha256")!=checksum(raw) or bundle.get("audit_run_id")!=request["audit_run_id"]:
        raise ValueError("Missing authenticated current repair bundle")
    return execute(raw,state,env,bundle,blocked=blocked,authenticate=authenticate,logo_registry=logo_registry,read_logo=read_logo,staging=staging,backup_raw=backup_raw)

def main():
    env=os.environ
    state=json.loads((ROOT/"v2/tasks/state.json").read_text())
    require_manual(env,state)
    raw=PLAYLIST.read_bytes()
    path=ROOT/REQUEST
    if path.is_symlink() or path.stat().st_size>4096:
        raise ValueError("Invalid request")
    request=json.loads(path.read_text())
    validate_request(request,raw)
    temp=Path(env["RUNNER_TEMP"]).resolve()
    if not temp.is_dir() or temp==ROOT or ROOT in temp.parents:
        raise ValueError("External runner temp required")
    from v2.controlled_repair_audit_link import load_audits,validate_operations
    audit=load_audits(raw,(temp/"audit2"/"existing-turkish-repair-plan.json").read_bytes(),(temp/"audit3"/"existing-turkish-repair-plan.json").read_bytes())
    receipt={"status":"BLOCKED_MISSING_AUTHENTICATED_EVIDENCE","operations":0,"publication_authorized":False}
    receipt["audit_records"]=len(audit[1])
    needed=("V2_CONTROLLED_REPAIR_BUNDLE_B64","V2_CONTROLLED_REPAIR_SIGNING_KEY_B64","V2_ARCHIVE_PASSPHRASE")
    if all(env.get(k) for k in needed):
        from v2.package8_repository_inputs import sealed_runtime_inputs
        env, deleted, dedup, decisions = sealed_runtime_inputs(ROOT, env)
        # Exact historical inventory supplied through a private runner input.
        locked=base64.b64decode(env.get("V2_CONTROLLED_REPAIR_LOCKED_INVENTORY_B64",""),validate=True)
        blocked=authenticated_blocks(deleted,dedup,env["V2_ARCHIVE_PASSPHRASE"])|mandatory_category_blocks(locked)|set(decisions)
        bundle=json.loads(base64.b64decode(env[needed[0]],validate=True))
        auth=authenticator(base64.b64decode(env[needed[1]],validate=True))
        if not auth(bundle):
            raise ValueError("Invalid signed repair bundle")
        validate_operations(bundle,audit)
        with tempfile.TemporaryDirectory(dir=temp) as staging:
            receipt=run(raw,state,env,request,bundle,authenticate=auth,blocked=blocked,logo_registry=(ROOT/"v2/approved_logo_sources.json").read_bytes(),staging=staging,backup_raw=(ROOT/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes())
            receipt["status"]="ISOLATED_CANDIDATE_VALIDATED"
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed")
    with (temp/"controlled-repair-receipt.json").open("x") as f:
        json.dump(receipt,f)
if __name__=="__main__":
    main()
