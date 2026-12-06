"""Read-only closeout: preserve unknown EPG and every historical alternative."""
import json
from collections import defaultdict
from v2.group3_locked_reconcile import load_pinned_plan,reconcile,sha
from v2.stage1_metadata_refresh import playlist_rows,active_metadata_group
from v2.playlist_parts_manager import split_records
from v2.secure_archive import encrypt,decrypt

def closeout(raw,candidates,proposals,archive,secret):
    revision=sha(raw)
    if any(x.get("playlist_sha256")!=revision for x in (candidates,proposals)):
        raise ValueError("Stale metadata")
    rows=playlist_rows(raw)
    verified={p["position"] for p in proposals["proposals"] if p.get("changes",{}).get("tvg_id")}
    marks=[]
    seen=set()
    for c in candidates["candidates"]:
        pos=c["position"]
        if type(pos) is not int or not 1<=pos<=len(rows) or pos in seen:
            raise ValueError("Invalid candidate position")
        seen.add(pos)
        row=rows[pos-1]
        if not active_metadata_group(row.get("group")) or row.get("tvg_id") or row["record_sha256"]!=c["record_sha256"] or sha(row["url"].encode())!=c["url_sha256"]:
            raise ValueError("Candidate identity mismatch")
        if pos not in verified:
            marks.append({"position":pos,"record_sha256":c["record_sha256"],
                          "status":"EPG_YOK_KORUNDU"})
    plan=load_pinned_plan(archive)
    counts=reconcile(raw,plan)
    by_url=defaultdict(list)
    for pos,block in enumerate(split_records(raw)[1],1):
        urls=[l.strip() for l in block.splitlines()[1:] if l.startswith((b"http://",b"https://"))]
        if len(urls)==1:
            by_url[sha(urls[0])].append({"position":pos,"record_sha256":sha(block)})
    multiple=[]
    missing=[]
    for item in plan["items"]:
        matches=by_url[item["url_sha256"]]
        if len(matches)>1:
            multiple.append({"historical_record_sha256":item["channel_sha256"],"matches":matches,
                             "status":"ALTERNATIVES_PRESERVED_AV_UNCONFIRMED"})
        elif not matches:
            missing.append({"historical_record_sha256":item["channel_sha256"],
                            "url_sha256":item["url_sha256"],"status":"MISSING_NOT_PROVEN_BROKEN",
                            "live_retry_authorized":False})
    if len(multiple)!=counts["multiple"] or len(missing)!=counts["missing"]:
        raise ValueError("Reconciliation mismatch")
    payload=json.dumps({"archive_namespace":"DELETED_BROKEN_ARCHIVE",
        "record_kind":"historical_missing_reference_only","playlist_sha256":revision,
        "plan_sha256":plan["plan_sha256"],"records":missing},sort_keys=True).encode()
    sealed=encrypt(payload,secret)
    if decrypt(sealed,secret)!=payload:
        raise ValueError("Encrypted receipt verification failed")
    return {"playlist_sha256":revision,"epg_preserved":marks,"multiple_preserved":multiple,
            "missing_reference_count":len(missing),"encrypted_receipt_sha256":sha(sealed),
            "encrypted_restore_verified":True,"playlist_modified":False,
            "production_accepted":False},sealed
