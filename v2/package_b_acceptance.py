"""Package B isolated metadata proposal and evidence acceptance helpers."""
from collections import Counter
import json
from datetime import datetime
from pathlib import Path
import xml.etree.ElementTree as ET
from v2.stage1_metadata_refresh import metadata_patch,active_metadata_group,attr
from v2.block2_metadata_commands import edit_record
from v2.block3_turkic_admission import verified
from v2.block3_quality_promotion import promote
from v2.block4_archive_restore import restore_bundle
from channel_command_engine import parts_for,record_url
from playlist_parts_manager import checksum,split_records,category
from foreign_archive_apply import materialize

def prepare_metadata(raw,proposals,observations,blocked,guide):
    if blocked is None:
        raise ValueError("Missing authenticated exclusions")
    header,rows=split_records(raw)
    healthy={e["url_sha256"] for e in observations if verified(e,blocked)}
    patch=metadata_patch(raw,proposals)
    for op in patch["operations"]:
        i=op["position"]-1
        if not active_metadata_group(category(rows[i])) or op["url_sha256"] not in healthy:
            raise ValueError("Inactive or unverified metadata target")
        rows[i]=edit_record(rows[i],{k:v["new"] for k,v in op["fields"].items()})
    result=header+b"".join(rows)
    if list(map(record_url,rows))!=list(map(record_url,split_records(raw)[1])):
        raise ValueError("URL conservation failure")
    if len(guide)>25_000_000 or b"<!DOCTYPE" in guide.upper() or b"<!ENTITY" in guide.upper():
        raise ValueError("Unsafe guide")
    root=ET.fromstring(guide)
    ids=[x.get("id") for x in root.findall("channel")]
    allowed={attr(r.splitlines()[0].decode(),"tvg-id") for r in rows if active_metadata_group(category(r)) and checksum(record_url(r).encode()) in healthy}
    if root.tag!="tv" or not ids or len(ids)!=len(set(ids)) or any(not x or x not in allowed for x in ids):
        raise ValueError("Out-of-scope guide")
    updated_ids = {op["fields"]["tvg-id"]["new"] for op in patch["operations"]
                   if "tvg-id" in op["fields"]}
    scheduled_ids = set()
    for p in root.findall("programme"):
        if p.get("channel") not in ids:
            raise ValueError("Unbound programme")
        try:
            start=datetime.strptime(p.get("start",""),"%Y%m%d%H%M%S %z")
            stop=datetime.strptime(p.get("stop",""),"%Y%m%d%H%M%S %z")
        except ValueError as exc:
            raise ValueError("Invalid programme time") from exc
        if start>=stop:
            raise ValueError("Invalid programme interval")
        scheduled_ids.add(p.get("channel"))
    if updated_ids - scheduled_ids:
        raise ValueError("Updated tvg-id has no programme in the supplied guide")
    parts,manifest=parts_for(result,checksum(raw))
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=result:
        raise ValueError("Parts mismatch")
    return result,parts,manifest

def metadata_proposal(raw,proposals,observations,blocked,guide,output):
    result,parts,manifest=prepare_metadata(raw,proposals,observations,blocked,guide)
    auth=dict(operation="metadata",base_sha256=checksum(raw),result_sha256=checksum(result),
              request="OWNER_DIRECT_COMMAND: verified active Turkish/Turkic missing metadata only",channels=[])
    output=Path(output)
    materialize(output,(result,auth,parts,manifest))
    (output/"epg.xml").write_bytes(guide)
    if (output/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()!=result:
        raise ValueError("Physical verification failed")
    return {"playlist_sha256":checksum(result),"guide_sha256":checksum(guide),"published":False}

def independent_restore(expected,downloaded,keys,backup_key):
    if not expected or set(expected)!=set(keys):
        raise ValueError("Incomplete external archive hashes")
    restored=restore_bundle(downloaded,keys,backup_key)
    if {n:checksum(v) for n,v in restored.items()}!=expected:
        raise ValueError("External restored digest mismatch")
    return restored
