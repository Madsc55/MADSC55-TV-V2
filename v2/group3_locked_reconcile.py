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
        urls=[l.strip() for l in lines[1:] if l.startswith((b"http://",b"https://"))]
        if len(urls)==1: counts[sha(urls[0])]+=1
    result=Counter("missing" if not counts[r["url_sha256"]] else "unique" if counts[r["url_sha256"]]==1 else "multiple" for r in rows)
    return {"playlist_sha256":sha(raw),"locked":685,"unique":result["unique"],"multiple":result["multiple"],"missing":result["missing"],"live_retry_authorized":False,"playlist_modified":False}
