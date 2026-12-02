"""Owner-approved Paket 3: reuse pinned checkpoints, never sweep foreign streams.

Only exact, independently verified clear Turkish/Turkic occurrences may advance.
Historical hints and unresolved queue rows are never treated as proof.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import tempfile
import subprocess
import re
from v2.playlist_parts_manager import PLAYLIST, PARTS, MANIFEST, checksum, split_records, category
from v2.channel_command_engine import parts_for, record_name, record_url, key
from v2.foreign_archive_checkpoint import BASE_BLOB, BASE_SHA, validate_checkpoint
from v2.foreign_archive_plan import needs_recheck
from v2.stage2_pinned_wave_materialize import get_zip, extract_json
from v2.package_a_transaction import mandatory_category_blocks
from v2.block3_turkic_admission import verified
from v2.fast_channel_move_scope import identity
from v2.foreign_archive_apply import materialize

FOREIGN=key("YABANCI ARŞİVİ")
REQUEST="OWNER_DIRECT_COMMAND: verified clear Turkish/Turkic occurrences to their existing category prefix; no deletion"

def index_rows(raw):
    return split_records(raw)[1]

def occurrence_key(record):
    return checksum(identity(record))

def load_pinned_rows(baseline, root, pins):
    if checksum(baseline)!=BASE_SHA:
        raise ValueError("Untrusted baseline")
    rows=index_rows(baseline)
    foreign=[dict(position=i,record_sha256=checksum(r),url_sha256=checksum(record_url(r).encode()))
             for i,r in enumerate(rows,1) if key(category(r))==FOREIGN]
    result=[]
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        for pin in pins["batches"]:
            n=pin["batch"]
            name=f"batch-{n}.json"
            if extract_json(get_zip(pin,temp),root,rf"batch-{n}\.json")!=[name]:
                raise ValueError("Missing pinned checkpoint")
            doc=json.loads((root/name).read_text())
            checked=validate_checkpoint(doc,foreign[n*25:(n+1)*25],BASE_SHA,n)
            if doc.get("complete") is not True:
                raise ValueError("Incomplete pinned batch")
            result.extend(checked)
    if len({r["position"] for r in result})!=len(result):
        raise ValueError("Duplicate checkpoint occurrence")
    return result

def match_positions(raw,baseline,rows):
    """Match complete record identities ignoring only changed category counts.
    Refuse ambiguous duplicate occurrences instead of guessing after owner moves.
    """
    old=index_rows(baseline); current=index_rows(raw)
    by_old=defaultdict(list); by_current=defaultdict(list)
    for i,r in enumerate(old,1):
        if key(category(r))==FOREIGN:
            by_old[occurrence_key(r)].append(i)
    for i,r in enumerate(current,1):
        if key(category(r))==FOREIGN:
            by_current[occurrence_key(r)].append(i)
    mapped={}
    for row in rows:
        pos=row["position"]
        if type(pos) is not int or not 1<=pos<=len(old):
            raise ValueError("Invalid baseline occurrence")
        record=old[pos-1]
        if key(category(record))!=FOREIGN or row["record_sha256"]!=checksum(record) or row["url_sha256"]!=checksum(record_url(record).encode()):
            raise ValueError("Unbound checkpoint occurrence")
        ident=occurrence_key(record)
        if len(by_old[ident])==len(by_current[ident])==1:
            mapped[pos]=by_current[ident][0]
    return mapped

def prepare(raw,baseline,checkpoint,observations,blocked,expected_sha,expected_pending=384):
    if checksum(raw)!=expected_sha or blocked is None:
        raise ValueError("Stale revision or missing exclusions")
    if len({r["position"] for r in checkpoint})!=len(checkpoint):
        raise ValueError("Duplicate checkpoint")
    pending=[r for r in checkpoint if needs_recheck(r)]
    if len(pending)!=expected_pending:
        raise ValueError("Actual checkpoint pending count differs from requested inventory")
    mapped=match_positions(raw,baseline,checkpoint)
    records=index_rows(raw)
    # Evidence is tied to exact CURRENT record and URL. No network request is made here.
    by_position={}
    for row in observations:
        p=row.get("position")
        if type(p) is not int or not 1<=p<=len(records) or p in by_position:
            raise ValueError("Invalid or duplicate observation")
        rec=records[p-1]
        if row.get("record_sha256")!=checksum(rec) or row.get("url_sha256")!=checksum(record_url(rec).encode()) or row.get("url")!=record_url(rec):
            raise ValueError("Observation identity mismatch")
        if key(category(rec))!=FOREIGN:
            raise ValueError("Observation outside authorized category")
        by_position[p]=row
    selected=[]
    for p,row in by_position.items():
        rec=records[p-1]
        if verified(row,blocked) and record_name(rec)!="GS TV (576P)":
            selected.append(p)
    chosen=set(selected)
    status=[]
    for row in pending:
        p=mapped.get(row["position"])
        if row["url_sha256"] in blocked:
            state="PROTECTED_SKIPPED"
        elif p is None:
            state="MOVED_OR_AMBIGUOUS_NO_REPLAY"
        elif p in chosen:
            state="VERIFIED_CLEAR_TARGET"
        else:
            state="PENDING_EVIDENCE_NO_PROBE"
        status.append(dict(baseline_position=row["position"],url_sha256=row["url_sha256"],status=state))
    foreign=[i for i,r in enumerate(records,1) if key(category(r))==FOREIGN]
    if not foreign or foreign!=list(range(foreign[0],foreign[-1]+1)):
        raise ValueError("Noncontiguous archive")
    selected=sorted(chosen)
    tail=[i for i in foreign if i not in chosen]
    header=split_records(raw)[0]
    result=header+b"".join(records[:foreign[0]-1]+[records[i-1] for i in selected+tail]+records[foreign[-1]:])
    after=index_rows(result)
    if Counter(after)!=Counter(records) or after[:foreign[0]-1]!=records[:foreign[0]-1] or after[foreign[-1]:]!=records[foreign[-1]:]:
        raise ValueError("Protected record conservation failure")
    if after[foreign[0]-1+len(selected):foreign[-1]]!=[records[i-1] for i in tail]:
        raise ValueError("Unselected archive order changed")
    parts,manifest=parts_for(result,expected_sha)
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=result:
        raise ValueError("Physical reconstruction failed")
    counts=Counter(r["status"] for r in status)
    auth=dict(operation="reorder",request=REQUEST,channels=[record_name(records[i-1]) for i in selected],
              base_sha256=expected_sha,result_sha256=checksum(result))
    if len(selected)>2500:
        raise ValueError("Authorization capacity exceeded")
    receipt=dict(expected_pending=expected_pending,queue=status,counts=dict(counts),selected=len(selected),
                 deleted=0,published=False,queue_complete=not any(r["status"] in ("PENDING_EVIDENCE_NO_PROBE","MOVED_OR_AMBIGUOUS_NO_REPLAY") for r in status),
                 physical_change=result!=raw)
    return result,auth,parts,manifest,receipt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--locked",type=Path,required=True)
    p.add_argument("--evidence",type=Path,required=True)
    p.add_argument("--evidence-sha256",required=True)
    p.add_argument("--expected-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    if checksum(raw)!=a.expected_sha256:
        raise ValueError("Stale owner revision")
    current=json.loads(MANIFEST.read_text())
    payloads=[(PARTS/e["file"]).read_bytes() for e in current["entries"]]
    if any(checksum(b)!=e["sha256"] for b,e in zip(payloads,current["entries"])) or bytes.fromhex(current["header_hex"])+b"".join(payloads)!=raw:
        raise ValueError("Current physical parts mismatch")
    blocked=mandatory_category_blocks(a.locked.read_bytes())
    evidence=a.evidence.read_bytes()
    if checksum(evidence)!=a.evidence_sha256:
        raise ValueError("Unbound evidence artifact")
    doc=json.loads(evidence)
    if doc["playlist_sha256"]!=a.expected_sha256:
        raise ValueError("Stale evidence")
    baseline=subprocess.check_output(["git","cat-file","blob",BASE_BLOB])
    pins=json.loads((Path(__file__).parent/"tasks/stage2_wave_inputs.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        rows=load_pinned_rows(baseline,Path(tmp),pins)
    result,auth,parts,manifest,receipt=prepare(raw,baseline,rows,doc["observations"],blocked,a.expected_sha256)
    materialize(a.output,(result,auth,parts,manifest))
    if (a.output/PLAYLIST.name).read_bytes()!=result or any((a.output/"v2/playlists/parts"/n).read_bytes()!=b for n,b in parts.items()):
        raise ValueError("Physical write verification failed")
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed")
    (a.output/"paket3-receipt.json").write_text(json.dumps(receipt,sort_keys=True))
    print(json.dumps({k:v for k,v in receipt.items() if k!="queue"}))

if __name__=="__main__":
    main()
