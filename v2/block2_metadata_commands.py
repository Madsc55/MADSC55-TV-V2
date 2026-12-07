"""Structured owner edits, isolated from production publication."""
import re
from urllib.parse import urlsplit
from collections import Counter
from channel_command_engine import grouped, lookup_category, resolve_selectors, key, set_label, _retag_and_recount, record_url, parts_for, sort_managed_archive_buckets
from owner_metadata_filter import valid_stream_url
from playlist_parts_manager import checksum, split_records
from shared_url_identity import normalized_url
from turkic_auto_pipeline import require_owner

EXTINF_HEADER = re.compile(rb'^(#EXTINF:(?:[^",]|"[^"]*")*),(.*)$')

def field(value):
    if not isinstance(value,str) or not value.strip() or any(ord(c)<32 or c in '"' for c in value):
        raise ValueError("Invalid metadata field")
    return value

def url(value):
    field(value)
    if not valid_stream_url(value) or urlsplit(value).fragment:
        raise ValueError("Invalid URL")
    return value

def edit_record(record, changes):
    head, sep, body=record.partition(b"\n")
    if not sep:
        raise ValueError("Invalid record")
    if head.endswith(b"\r"):
        head, sep = head[:-1], b"\r" + sep
    match = EXTINF_HEADER.fullmatch(head)
    if not match or not match[2].strip():
        raise ValueError("Invalid record")
    meta, name = match.groups()
    if set(changes)-{"name","url","tvg-logo","tvg-id"}:
        raise ValueError("Unsupported edit")
    for attr in ("tvg-logo","tvg-id"):
        if attr in changes:
            value=field(changes[attr]).encode()
            pattern=re.compile(rb'(?<![\w-])'+attr.encode()+rb'="[^"]*"')
            matches=list(pattern.finditer(meta))
            if len(matches)>1:
                raise ValueError("Ambiguous attribute")
            replacement=attr.encode()+b'="'+value+b'"'
            meta=pattern.sub(lambda _:replacement,meta) if matches else meta+b" "+replacement
    if "name" in changes:
        name=field(changes["name"]).encode()
        if b"," in name:
            raise ValueError("Ambiguous display name")
    if "url" in changes:
        old=record_url(record).encode()
        lines=body.splitlines(keepends=True)
        indices=[i for i,line in enumerate(lines) if line.strip()==old]
        if len(indices)!=1:
            raise ValueError("Ambiguous URL")
        i=indices[0]
        before, _, after = lines[i].partition(old)
        lines[i] = before + url(changes["url"]).encode() + after
        body=b"".join(lines)
    return meta+b","+name+sep+body

def _url_in_other_record(buckets, address, skip=None):
    target = normalized_url(address)
    return any((group, ordinal) != skip and normalized_url(record_url(record)) == target
               for group, records in buckets.items() for ordinal, record in enumerate(records, 1))


def prepare_edit(raw,spec,blocked):
    require_owner(spec)
    if spec.get("expected_sha256")!=checksum(raw) or blocked is None:
        raise ValueError("Unbound owner request or missing exclusion index")
    header,buckets,labels=grouped(raw)
    action=spec.get("action")
    recount_groups = set()
    if action=="edit":
        selected=resolve_selectors(buckets,spec)
        if len(selected)!=1:
            raise ValueError("One exact occurrence required")
        g,p,old=selected[0]
        changed=edit_record(old,spec["changes"])
        changed_url = record_url(changed)
        if changed_url != record_url(old):
            if checksum(changed_url.encode()) in blocked:
                raise ValueError("Archived URL")
            if _url_in_other_record(buckets, changed_url, skip=(g, p)):
                raise ValueError("Replacement URL already belongs to another record")
        buckets[g][p-1]=changed
        if "name" in spec["changes"]:
            sort_managed_archive_buckets(buckets, {g})
    elif action=="add":
        g=key(field(spec["target"]))
        if g not in buckets:
            if spec.get("create_category") is not True:
                raise ValueError("Unknown category")
            buckets[g]=[]
            labels[g]=field(spec["target"])
        name=field(spec["name"])
        if "," in name:
            raise ValueError("Ambiguous display name")
        address=url(spec["url"])
        if checksum(address.encode()) in blocked or _url_in_other_record(buckets, address):
            raise ValueError("Archived or duplicate URL")
        record=f'#EXTINF:-1 group-title="{labels[g]}",{name}\n{address}\n'.encode()
        record=edit_record(record,{k:spec[k] for k in ("tvg-id","tvg-logo") if k in spec})
        pos=spec.get("position",len(buckets[g])+1)
        if type(pos) is not int or not 1<=pos<=len(buckets[g])+1:
            raise ValueError("Invalid insertion position")
        buckets[g].insert(pos-1,record)
        recount_groups.add(g)
        sort_managed_archive_buckets(buckets, {g})
    elif action=="category_reorder":
        order=[lookup_category(n,buckets) for n in spec["order"]]
        if Counter(order)!=Counter(buckets.keys()):
            raise ValueError("Category conservation failure")
        buckets=type(buckets)((g,buckets[g]) for g in order)
    else:
        raise ValueError("Unsupported owner edit")
    records,_=_retag_and_recount(buckets,labels,groups=recount_groups)
    result=header+b"".join(records)
    expected=len(split_records(raw)[1])+(action=="add")
    if len(records)!=expected:
        raise ValueError("Unexpected record count")
    if split_records(result) != (header, records):
        raise ValueError("Metadata command would merge or split playlist records")
    parts,manifest=parts_for(result,checksum(raw))
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=result:
        raise ValueError("Parts mismatch")
    return result,parts,manifest
