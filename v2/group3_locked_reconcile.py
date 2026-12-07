"""Reconcile the historical 685 locked identities without permitting live retry."""
import hashlib
from collections import Counter
import json
import re
from v2.playlist_parts_manager import split_records

def sha(raw): return hashlib.sha256(raw).hexdigest()

def reconcile(raw, plan):
    rows=plan["items"]
    if len(rows)!=685 or plan.get("live_retry_authorized") is not False:
        raise ValueError("Invalid locked queue")
    ids=[r["channel_sha256"] for r in rows]
    if len(set(ids))!=685 or any(r.get("live_retry_authorized") is not False or not re.fullmatch(r"[0-9a-f]{64}",r["url_sha256"]) or not re.fullmatch(r"[0-9a-f]{64}",r["channel_sha256"]) for r in rows):
        raise ValueError("Invalid locked identity")
    counts=Counter()
    for rec in split_records(raw)[1]:
        lines=rec.splitlines()
        urls=[line for line in (line.strip() for line in lines[1:])
              if line.startswith((b"http://", b"https://"))]
        if len(urls)==1: counts[sha(urls[0])]+=1
    result=Counter("missing" if not counts[r["url_sha256"]] else "unique" if counts[r["url_sha256"]]==1 else "multiple" for r in rows)
    return {"playlist_sha256":sha(raw),"locked":685,"unique":result["unique"],"multiple":result["multiple"],"missing":result["missing"],"live_retry_authorized":False,"playlist_modified":False}


# Independently pinned historical artifact, not a caller-supplied digest.
PLAN_ZIP_SHA="31a44e42cb1a7175d87bd3277e1f4a82c0f55d1e823707afc8448e1ab1d8d25c"

def load_pinned_plan(archive):
    """Read the exact historical plan; never substitute the original AV report."""
    import io
    import zipfile
    if sha(archive)!=PLAN_ZIP_SHA:
        raise ValueError("Historical artifact digest mismatch")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        entries=[i for i in z.infolist() if not i.is_dir() and i.filename.endswith(".json")]
        if len(entries)!=1 or entries[0].file_size>5_000_000:
            raise ValueError("Unexpected historical artifact")
        plan=json.loads(z.read(entries[0]))
    body=dict(plan)
    expected=body.pop("plan_sha256",None)
    if sha(json.dumps(body,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode())!=expected:
        raise ValueError("Historical plan digest mismatch")
    if plan.get("source_run_id")!=44640007709 or plan.get("source_artifact_id")!=14587983768:
        raise ValueError("Historical provenance mismatch")
    return plan


def reconcile_artifact(raw, archive):
    plan=load_pinned_plan(archive)
    result=reconcile(raw,plan)
    result["plan_sha256"]=plan["plan_sha256"]
    result["artifact_sha256"]=PLAN_ZIP_SHA
    result["scope"]="URL_OCCURRENCE_ONLY_LOCKS_PRESERVED"
    return result
