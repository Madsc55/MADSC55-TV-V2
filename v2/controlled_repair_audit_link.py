"""Pinned audit input for controlled repair; independent evidence remains mandatory."""
import json
from v2.playlist_parts_manager import checksum,split_records,category
from v2.channel_command_engine import key
from v2.active_target_tv_audit import ACTIVE,BACKUP

DIGESTS=("28418bb8084b62175b7861f0990d3f4a51a4de70706bfb03234b284279241a12","13a013e7ede9f7bc6948d74915b35429b46884ea2be7c4dcb4a4a4c107e3443e")

def load_audits(raw,prior,current,*,digests=DIGESTS):
    records=split_records(raw)[1]
    expected={i:checksum(r) for i,r in enumerate(records,1) if key(category(r)) in ACTIVE|{BACKUP}}
    docs=[]
    for data,digest in zip((prior,current),digests):
        if checksum(data)!=digest:
            raise ValueError("Pinned audit digest mismatch")
        doc=json.loads(data)
        if doc["playlist_sha256"]!=checksum(raw) or any(doc.get(k) is not False for k in ("playlist_modified","archives_modified","publication_authorized","discovery_enabled","scheduler_enabled")):
            raise ValueError("Invalid audit scope")
        rows=doc["records"]
        index={x["position"]:x for x in rows}
        if len(index)!=len(rows) or {i:x["record_sha256"] for i,x in index.items()}!=expected:
            raise ValueError("Audit occurrence mismatch")
        docs.append((doc,index))
    old,new=docs
    if new[0].get("prior_run_id")!=48378711733:
        raise ValueError("Wrong baseline run")
    for pos,row in old[1].items():
        if row["sample_status"]=="WORKING_SAMPLE" and new[1][pos]["sample_status"]!="WORKING_SAMPLE":
            raise ValueError("Working evidence lost")
    return new

def validate_operations(bundle,audit):
    doc,rows=audit
    for op in bundle["operations"]:
        row=rows[op["position"]]
        if row["record_sha256"]!=op["record_sha256"] or row.get("program_number") is not None or any(x.get("multiprogram") for x in row.get("attempts",[])):
            raise ValueError("Protected audit occurrence")
        kind=op["operation"]
        if kind=="dedup":
            if not any(op["position"] in d["positions"] and op["keep_position"] in d["positions"] for d in doc["same_category_exact_duplicates"]):
                raise ValueError("Unlisted duplicate")
        elif kind=="replace":
            if row["sample_status"] not in {"NOT_WORKING_IN_SAMPLES","INTERMITTENT"} or not any(m["active_position"]==op["position"] and op["backup_position"] in m["backup_positions"] for m in doc["working_backup_matches"]):
                raise ValueError("Unlisted replacement")
        elif kind=="logo":
            if row["checks"]["logo"]!="MISSING_LOGO_REVIEW":
                raise ValueError("Logo not missing")
        else:
            raise ValueError("Unknown repair operation")
