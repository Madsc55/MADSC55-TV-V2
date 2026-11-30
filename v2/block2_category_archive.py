"""Category hide/restore proposals: authenticated exact-record retention, no live writes."""
import base64
import json
from collections import Counter
from channel_command_engine import grouped, key, lookup_category, _retag_and_recount, parts_for
from playlist_parts_manager import checksum, split_records, category
from turkic_auto_pipeline import require_owner
from v2.secure_archive import encrypt, decrypt

def transform(raw, spec, secret, previous=None):
    require_owner(spec)
    if spec.get("expected_sha256") != checksum(raw) or not secret:
        raise ValueError("Stale command or missing archive key")
    header,buckets,labels=grouped(raw)
    doc=json.loads(decrypt(previous,secret)) if previous else {"schema":1,"categories":{}}
    if doc.get("schema")!=1 or not isinstance(doc.get("categories"),dict):
        raise ValueError("Invalid category archive")
    saved=doc["categories"]
    ident=key(spec["category"])
    if ident in {key(x) for x in ("YEDEKLER","ANA ARŞİV","YABANCI ARŞİVİ","TÜRK ARŞİVİ")} or ident.startswith(key("FAVORİLER")):
        raise ValueError("Protected category")
    before=split_records(raw)[1]
    if spec["action"]=="hide_category":
        ident=lookup_category(spec["category"],buckets)
        if ident in saved or len(buckets)<3:
            raise ValueError("Cannot hide category")
        rows=buckets.pop(ident)
        saved[ident]={"label":labels.pop(ident),"records":[base64.b64encode(r).decode() for r in rows],"sha256":checksum(b"".join(rows))}
        expected=len(before)-len(rows)
    elif spec["action"]=="restore_category":
        if ident in buckets or ident not in saved:
            raise ValueError("Unknown or conflicting category")
        entry=saved[ident]
        rows=[base64.b64decode(r,validate=True) for r in entry["records"]]
        if not rows or checksum(b"".join(rows))!=entry["sha256"] or any(key(category(r))!=ident for r in rows):
            raise ValueError("Category archive integrity failure")
        buckets[ident]=rows
        labels[ident]=entry["label"]
        del saved[ident]
        expected=len(before)+len(rows)
    else:
        raise ValueError("Unsupported category operation")
    # Keep untouched records byte-identical.
    result=header+b"".join(r for rs in buckets.values() for r in rs)
    if len(split_records(result)[1])!=expected:
        raise ValueError("Record count mismatch")
    payload=json.dumps(doc,ensure_ascii=False,sort_keys=True).encode()
    encrypted=encrypt(payload,secret)
    if decrypt(encrypted,secret)!=payload:
        raise ValueError("Archive authentication failure")
    parts,manifest=parts_for(result,checksum(raw))
    return result,parts,manifest,encrypted
