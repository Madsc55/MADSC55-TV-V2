"""Prepare reviewed dedup transactions without touching the live playlist."""
import base64
import json
from collections import Counter
from v2.dedup_archive import analyze, SCHEMA
from v2.shared_url_identity import url_hashes
from v2.secure_archive import encrypt, decrypt
from channel_command_engine import grouped, key, record_url, set_label, _retag_and_recount, parts_for
from playlist_parts_manager import split_records, checksum
from turkic_auto_pipeline import require_owner

def prepare(raw, spec, evidence, secret, previous=None):
    require_owner(spec)
    if spec.get("expected_sha256")!=checksum(raw) or not secret:
        raise ValueError("Stale request or missing secret")
    report=analyze(raw,evidence)
    _,rows=split_records(raw)
    approved=spec.get("archive_positions",[])
    backups=spec.get("backup_positions",[])
    if any(type(p) is not int for p in approved+backups) or len(set(approved+backups))!=len(approved+backups):
        raise ValueError("Ambiguous approval")
    candidates={p["position"]:p for p in report["archive_proposals"]}
    alternatives={p["position"]:p for p in report["yedekler_proposals"]}
    if not set(approved)<=candidates.keys() or not set(backups)<=alternatives.keys():
        raise ValueError("Unverified selection")
    if any(candidates[p]["keep_position"] in approved for p in approved) or any(alternatives[p]["keep_position"] in approved for p in backups):
        raise ValueError("Survivor selected for archive")
    from v2.package3_common_engine import unique_checkpoint_keys
    doc=json.loads(decrypt(previous,secret), object_pairs_hook=unique_checkpoint_keys) if previous else {"schema":SCHEMA,"entries":{}}
    if doc.get("schema")!=SCHEMA or not isinstance(doc.get("entries"),dict):
        raise ValueError("Invalid archive")
    for e in doc["entries"].values():
        block=base64.b64decode(e["record_b64"],validate=True)
        if checksum(block)!=e["record_sha256"] or checksum(record_url(block).encode())!=e["url_sha256"]:
            raise ValueError("Invalid previous record")
    from v2.mpts_program_evidence import record_program
    from v2.shared_url_identity import normalized_url
    for p in approved+backups:
        rec=rows[p-1]
        identity=normalized_url(record_url(rec))
        if any(record_program(r) is not None for r in rows if normalized_url(record_url(r))==identity):
            raise ValueError("Program-scoped dedup requires dedicated verified proposal")
    for p in approved:
        rec=rows[p-1]
        entry=candidates[p]
        if checksum(rec)!=entry["record_sha256"]:
            raise ValueError("Occurrence mismatch")
        doc["entries"][checksum(raw)+":"+str(p)]={**entry,"record_b64":base64.b64encode(rec).decode(),"source_playlist_sha256":checksum(raw)}
    header,buckets,labels=grouped(raw)
    target=key("YEDEKLER")
    if backups and target not in buckets:
        raise ValueError("Missing backup category")
    pos=0
    moved=[]
    for group,records in buckets.items():
        keep=[]
        for rec in records:
            pos+=1
            if pos in approved:
                continue
            if pos in backups:
                moved.append(set_label(rec,labels[target]))
            else:
                keep.append(rec)
        buckets[group]=keep
    if moved:
        buckets[target].extend(moved)
    rebuilt,_=_retag_and_recount(buckets,labels)
    expected=Counter(record_url(r) for i,r in enumerate(rows,1) if i not in approved)
    if Counter(map(record_url,rebuilt))!=expected:
        raise ValueError("Channel conservation failure")
    result=header+b"".join(rebuilt)
    payload=json.dumps(doc,sort_keys=True).encode()
    encrypted=encrypt(payload,secret)
    if decrypt(encrypted,secret)!=payload:
        raise ValueError("Archive authentication failure")
    parts,manifest=parts_for(result,checksum(raw))
    return result,parts,manifest,encrypted

def dead_exclusions(encrypted, secret, *, all_records=False):
    from v2.package3_common_engine import unique_checkpoint_keys
    doc=json.loads(decrypt(encrypted,secret), object_pairs_hook=unique_checkpoint_keys)
    if doc.get("schema")!=SCHEMA:
        raise ValueError("Invalid archive")
    blocked=set()
    for e in doc["entries"].values():
        block=base64.b64decode(e["record_b64"],validate=True)
        if checksum(block)!=e["record_sha256"] or checksum(record_url(block).encode())!=e["url_sha256"]:
            raise ValueError("Archive integrity mismatch")
        if all_records or e["reason"] == "CONFIRMED_DEAD":
            identities = url_hashes(record_url(block))
            if not identities:
                raise ValueError("Malformed archived URL")
            blocked.update(identities)
    return blocked
