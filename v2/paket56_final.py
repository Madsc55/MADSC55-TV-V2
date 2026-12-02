"""Final owner-scoped maintenance proposal and revision-bound IBO reconciliation.
No stream probing, protected record edits, automatic deletion or device claims.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json
from v2.playlist_parts_manager import checksum,split_records,category
from v2.channel_command_engine import record_url,key,parts_for
from v2.package_a_transaction import mandatory_category_blocks,verified_target,protected_snapshot
from v2.stage1_metadata_refresh import active_metadata_group
from v2.block3_quality_promotion import promote
from v2.package_b_acceptance import prepare_metadata
from v2.foreign_archive_apply import materialize

def fresh(row,now):
    try:
        t=datetime.fromisoformat(row["observed_utc"].replace("Z","+00:00"))
        return t.tzinfo is not None and timedelta(0)<=now-t<=timedelta(hours=1)
    except (ValueError,TypeError,KeyError,AttributeError):
        return False

def eligible(raw,observations,blocked,now):
    known=defaultdict(list)
    for record in split_records(raw)[1]:
        known[checksum(record_url(record).encode())].append(record)
    accepted={}
    for row in observations:
        h=row.get("url_sha256")
        if not h or h in blocked or not fresh(row,now) or row.get("playlist_sha256")!=checksum(raw) or not verified_target(row,blocked):
            continue
        records=known.get(h,[])
        if len(records)!=1 or row.get("record_sha256")!=checksum(records[0]):
            continue
        if not (active_metadata_group(category(records[0])) or key(category(records[0]))==key("YEDEKLER")):
            continue
        if h in accepted:
            raise ValueError("Ambiguous observation")
        accepted[h]=row
    return accepted

def hourly_queue(raw,observations,blocked,now):
    # Only independently identified, currently verified clear targets are queued.
    # No foreign or unknown URL can enter a network work list through this helper.
    return [{"url_sha256":h,"record_sha256":r["record_sha256"],
             "next_review_utc":(datetime.fromisoformat(r["observed_utc"].replace("Z","+00:00"))+timedelta(hours=1)).isoformat()}
            for h,r in sorted(eligible(raw,observations,blocked,now).items())]

def prepare(raw,expected_sha,locked,observations,quality_groups=(),metadata=None,now=None):
    if checksum(raw)!=expected_sha:
        raise ValueError("Stale revision")
    now=now or datetime.now(timezone.utc)
    blocked=mandatory_category_blocks(locked)
    evidence=eligible(raw,observations,blocked,now)
    current=raw
    protected=protected_snapshot(raw,set(evidence))
    used=set()
    for group in quality_groups:
        hashes=set(group)
        if len(hashes)<2 or hashes & used or not hashes<=evidence.keys():
            raise ValueError("Unverified or overlapping quality group")
        used.update(hashes)
        rows=[evidence[h] for h in sorted(hashes)]
        current,_,_=promote(current,rows,blocked,checksum(current))
        if protected_snapshot(current,set(evidence))!=protected:
            raise ValueError("Quality promotion changed protected records")
    if metadata is not None:
        proposals,guide=metadata
        # The metadata proposal must bind the post-promotion record bytes.
        current,_,_=prepare_metadata(current,proposals,list(evidence.values()),blocked,guide)
    if protected_snapshot(current,set(evidence))!=protected:
        raise ValueError("Protected record changed")
    if Counter(map(record_url,split_records(raw)[1]))!=Counter(map(record_url,split_records(current)[1])):
        raise ValueError("Record inventory changed")
    parts,manifest=parts_for(current,expected_sha)
    verify_parts(current,parts,manifest)
    return current,parts,manifest,{"hourly_queue":hourly_queue(raw,observations,blocked,now),
        "deleted":0,"published":False,"quality_groups":len(quality_groups),"metadata_requested":metadata is not None}

def verify_parts(raw,parts,manifest):
    names=[e["file"] for e in manifest["entries"]]
    if len(names)!=len(set(names)) or set(names)!=set(parts):
        raise ValueError("Part inventory mismatch")
    for e in manifest["entries"]:
        data=parts[e["file"]]
        rows=split_records(data)[1]
        if checksum(data)!=e["sha256"] or len(rows)!=e["records"]:
            raise ValueError("Part digest or count mismatch")
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[n] for n in names)!=raw or manifest["total_records"]!=len(split_records(raw)[1]):
        raise ValueError("Canonical reconstruction mismatch")
    return True

def ibo_reconcile(raw,device):
    """Compare exact occurrence identities, not counts or duplicate-URL guesses."""
    if device.get("playlist_sha256")!=checksum(raw) or device.get("reload_confirmed") is not True:
        raise ValueError("Current device import receipt required")
    if device.get("filters_disabled") is not True:
        raise ValueError("Unfiltered device inventory required")
    inventory=Counter((key(category(r)),checksum(r)) for r in split_records(raw)[1])
    visible=Counter()
    for row in device["visible_records"]:
        h=row["record_sha256"]
        if not isinstance(h,str) or len(h)!=64 or any(c not in "0123456789abcdef" for c in h):
            raise ValueError("Invalid device record identity")
        visible[(key(row["category"]),h)]+=1
    missing=inventory-visible
    unexpected=visible-inventory
    return {"playlist_sha256":checksum(raw),"file_records":sum(inventory.values()),
        "device_records":sum(visible.values()),"missing":[{"category":g,"record_sha256":h,"count":n} for (g,h),n in sorted(missing.items())],
        "unexpected":[{"category":g,"record_sha256":h,"count":n} for (g,h),n in sorted(unexpected.items())],
        "visibility_verified":not missing and not unexpected,"playlist_modified":False}

def physical_proposal(raw,expected_sha,locked,observations,output,quality_groups=(),metadata=None,now=None):
    result,parts,manifest,report=prepare(raw,expected_sha,locked,observations,quality_groups,metadata,now)
    auth=dict(operation="category",base_sha256=expected_sha,result_sha256=checksum(result),
        request="OWNER_DIRECT_COMMAND: verified clear Turkish/Turkic quality and metadata maintenance",channels=[])
    output=Path(output)
    materialize(output,(result,auth,parts,manifest))
    if metadata is not None:
        (output/"epg.xml").write_bytes(metadata[1])
    actual=(output/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
    actual_parts={n:(output/"v2/playlists/parts"/n).read_bytes() for n in parts}
    verify_parts(actual,actual_parts,manifest)
    if actual!=result:
        raise ValueError("Physical readback mismatch")
    return report
