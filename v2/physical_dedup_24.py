"""One-shot OWNER duplicate-only physical proposal. No discovery or publication push."""
import json
import os
import re
from collections import Counter
from pathlib import Path
from v2.playlist_parts_manager import checksum,split_records,category,verified_parts
from v2.channel_command_engine import key,record_url,parts_for
from v2.active_target_tv_audit import ACTIVE,BACKUP,require_manual
from v2.shared_url_identity import normalized_url,url_hashes
from v2.repair_solution_b import eligible
from v2.controlled_repair_audit_link import load_audits

BASE="d306fec4e7d9ea2740f61390c49ab7e62b4ce0501208981f7943de1f100346f4"
PLAYLIST="MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
PARTS="v2/playlists/parts"
REQUEST={"confirmation":"PUBLISH_EXACT_24_DUPLICATES","playlist_sha256":BASE,"audit_run_id":48386639090}

def select_duplicates(raw,audit,blocked):
    if blocked is None:
        raise ValueError("Authenticated exclusions required")
    _,records=split_records(raw)
    doc,rows=audit
    urls=[normalized_url(record_url(r)) for r in records]
    removed=set()
    retained=set()
    def single(row):
        attempts=row.get("attempts",[])
        return (row.get("sample_status")=="WORKING_SAMPLE"
                and row.get("program_number") is None and len(attempts)>=2
                and all(a.get("multiprogram") is False
                        and a.get("program_coverage_complete") is True
                        and len(a.get("programs",[]))==1
                        and a.get("decoded_video") is True
                        and a.get("decoded_audio") is True for a in attempts))
    for group in doc["same_category_exact_duplicates"]:
        positions=group["positions"]
        if len(positions)<2 or len(set(positions))!=len(positions) or any(type(p) is not int or not 1<=p<=len(records) for p in positions):
            raise ValueError("Invalid duplicate positions")
        keep=min(positions)
        record=records[keep-1]
        if not eligible(record) or key(category(record)) not in ACTIVE|{BACKUP}:
            continue
        if not all(records[p-1]==record and single(rows[p]) for p in positions):
            continue
        url=record_url(record)
        if not urls[keep-1] or url_hashes(url)&blocked:
            continue
        if {i for i,u in enumerate(urls,1) if u==urls[keep-1]}!=set(positions):
            continue
        if set(positions)&(removed|retained):
            raise ValueError("Overlapping duplicate groups")
        retained.add(keep)
        removed.update(set(positions)-{keep})
    if len(removed)!=24:
        raise ValueError("Exact authorized count of 24 not established")
    return removed

def write_new(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    if path.read_bytes()!=data:
        raise ValueError("Write verification failed")

def prepare(root,output,snapshot,state,env,request,prior,current,*,blocked):
    """Materialize complete candidate files outside repo; caller must use guarded publication."""
    require_manual(env,state)
    if env.get("GITHUB_EVENT_NAME")!="push" or env.get("GITHUB_REF")!="refs/heads/owner/active-audit-request" or request!=REQUEST:
        raise ValueError("Exact OWNER duplicate request required")
    plan=state["owner_system_first_plan_20261208"]
    if plan.get("existing_turkish_repair_enabled") is not True or plan.get("repair_publication_enabled") is not False:
        raise ValueError("General publication hold must remain closed")
    root,output,snapshot=map(lambda p:Path(p).resolve(),(root,output,snapshot))
    if output==snapshot or output in snapshot.parents or snapshot in output.parents or any(p==root or root in p.parents or p.exists() for p in (output,snapshot)):
        raise ValueError("Fresh separate private output and snapshot required")
    raw=(root/PLAYLIST).read_bytes()
    if checksum(raw)!=BASE:
        raise ValueError("Stale playlist")
    original_parts=root/PARTS
    manifest=json.loads((original_parts/"manifest.json").read_bytes())
    if len(manifest["entries"])!=22:
        raise ValueError("Expected 22 original parts")
    rebuilt=bytes.fromhex(manifest["header_hex"])+b"".join((original_parts/e["file"]).read_bytes() for e in manifest["entries"])
    if rebuilt!=raw:
        raise ValueError("Original parts mismatch")
    verified_parts(original_parts)
    header,records=split_records(raw)
    if len(records)!=18435:
        raise ValueError("Original count mismatch")
    removed=select_duplicates(raw,load_audits(raw,prior,current),blocked)
    kept=[r for i,r in enumerate(records,1) if i not in removed]
    if any(r not in kept for i,r in enumerate(records,1) if i in removed):
        raise ValueError("Original working copy lost")
    result=header+b"".join(kept)
    if len(kept)!=18411 or split_records(result)[1]!=kept:
        raise ValueError("Candidate count or integrity failure")
    payloads,new_manifest=parts_for(result,BASE)
    if len(payloads)!=22:
        raise ValueError("Candidate must have exactly 22 parts")
    snapshot.mkdir(mode=0o700)
    write_new(snapshot/PLAYLIST,raw)
    for e in manifest["entries"]:
        write_new(snapshot/PARTS/e["file"],(original_parts/e["file"]).read_bytes())
    write_new(snapshot/PARTS/"manifest.json",(original_parts/"manifest.json").read_bytes())
    verified_parts(snapshot/PARTS)
    if (snapshot/PLAYLIST).read_bytes()!=raw:
        raise ValueError("Snapshot mismatch")
    output.mkdir(mode=0o700)
    write_new(output/PLAYLIST,result)
    for name,payload in payloads.items():
        write_new(output/PARTS/name,payload)
    write_new(output/PARTS/"manifest.json",(json.dumps(new_manifest,ensure_ascii=False,indent=2)+"\n").encode())
    verified_parts(output/PARTS)
    if bytes.fromhex(new_manifest["header_hex"])+b"".join(payloads[e["file"]] for e in new_manifest["entries"])!=result:
        raise ValueError("Candidate reconstruction mismatch")
    receipt=dict(operation="exact_duplicate_removal",base_sha256=BASE,result_sha256=checksum(result),
                 snapshot_sha256=checksum(raw),removed_positions=sorted(removed),removed=24,
                 total_records=18411,verified_parts=22,publication_authorized=True)
    write_new(output/"physical-dedup-receipt.json",(json.dumps(receipt,indent=2)+"\n").encode())
    return receipt
