"""Category hide/restore proposals: authenticated exact-record retention, no live writes."""
import base64
import json
from channel_command_engine import grouped, key, lookup_category, parts_for
from playlist_parts_manager import checksum, split_records, category
from turkic_auto_pipeline import require_owner
from v2.secure_archive import encrypt, decrypt

def transform(raw, spec, secret, previous=None):
    require_owner(spec)
    if spec.get("expected_sha256") != checksum(raw) or not secret:
        raise ValueError("Stale command or missing archive key")
    header,buckets,labels=grouped(raw)
    def unique_keys(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("Duplicate category archive key")
            result[k] = v
        return result
    doc=json.loads(decrypt(previous,secret),object_pairs_hook=unique_keys) if previous else {"schema":1,"categories":{}}
    if not isinstance(doc,dict) or doc.get("schema")!=1 or not isinstance(doc.get("categories"),dict):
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
        order = list(buckets)
        position = order.index(ident)
        following = order[position + 1] if position + 1 < len(order) else None
        rows=buckets.pop(ident)
        saved[ident]={"label":labels.pop(ident),"records":[base64.b64encode(r).decode() for r in rows],
                      "sha256":checksum(b"".join(rows)), "position":position, "following":following}
        expected=len(before)-len(rows)
    elif spec["action"]=="restore_category":
        if ident in buckets or ident not in saved:
            raise ValueError("Unknown or conflicting category")
        entry=saved[ident]
        if not isinstance(entry,dict) or not isinstance(entry.get("records"),list) or not isinstance(entry.get("label"),str) or key(entry["label"])!=ident:
            raise ValueError("Invalid archived category identity")
        rows=[base64.b64decode(r,validate=True) for r in entry["records"]]
        if not rows or checksum(b"".join(rows))!=entry["sha256"] or any(key(category(r))!=ident for r in rows):
            raise ValueError("Category archive integrity failure")
        # Legacy archive entries did not record an ordinal and still append.
        position = entry.get("position", len(buckets))
        if type(position) is not int or position < 0:
            raise ValueError("Invalid archived category position")
        following = entry.get("following")
        if following is not None and (not isinstance(following, str) or following == ident):
            raise ValueError("Invalid archived category successor")
        if following in buckets:
            position = list(buckets).index(following)
        sections = list(buckets.items())
        sections.insert(position, (ident, rows))
        buckets = dict(sections)
        del saved[ident]
        expected=len(before)+len(rows)
    else:
        raise ValueError("Unsupported category operation")
    # Keep untouched records byte-identical.
    result=header+b"".join(r for rs in buckets.values() for r in rs)
    if split_records(result) != (header, [r for rs in buckets.values() for r in rs]):
        raise ValueError("Category operation would merge or split records")
    if len(split_records(result)[1])!=expected:
        raise ValueError("Record count mismatch")
    payload=json.dumps(doc,ensure_ascii=False,sort_keys=True).encode()
    encrypted=encrypt(payload,secret)
    if decrypt(encrypted,secret)!=payload:
        raise ValueError("Archive authentication failure")
    parts,manifest=parts_for(result,checksum(raw))
    return result,parts,manifest,encrypted
