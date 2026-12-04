"""Package B: active target metadata only; no stream requests.
Prepare exact missing-field patches and a fresh XMLTV guide for review.
"""
import json
import re
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict, Counter
import xml.etree.ElementTree as ET
from v2 import stage1_metadata_refresh as m
from v2.owner_metadata_filter import excluded_record, excluded_metadata
from v2.package_a_transaction import mandatory_category_blocks
from v2.block2_metadata_commands import edit_record
from v2.channel_command_engine import parts_for
from v2.playlist_parts_manager import split_records, checksum

def prepare(raw, locked, index, feeds, now, read=m.fetch, decode=m.image_decode):
    blocked=mandatory_category_blocks(locked)
    header, records=split_records(raw)
    scoped=[]
    for row in m.playlist_rows(raw):
        if row.get("invalid") or not m.active_metadata_group(row.get("group")):
            continue
        record=records[row["position"]-1]
        if checksum(row["url"].encode()) in blocked or excluded_record(record):
            continue
        match=m.directory_match(row,index)
        if not match:
            continue
        channel=index[0][match[0].split("@",1)[0]][0]
        if not m.turkish_metadata_channel(channel) or excluded_metadata(channel):
            continue
        scoped.append((row,match))
    labels=defaultdict(set)
    for row,match in scoped:
        labels[match[0]].update(match[2])
    active={}
    sources=[]
    for url in feeds:
        if not labels:
            break
        try:
            payload=read(url,30_000_000,20)
            root=m.feed_xml(payload)
            for cid,(_,programmes) in m.xmltv_name_matches(root,labels,now).items():
                active.setdefault(cid,(url,programmes))
            sources.append({"source":url,"status":"ok","sha256":checksum(payload)})
        except Exception as exc:
            error = str(exc)
            # Only expose codes from the metadata reader, never remote response text.
            if not re.fullmatch(r"ASSET_HTTP_[1-5][0-9]{2}|ASSET_(?:ENCODING_UNSUPPORTED|LENGTH_LIMIT|BODY_LIMIT)|XMLTV_SIZE_OR_DTD|NOT_XMLTV", error):
                error = type(exc).__name__
            sources.append({"source":url,"status":"failed","error":error})
    updated=list(records)
    patches=[]
    guide_rows=[]
    missing_id_reasons=Counter()
    for row,match in scoped:
        cid=match[0]
        changes={}
        publisher_error=False
        # Missing fields require independent publisher evidence, not catalogue alone.
        if ((not row["tvg_id"] and cid in active) or (not row["logo"] and match[3])) and match[1] not in index[1]:
            # Publisher and image requests only; never request a stream URL.
            def asset_read(url,limit,timeout):
                if url in index[1] or url==row["url"]:
                    raise ValueError("Media request forbidden")
                return read(url,limit,timeout)
            try:
                proposal=m.confirm(row,match,active,read=asset_read,decode_logo=decode)
                if proposal.get("changes",{}).get("tvg_id")==cid:
                    changes["tvg-id"]=cid
                if proposal.get("changes",{}).get("logo"):
                    changes["tvg-logo"]=proposal["changes"]["logo"]
            except Exception as exc:
                if not row["tvg_id"] and cid in active:
                    missing_id_reasons["publisher_lookup_error"] += 1
                    publisher_error = True
        if not row["tvg_id"]:
            if changes.get("tvg-id") == cid:
                missing_id_reasons["verified_patch"] += 1
            elif cid not in active:
                missing_id_reasons["no_current_exact_guide"] += 1
            elif match[1] in index[1]:
                missing_id_reasons["publisher_is_stream_url"] += 1
            elif not publisher_error:
                missing_id_reasons["publisher_identity_unverified"] += 1
        pos=row["position"]-1
        if changes:
            updated[pos]=edit_record(records[pos],changes)
            patches.append({"position":pos+1,"record_sha256":checksum(records[pos]),"channel_id":cid,"changes":changes})
        if row["tvg_id"]==cid or changes.get("tvg-id")==cid:
            guide_rows.append(dict(row,tvg_id=cid))
    result=header+b"".join(updated)
    guide,_,_,programmes=m.build_guide(active,guide_rows,[])
    parts,manifest=parts_for(result,checksum(raw))
    guide_ids = {channel.get("id") for channel in guide.findall("channel")}
    coverage = {
        "missing_logo_before": sum(not row["logo"] for row, _ in scoped),
        "missing_tvg_id_before": sum(not row["tvg_id"] for row, _ in scoped),
        "logo_patches": sum("tvg-logo" in patch["changes"] for patch in patches),
        "tvg_id_patches": sum("tvg-id" in patch["changes"] for patch in patches),
        "guide_channel_ids": len(guide_ids),
        "records_with_programmes": sum(row["tvg_id"] in guide_ids for row in guide_rows),
    }
    return result,parts,manifest,guide,{"base_sha256":checksum(raw),"result_sha256":checksum(result),"scope":len(scoped),"patches":patches,"coverage":coverage,"missing_id_reasons":dict(missing_id_reasons),"programmes":programmes,"sources":sources,"live_tests":0,"published":False}

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--locked",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    raw=m.PLAYLIST.read_bytes()
    index=m.directory_index(*(json.loads(m.fetch(m.API+n+".json",25_000_000)) for n in ("channels","streams","logos")))
    result,parts,manifest,guide,report=prepare(raw,args.locked.read_bytes(),index,m.FEEDS+m.BACKUP_FEEDS,datetime.now(timezone.utc))
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"receipt.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    if report["programmes"]:
        ET.ElementTree(guide).write(args.output/"madsc-epg.xml",encoding="utf-8",xml_declaration=True)
    print(json.dumps({k:v for k,v in report.items() if k!="patches"},ensure_ascii=False))
    if m.PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed during metadata preparation")

if __name__=="__main__":
    main()
