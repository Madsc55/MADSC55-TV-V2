"""Stable archive checkpoint coordinates from immutable source; no playlist writes."""
from collections import Counter, defaultdict, deque
from hashlib import sha256
from pathlib import Path
import json
from nonforeign_fresh_full import inventory
from playlist_parts_manager import split_records

BASE_SHA="68fcad6bdcde53fffb25de32cefbecb7758986dfd3fd866b9928084012ba5d92"
BASE_BLOB="9af851fa1d9bb0ff2cc2102c94ae8eb734008b15"

def digest(data):
    return sha256(data).hexdigest()

def key(row):
    return (row.get("url_sha256"),row.get("record_sha256"))

def stable_inventory(raw,baseline):
    """Retain original batch slots, bind each to an identical current record."""
    original=inventory(baseline,"foreign")
    current=inventory(raw,"foreign")
    if Counter(map(key,original))!=Counter(map(key,current)):
        raise ValueError("Archive identity multiset changed")
    old_foreign={r["position"] for r in original}
    new_foreign={r["position"] for r in current}
    h0,b0=split_records(baseline)
    h1,b1=split_records(raw)
    if h0!=h1 or old_foreign!=new_foreign or [x for i,x in enumerate(b0,1) if i not in old_foreign]!=[x for i,x in enumerate(b1,1) if i not in new_foreign]:
        raise ValueError("Nonarchive bytes or positions changed")
    slots=defaultdict(deque)
    for row in current:
        slots[key(row)].append(row)
    result=[]
    for row in original:
        match=slots[key(row)].popleft()
        # Stable original position is an occurrence discriminator, not current order.
        result.append(dict(match,position=row["position"]))
    return result

def validate_checkpoint(doc,selected,revision,batch):
    if any(doc.get(k)!=v for k,v in {"schema":1,"scope":"foreign","playlist_sha256":revision,"batch":batch,"expected":len(selected)}.items()):
        raise ValueError("Untrusted checkpoint coordinates")
    rows=doc["results"]
    if len(rows)>len(selected) or any("url" in r or len(r.get("rounds",[]))!=3 for r in rows):
        raise ValueError("Incomplete checkpoint observation")
    if [(r["position"],key(r)) for r in rows]!=[(r["position"],key(r)) for r in selected[:len(rows)]]:
        raise ValueError("Checkpoint occurrence mismatch")
    if doc.get("complete") is True and len(rows)!=len(selected):
        raise ValueError("False completion")
    return rows

def load_baseline(path):
    data=Path(path).read_bytes()
    if digest(data)!=BASE_SHA:
        raise ValueError("Untrusted archive baseline")
    return data

def completed_wave(raw,baseline,root,numbers):
    """Only complete batches in the requested wave; preserve original provenance."""
    from foreign_archive_batch import BATCH_SIZE
    rows=stable_inventory(raw,baseline)
    if len(numbers)>20 or len(set(numbers))!=len(numbers):
        raise ValueError("Invalid wave")
    all_results=[]
    for n in numbers:
        if type(n) is not int or not 0<=n<(len(rows)+BATCH_SIZE-1)//BATCH_SIZE:
            raise ValueError("Invalid batch")
        doc=json.loads((Path(root)/f"batch-{n}.json").read_text())
        selected=rows[n*BATCH_SIZE:(n+1)*BATCH_SIZE]
        validated=validate_checkpoint(doc,selected,digest(baseline),n)
        if doc.get("complete") is not True:
            raise ValueError("Wave not complete")
        all_results.extend(validated)
    return all_results
