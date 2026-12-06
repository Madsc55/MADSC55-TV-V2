"""Package B: active target metadata only; no stream requests.
Prepare exact missing-field patches and a fresh XMLTV guide for review.
"""
import json
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict, Counter
import xml.etree.ElementTree as ET
from v2 import stage1_metadata_refresh as m
from v2.owner_metadata_filter import excluded_record, excluded_metadata, target_channel
from v2.package_a_transaction import mandatory_category_blocks
from v2.block2_metadata_commands import edit_record
from v2.channel_command_engine import parts_for
from v2.playlist_parts_manager import split_records, checksum

TR3_GUIDE = "https://epgshare01.online/epgshare01/epg_ripper_TR3.xml.gz"
TR3_EXISTING_IDS = {
    "ASTV.tr@SD": ("AS.TV.tr", "AS TV"),
    "DiyanetTV.tr@SD": ("DİYANET.TV.tr", "DİYANET TV"),
    "KanalV.tr@SD": ("KANAL.V.tr", "KANAL V"),
    "TRTEBA.tr@SD": ("TRT.EBA.tr", "TRT EBA"),
}

def existing_tr3_schedules(root, existing_ids, now):
    """Reviewed operator aliases apply only to already assigned exact feed IDs."""
    by_label = defaultdict(set)
    for channel in root.findall("channel"):
        for label in channel.findall("display-name"):
            if label.text:
                by_label[m.normalized_label(label.text)].add(channel.get("id"))
    selected = {}
    for cid in existing_ids & TR3_EXISTING_IDS.keys():
        source_id, label = TR3_EXISTING_IDS[cid]
        if by_label[m.normalized_label(label)] == {source_id}:
            selected[cid] = source_id
    _, fresh = m.collect_feed(root, set(selected.values()), now)
    return {cid: (TR3_GUIDE, fresh[source_id]) for cid, source_id in selected.items()
            if source_id in fresh}

def verify_metadata_transaction(raw, result, parts, manifest, patches):
    """Verify exact record conservation before staging the canonical transaction."""
    old_header, old = split_records(raw)
    new_header, new = split_records(result)
    if old_header != new_header or len(old) != len(new):
        raise ValueError("IBO_RECORD_CONSERVATION")
    by_pos = {p["position"]: p for p in patches}
    if len(by_pos) != len(patches) or any(not 1 <= pos <= len(old) for pos in by_pos):
        raise ValueError("IBO_INVALID_PATCH_POSITION")
    for pos, (before, after) in enumerate(zip(old, new), 1):
        patch = by_pos.get(pos)
        if patch is None:
            if before != after:
                raise ValueError("IBO_UNRELATED_RECORD_CHANGED")
            continue
        if checksum(before) != patch["record_sha256"] or not set(patch["changes"]) <= {"tvg-id", "tvg-logo"}:
            raise ValueError("IBO_INVALID_METADATA_PATCH")
        if edit_record(before, patch["changes"]) != after:
            raise ValueError("IBO_RECORD_FORMAT_CHANGED")
    if bytes.fromhex(manifest["header_hex"]) + b"".join(parts[e["file"]] for e in manifest["entries"]) != result:
        raise ValueError("IBO_PARTS_MISMATCH")

def prepare(raw, locked, index, feeds, now, read=m.fetch, decode=m.image_decode, *, logo_only=False):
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
        if not (target_channel(channel) if logo_only else m.turkish_metadata_channel(channel)) or excluded_metadata(channel):
            continue
        scoped.append((row,match))
    labels=defaultdict(set)
    for row,match in scoped:
        labels[match[0]].update(match[2])
    active={}
    channel_level_hints=set()
    existing_ids = {row['tvg_id'] for row, match in scoped if row['tvg_id'] == match[0]}
    guide_only = {}
    sources=[]
    for url in (() if logo_only else feeds):
        if not labels:
            break
        try:
            payload=read(url,30_000_000,20)
            root=m.feed_xml(payload)
            channel_level_hints.update(m.xmltv_channel_level_hints(root,labels,now))
            for cid,(_,programmes) in m.xmltv_name_matches(root,labels,now).items():
                active.setdefault(cid,(url,programmes))
            if url == TR3_GUIDE:
                guide_only = existing_tr3_schedules(root, existing_ids, now)
            sources.append({"source":url,"status":"ok","sha256":checksum(payload)})
        except Exception as exc:
            sources.append({"source":url,"status":"failed","error":m.metadata_failure_reason(exc)})
    updated=list(records)
    patches=[]
    guide_rows=[]
    missing_id_reasons=Counter()
    missing_id_candidates=[]
    for row,match in scoped:
        cid=match[0]
        changes={}
        publisher_error=False
        publisher_diagnostics=[]
        # Missing fields require independent publisher evidence, not catalogue alone.
        # Recheck an existing logo only if the publisher and directory can
        # independently identify a replacement; never clear a logo on failure.
        logo_review = logo_only and bool(match[3]) and row["logo"] not in match[3]
        if ((not row["tvg_id"] and cid in active) or ((not row["logo"] or logo_review) and match[3])) and match[1] not in index[1]:
            # Publisher and image requests only; never request a stream URL.
            def asset_read(url,limit,timeout):
                if url in index[1] or url==row["url"]:
                    raise ValueError("Media request forbidden")
                return read(url,limit,timeout)
            try:
                proposal=m.confirm(dict(row, logo="") if logo_review else row,match,active,read=asset_read,decode_logo=decode,
                                   diagnostics=publisher_diagnostics)
                if proposal.get("changes",{}).get("tvg_id")==cid:
                    changes["tvg-id"]=cid
                if proposal.get("changes",{}).get("logo") and proposal["changes"]["logo"] != row["logo"]:
                    changes["tvg-logo"]=proposal["changes"]["logo"]
            except Exception as exc:
                publisher_error = True
                publisher_diagnostics.append(m.metadata_failure_reason(exc))
        if not logo_only and not row["tvg_id"]:
            if changes.get("tvg-id") == cid:
                reason = "verified_patch"
            elif cid not in active:
                reason = "no_current_exact_guide"
            elif match[1] in index[1]:
                reason = "publisher_is_stream_url"
            elif publisher_error:
                reason = "publisher_lookup_error"
            else:
                reason = "publisher_identity_unverified"
            missing_id_reasons[reason] += 1
            # This identifies the exact current entry for review; a pending
            # catalogue candidate is never permission to write an EPG ID.
            missing_id_candidates.append({
                "position": row["position"],
                "record_sha256": checksum(records[row["position"] - 1]),
                "channel_id": cid,
                "status": reason,
                **({"publisher_diagnostic": publisher_diagnostics[-1]} if publisher_diagnostics else {}),
                **({"channel_level_xmltv_hint": True}
                   if "@" in cid and cid.partition("@")[0] in channel_level_hints else {}),
            })
        pos=row["position"]-1
        if changes:
            updated[pos]=edit_record(records[pos],changes)
            patches.append({"position":pos+1,"record_sha256":checksum(records[pos]),"channel_id":cid,"changes":changes})
        if not logo_only and (row["tvg_id"]==cid or changes.get("tvg-id")==cid):
            guide_rows.append(dict(row,tvg_id=cid))
    result=header+b"".join(updated)
    guide,_,_,programmes=m.build_guide({**guide_only, **active},guide_rows,[])
    parts,manifest=parts_for(result,checksum(raw))
    verify_metadata_transaction(raw,result,parts,manifest,patches)
    guide_ids = {channel.get("id") for channel in guide.findall("channel")}
    coverage = {
        "missing_logo_before": sum(not row["logo"] for row, _ in scoped),
        "missing_tvg_id_before": sum(not row["tvg_id"] for row, _ in scoped),
        "logo_patches": sum("tvg-logo" in patch["changes"] for patch in patches),
        "tvg_id_patches": sum("tvg-id" in patch["changes"] for patch in patches),
        "guide_channel_ids": len(guide_ids),
        "records_with_programmes": sum(row["tvg_id"] in guide_ids for row in guide_rows),
    }
    return result,parts,manifest,guide,{"base_sha256":checksum(raw),"result_sha256":checksum(result),"scope":len(scoped),"patches":patches,"coverage":coverage,"missing_id_reasons":dict(missing_id_reasons),"missing_id_candidates":missing_id_candidates,"programmes":programmes,"sources":sources,"live_tests":0,"published":False}

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--locked",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    raw=m.PLAYLIST.read_bytes()
    index=m.directory_index(*(json.loads(m.fetch(m.API+n+".json",25_000_000)) for n in ("channels","streams","logos")))
    result,parts,manifest,guide,report=prepare(raw,args.locked.read_bytes(),index,(),datetime.now(timezone.utc),logo_only=True)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"receipt.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    if report["programmes"]:
        ET.ElementTree(guide).write(args.output/"madsc-epg.xml",encoding="utf-8",xml_declaration=True)
    # Stage only the exact existing canonical name and its parts, never a second playlist.
    if report["patches"]:
        from foreign_archive_apply import materialize
        materialize(args.output / "canonical-transaction", (result, report, parts, manifest))
    print(json.dumps({k:v for k,v in report.items() if k not in {"patches","missing_id_candidates"}},ensure_ascii=False))
    if m.PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed during metadata preparation")

if __name__=="__main__":
    main()
