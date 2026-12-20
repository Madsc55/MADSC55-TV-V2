"""Lossless owner archive proposals; encrypted ledger is required before publication."""
import base64
import hashlib
import json
from collections import Counter
from channel_command_engine import record_url, record_name, parts_for
from playlist_parts_manager import split_records, checksum, category
from turkic_auto_pipeline import require_owner
from v2.secure_archive import encrypt, decrypt
from v2.shared_url_identity import url_hashes

def archive_selection(raw, spec, secret, previous=None):
    require_owner(spec)
    if spec.get("expected_sha256") != checksum(raw):
        raise ValueError("Stale archive request")
    header, records = split_records(raw)
    positions = spec.get("positions")
    if not isinstance(positions,list) or not positions or any(type(p) is not int or not 1<=p<=len(records) for p in positions) or len(set(positions))!=len(positions):
        raise ValueError("Invalid archive occurrences")
    if spec.get("reason") != "OWNER_DELETED":
        raise ValueError("Automatic dead verdict requires independent acceptance")
    if not secret:
        raise ValueError("Archive secret required")
    from v2.package3_common_engine import unique_checkpoint_keys
    ledger = json.loads(decrypt(previous,secret), object_pairs_hook=unique_checkpoint_keys) if previous else {"schema":1,"entries":{}}
    if ledger.get("schema")!=1 or not isinstance(ledger.get("entries"),dict):
        raise ValueError("Invalid ledger")
    from v2.mpts_program_evidence import record_program
    from v2.shared_url_identity import normalized_url
    selected = set(positions)
    for p in selected:
        record = records[p-1]
        identity = normalized_url(record_url(record))
        siblings = [r for r in records if normalized_url(record_url(r)) == identity]
        if record_program(record) is not None or any(record_program(r) is not None for r in siblings):
            raise ValueError("Program-scoped archive requires dedicated verified proposal")
    for p in positions:
        record = records[p-1]
        url = record_url(record)
        key = checksum(raw)+":"+str(p)
        ledger["entries"][key] = {"record_b64":base64.b64encode(record).decode(),
          "record_sha256":checksum(record),"url_sha256":hashlib.sha256(url.encode()).hexdigest(),
          "reason":"OWNER_DELETED","category":category(record),"name":record_name(record)}
    remaining = [r for p,r in enumerate(records,1) if p not in selected]
    if not remaining:
        raise ValueError("Cannot archive entire playlist")
    # Retag existing category counts, retaining all other record fields.
    from channel_command_engine import grouped, key, _retag_and_recount
    touched_groups = {key(category(records[p-1])) for p in selected}
    interim = header+b"".join(remaining)
    _,buckets,labels = grouped(interim)
    rebuilt,_ = _retag_and_recount(buckets,labels,groups=touched_groups)
    result = header+b"".join(rebuilt)
    if Counter(map(record_url,remaining))!=Counter(map(record_url,rebuilt)):
        raise ValueError("Archive conservation failure")
    payload = json.dumps(ledger,ensure_ascii=False,sort_keys=True).encode()
    encrypted = encrypt(payload,secret)
    if decrypt(encrypted,secret)!=payload:
        raise ValueError("Archive roundtrip failure")
    parts,manifest=parts_for(result,checksum(raw))
    return result,parts,manifest,encrypted

def exclusion_index(encrypted, secret, *, all_records=False):
    if not encrypted or not secret:
        raise ValueError("Missing authenticated archive")
    from v2.package3_common_engine import unique_checkpoint_keys
    doc=json.loads(decrypt(encrypted,secret), object_pairs_hook=unique_checkpoint_keys)
    if doc.get("schema")!=1 or not isinstance(doc.get("entries"),dict):
        raise ValueError("Invalid ledger")
    blocked=set()
    policy=doc.get("stream_policy_blocks",{})
    if not isinstance(policy,dict) or any(not isinstance(h,str) or len(h)!=64 or any(c not in "0123456789abcdef" for c in h) or reason!="ENCRYPTED_STREAM" for h,reason in policy.items()):
        raise ValueError("Invalid stream policy blacklist")
    if all_records and policy and doc.get("stream_policy_url_identity_version") != 1:
        raise ValueError("Archived policy hashes lack verified normalized URL identities")
    blocked.update(policy)
    for entry in doc["entries"].values():
        record=base64.b64decode(entry["record_b64"],validate=True)
        urlhash=hashlib.sha256(record_url(record).encode()).hexdigest()
        if checksum(record)!=entry["record_sha256"] or urlhash!=entry["url_sha256"]:
            raise ValueError("Archive integrity mismatch")
        if all_records or entry["reason"] == "OWNER_DELETED":
            identities = url_hashes(record_url(record))
            if not identities:
                raise ValueError("Malformed archived URL")
            blocked.update(identities)
    return blocked
