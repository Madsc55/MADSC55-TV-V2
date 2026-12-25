"""OWNER-only bounded Package 8 workflow; encrypted physical proposal, no main writes."""
import argparse
import json
import os
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from v2.package7_manual_discovery import require_owner_context
from v2.package7_production_proposal import rights_registry, historical_blocks
from v2.package_a_transaction import authenticated_blocks
from v2.package_b_readonly_acceptance import verified_decision_blob
from v2.package8_media_quality import review_stream, plan_quality
from v2.playlist_parts_manager import ROOT, checksum, split_records, category
from v2.channel_command_engine import grouped, key, record_url, record_name, parts_for, set_label
from v2.block2_metadata_commands import edit_record
from v2.stage1_metadata_refresh import attr, fetch, directory_index, directory_match, active_metadata_group
from v2.stage2_unified_runner import catalogue_identity, publisher_identity, HISTORY_SHA, HISTORY_PLAYLIST
from v2.owner_metadata_filter import target_channel, excluded_metadata, eligible_catalogue_channel, excluded_record
from v2.shared_url_identity import normalized_url, url_hashes
from v2.package4_owner_metadata import clean_new_name
from v2.secure_archive import encrypt, atomic_write
from v2.yedekler_quality_review import get_quality_decoder

PLAYLIST = "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
BACKUP = key("YEDEKLER")

# Exact hash-only projection of the authenticated 1,562-row historical report.
# It preserves the former history_urls selection, not current live acceptance.
POSITIVE_HISTORY_RECEIPT = "v2/reports/package8-historical-positive-receipt.json"
POSITIVE_HISTORY_SHA256 = "5fe4a0580d690772e4c9affaa694c712236e6dca8d2706450f69fe71ac8a62c3"

def positive_history(root):
    data = (Path(root) / POSITIVE_HISTORY_RECEIPT).read_bytes()
    if checksum(data) != POSITIVE_HISTORY_SHA256:
        raise ValueError("Unreviewed historical positive receipt")
    doc = json.loads(data)
    hashes = doc.get("positive_url_sha256")
    if (doc.get("schema") != 1 or doc.get("source_artifact_id") != 15147217790
            or doc.get("source_report_sha256") != HISTORY_SHA
            or doc.get("source_playlist_sha256") != HISTORY_PLAYLIST
            or doc.get("source_records") != 1562 or not isinstance(hashes, list)
            or len(hashes) != 143 or any(not isinstance(x,str) or not re.fullmatch(r"[a-f0-9]{64}",x) for x in hashes)
            or hashes != sorted(set(hashes))):
        raise ValueError("Invalid historical positive receipt")
    return set(hashes)

def write_personal_candidate_stage(path, receipt, secret):
    """Persist only encrypted private preparation; never write a playlist or PR."""
    if (receipt.get("mode")!="PERSONAL_ONLY" or receipt.get("publication_allowed") is not False
            or receipt.get("distribution_rights_verified") is not False or not receipt.get("candidates")):
        raise ValueError("Invalid personal candidate receipt")
    path=Path(path).resolve()
    if path.name!="package8-personal-stage.enc" or path.parent==ROOT or ROOT in path.parents:
        raise ValueError("External private runner path required")
    atomic_write(path,encrypt(json.dumps(receipt,sort_keys=True,ensure_ascii=False).encode(),secret))


def configured_rights(env):
    policy = json.loads((Path(__file__).resolve().parent / "config/package8_discovery_rights.json").read_text())
    expected = {"schema": 1, "rights_registry_env": "OWNER_APPROVED_DISCOVERY_RIGHTS_JSON",
                "require_explicit_current_publisher_grant": True,
                "open_source_catalogue_is_distribution_grant": False,
                "allow_unverified_distribution": False}
    if policy != expected:
        raise ValueError("Unsafe Package 8 distribution policy")
    return rights_registry(env)

def preflight(root, env):
    require_owner_context(env,json.loads((root/"v2/tasks/state.json").read_text()))
    from v2.package8_repository_inputs import sealed_runtime_inputs
    resolved, a, b, decisions = sealed_runtime_inputs(root, env)
    return a, b, configured_rights(resolved), decisions

def reviewed_rows(raw, index, rights, blocked, exe, model, history, limit, *, review=review_stream):
    records=split_records(raw)[1]
    counts=Counter(normalized_url(record_url(r)) for r in records)
    candidates=defaultdict(list)
    for record in records:
        label=category(record)
        group=key(label)
        if group!=BACKUP and (not active_metadata_group(label) or group.startswith(key("FAVORİLER"))):
            continue
        url=record_url(record)
        digest=checksum(url.encode())
        if digest not in rights or counts[normalized_url(url)]!=1 or url_hashes(url)&blocked or excluded_record(record):
            continue
        channel=eligible_catalogue_channel(index,url)
        if not channel or not target_channel(channel) or excluded_metadata(channel):
            continue
        match=directory_match(dict(url=url,tvg_id=""),index)
        if not match or match[1]!=rights[digest]["publisher_page"]:
            continue
        cat=catalogue_identity(dict(url=url,tvg_id=""),index)
        if not cat or not cat[1]:
            continue
        tvg=attr(record.splitlines()[0].decode(),"tvg-id")
        if not tvg:
            continue
        # The feed-specific directory identity also binds the regional edition.
        row=dict(channel,url=url,url_sha256=digest,channel_id=cat[0],region_identity=cat[0],
                 tvg_id=tvg,distribution_rights_verified=True)
        candidates[cat[0]].append((row,cat,group))
    selected=[]
    for group in candidates.values():
        if len(group)<2 or sum(x[2]!=BACKUP for x in group)!=1 or len(selected)+len(group)>limit:
            continue
        selected.extend(group)
    results=[]
    for row,cat,_ in selected:
        try:
            if rights[row["url_sha256"]]["expires_at"] <= time.time():
                raise ValueError("Distribution grant expired")
            if publisher_identity(dict(row,tvg_id=""),index).get("publisher_url_confirmed") is not True:
                raise ValueError("Publisher unconfirmed")
            row["publisher_url_confirmed"]=True
            decision=review(row,cat,exe,model,history,blocked)
            if rights[row["url_sha256"]]["expires_at"] <= time.time():
                raise ValueError("Distribution grant expired during measurement")
            results.append({**row,**decision})
        except Exception as exc:
            results.append(dict(row,status="REVIEW_REQUIRED",error=type(exc).__name__))
    return results

def physical_proposal(raw, plan, reviewed):
    if plan["base_sha256"]!=checksum(raw):
        raise ValueError("Stale quality plan")
    header,buckets,_=grouped(raw)
    originals=split_records(raw)[1]
    by_hash=defaultdict(list)
    for group,records in buckets.items():
        for i,r in enumerate(records):
            by_hash[checksum(record_url(r).encode())].append((group,i,r))
    replacements = {}
    used=set()
    evidence={r['url_sha256']:r for r in reviewed if r.get('status')=='STABLE_REVIEWED'}
    for item in plan["plans"]:
        ids=[item["winner_url_sha256"],*(a["url_sha256"] for a in item["alternatives"])]
        if len(ids)<2:
            continue
        if len(set(ids))!=len(ids) or set(ids)&used or any(len(by_hash[h])!=1 for h in ids):
            raise ValueError("Ambiguous physical quality plan")
        if any(h not in evidence for h in ids):
            raise ValueError('Missing stable media evidence')
        if len({(evidence[h]['channel_id'],evidence[h]['region_identity']) for h in ids})!=1:
            raise ValueError('Different channel or regional identity')
        used.update(ids)
        rows=[by_hash[h][0] for h in ids]
        mains=[x for x in rows if x[0]!=BACKUP]
        if len(mains)!=1:
            raise ValueError("Main identity ambiguity")
        main=mains[0]
        if not active_metadata_group(category(main[2])) or main[0].startswith(key("FAVORİLER")):
            raise ValueError("Protected main category")
        if attr(main[2].splitlines()[0].decode(),"tvg-id")!=item["primary_tvg_id"]:
            raise ValueError("Favorite ID changed")
        winner=rows[0]
        # Never change URL or publisher logo; only category slot, ID and measured label.
        def edit(record,tvg,label):
            name=re.sub(r"\s+(?:4K UHD|\d{3,4}P (?:FHD|HD|SD|UHD))$","",record_name(record),flags=re.I)
            return edit_record(record,{"tvg-id":tvg,"name":clean_new_name(name)+" "+label})
        replacements[main[2]] = set_label(edit(winner[2],item["primary_tvg_id"],item["quality_label"]), category(main[2]))
        alternatives={a["url_sha256"]:a for a in item["alternatives"]}
        backup_slots=[x for x in rows if x[0]==BACKUP]
        if len(backup_slots)!=len(alternatives):
            raise ValueError("Alternative slot mismatch")
        for slot,h in zip(backup_slots,alternatives):
            alt=alternatives[h]
            replacements[slot[2]] = set_label(edit(by_hash[h][0][2],alt["tvg_id"],alt["quality_label"]), category(slot[2]))
    rebuilt = [replacements.get(record, record) for record in originals]
    if Counter(map(record_url,originals))!=Counter(map(record_url,rebuilt)):
        raise ValueError("Lost or added URL")
    old_ids=Counter(attr(r.splitlines()[0].decode(),"tvg-id") for r in originals)
    new_ids=Counter(attr(r.splitlines()[0].decode(),"tvg-id") for r in rebuilt)
    if any(n>max(1,old_ids[id]) for id,n in new_ids.items() if id):
        raise ValueError("New TVG-ID collision")
    if any(new_ids[item["primary_tvg_id"]]!=old_ids[item["primary_tvg_id"]] for item in plan["plans"]):
        raise ValueError("Primary favorite identity lost")
    result=header+b"".join(rebuilt)
    parts,manifest=parts_for(result,checksum(raw))
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=result:
        raise ValueError("Part reconstruction failed")
    return result,parts,manifest

def run(root,env):
    a, b, rights, decisions = preflight(root, env)
    temp=Path(env["RUNNER_TEMP"])
    secret=env["V2_ARCHIVE_PASSPHRASE"]
    blocked=authenticated_blocks(a,b,secret) | historical_blocks(root,temp) | set(decisions)
    history=positive_history(root)
    raw=(root/PLAYLIST).read_bytes()
    limit=int(env.get("MAX_STREAMS","6"))
    if limit not in (2,4,6,8,12):
        raise ValueError("Invalid batch size")
    index=directory_index(*(json.loads(fetch("https://iptv-org.github.io/api/"+name+".json",25_000_000)) for name in ("channels","streams")),[])
    exe=get_quality_decoder()
    if not exe:
        raise ValueError("Local decoder unavailable")
    from faster_whisper import WhisperModel
    model=WhisperModel(str(temp/"package8-model"),device="cpu",compute_type="int8",local_files_only=True)
    rows=reviewed_rows(raw,index,rights,blocked,exe,model,history,limit)
    # A group with any missing observation cannot be promoted.
    groups=defaultdict(list)
    for row in rows:
        groups[row["channel_id"]].append(row)
    eligible=[r for group in groups.values() if len(group)>=2 and all(r.get("status")=="STABLE_REVIEWED" for r in group) for r in group]
    if any(rights[r["url_sha256"]]["expires_at"] <= time.time() for r in eligible):
        raise ValueError("Distribution grant expired before quality selection")
    plan=plan_quality(raw,eligible,deleted=a,dedup=b,secret=secret,expected_sha=checksum(raw))
    result,parts,manifest=physical_proposal(raw,plan,eligible)
    out=temp/"package8-output"
    out.mkdir(mode=0o700,exist_ok=False)
    report=dict(schema=1,base_sha256=checksum(raw),reviewed=len(rows),stable=sum(r.get("status")=="STABLE_REVIEWED" for r in rows),
                observations=[{k:r[k] for k in ("url_sha256","status","quality_label","width","height","fps","video_bitrate","startup_seconds","error") if k in r} for r in rows],
                plan=plan,playlist_modified=False,scheduler_enabled=False,production_accepted=False)
    if result!=raw:
        payload=json.dumps(dict(base_sha256=checksum(raw),result_sha256=checksum(result),playlist=result.hex(),parts={k:v.hex() for k,v in parts.items()},manifest=manifest),sort_keys=True).encode()
        atomic_write(out/"quality-proposal.enc",encrypt(payload,secret))
    atomic_write(out/"report.json",json.dumps(report,sort_keys=True).encode())
    if (root/PLAYLIST).read_bytes()!=raw:
        raise ValueError("Canonical playlist changed")
    if not rows:
        raise ValueError("No complete authorized identity group to review")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--preflight",action="store_true")
    args=p.parse_args()
    try:
        (preflight if args.preflight else run)(ROOT,os.environ)
    except Exception:
        raise SystemExit("Package 8 stopped: authorization, archive, media or proposal preflight incomplete") from None
