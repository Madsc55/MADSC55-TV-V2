"""Shared Package A transaction preparation; publication stays connector-only."""
from collections import Counter
import json
from pathlib import Path
from block2_owner_integration import proposal, filter_discovery
from block2_metadata_commands import prepare_edit
from block2_archive_proposal import archive_selection, exclusion_index
from block2_category_archive import transform
from block2_dedup_transaction import prepare, dead_exclusions
from block3_turkic_admission import admit
from block3_quality_promotion import promote
from playlist_parts_manager import checksum, split_records
from turkic_auto_pipeline import require_owner

def authenticated_blocks(deleted, dedup, secret):
    if not deleted or not dedup or not secret:
        raise ValueError("Both authenticated exclusion archives required")
    return exclusion_index(deleted,secret) | dead_exclusions(dedup,secret)

def mandatory_category_blocks(locked_inventory):
    """Read only the existing exclusion identities; never probe or change them."""
    from v2.full_autonomous_pipeline import HISTORICAL_MANIFEST_SHA256
    import re
    if not isinstance(locked_inventory, bytes) or checksum(locked_inventory) != HISTORICAL_MANIFEST_SHA256:
        raise ValueError("Missing or invalid pinned 685 exclusion inventory")
    queue = json.loads(locked_inventory)["retry_queue"]
    hashes = [row["url_sha256"] for row in queue]
    if len(hashes) != 685 or any(not isinstance(h, str) or not re.fullmatch(r"[a-f0-9]{64}", h) for h in hashes):
        raise ValueError("Incomplete locked inventory")
    quarantine = json.loads((Path(__file__).resolve().parent / "archives/test001_quarantined_48.json").read_text())["entries"]
    if len(quarantine) != 48 or any(not isinstance(row.get("url"), str) or not row["url"] for row in quarantine):
        raise ValueError("Incomplete quarantine")
    return set(hashes) | {checksum(row["url"].encode()) for row in quarantine}


def scoped_category_order(raw, spec, blocked, observations, locked_inventory):
    """Reorder only verified active clear target records; preserve all others at exact positions."""
    from channel_command_engine import grouped, lookup_category, record_url, parts_for
    from v2.stage1_metadata_refresh import active_metadata_group
    from v2.block3_turkic_admission import verified
    blocked = blocked | mandatory_category_blocks(locked_inventory)
    header, buckets, labels = grouped(raw)
    order = [lookup_category(n, buckets) for n in spec["order"]]
    if Counter(order) != Counter(buckets.keys()):
        raise ValueError("Category conservation failure")
    evidence = {row["url_sha256"] for row in (observations or ()) if verified(row, blocked)}
    before = [(g, record) for g, records in buckets.items() for record in records]
    after = [(g, record) for g in order for record in buckets[g]]
    for old, new in zip(before, after):
        if old == new:
            continue
        for g, record in (old, new):
            if not active_metadata_group(labels[g]) or checksum(record_url(record).encode()) not in evidence:
                raise ValueError("Category order would affect a protected or unverified record")
    result = header + b"".join(record for _, record in after)
    parts, manifest = parts_for(result, checksum(raw))
    return result, parts, manifest


def prepare_transaction(raw, spec, secret, archives, candidates=None, *, locked_inventory=None):
    require_owner(spec)
    if spec.get("expected_sha256") != checksum(raw):
        raise ValueError("Stale owner request")
    blocked = authenticated_blocks(archives.get("deleted"),archives.get("dedup"),secret)
    action = spec["action"]
    from channel_command_engine import grouped, key, resolve_selectors
    foreign = key("YABANCI ARŞİVİ")
    if action == "add" and key(spec["target"]) == foreign:
        raise ValueError("Foreign archive is manual move/reorder/remove/delete only")
    if action == "edit" and any(g == foreign for g,_,_ in resolve_selectors(grouped(raw)[1],spec)):
        raise ValueError("Foreign archive metadata edits are out of scope")
    updated = dict(archives)
    if action in ("move","copy","reorder","recount","archive"):
        result, parts, manifest, _, _ = proposal(raw,spec)
    elif action == "category_reorder":
        result, parts, manifest = scoped_category_order(raw,spec,blocked,candidates,locked_inventory)
    elif action in ("add","edit"):
        result, parts, manifest = prepare_edit(raw,spec,blocked)
    elif action in ("hide_category","restore_category"):
        result,parts,manifest,updated["categories"] = transform(raw,spec,secret,archives.get("categories"))
    elif action == "delete":
        result,parts,manifest,updated["deleted"] = archive_selection(raw,spec,secret,archives["deleted"])
    elif action == "dedup":
        result,parts,manifest,updated["dedup"] = prepare(raw,spec,candidates,secret,archives["dedup"])
    elif action == "quality":
        result,parts,manifest = promote(raw,candidates,blocked,checksum(raw))
    elif action == "admit":
        from v2.clear_stream_policy import reject_encrypted_candidates, encrypted
        candidates=list(candidates or ())
        if any(encrypted(row) for row in candidates):
            updated["deleted"]=reject_encrypted_candidates(candidates,updated["deleted"],secret)
            blocked=authenticated_blocks(updated["deleted"],updated["dedup"],secret)
        result,parts,manifest,_ = admit(raw,filter_discovery(candidates,blocked),blocked,checksum(raw))
    else:
        raise ValueError("Unsupported owner action")
    if manifest["source_sha256"] != checksum(raw):
        raise ValueError("Unbound parts manifest")
    entries=manifest["entries"]
    if set(parts) != {e["file"] for e in entries} or len(entries)!=len(parts):
        raise ValueError("Unexpected parts")
    if any(checksum(parts[e["file"]])!=e["sha256"] for e in entries):
        raise ValueError("Part digest mismatch")
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in entries)!=result:
        raise ValueError("Physical reconstruction mismatch")
    authenticated_blocks(updated["deleted"],updated["dedup"],secret)
    return result,parts,manifest,updated

def materialize_transaction(raw,spec,secret,archives,output,candidates=None, *, locked_inventory=None):
    result,parts,manifest,updated=prepare_transaction(raw,spec,secret,archives,candidates,locked_inventory=locked_inventory)
    from foreign_archive_apply import materialize
    output=Path(output)
    receipt={"operation":spec["action"],"base_sha256":checksum(raw),"result_sha256":checksum(result),
             "request":spec["request"],"channels":[]}
    materialize(output,(result,receipt,parts,manifest))
    for name in ("deleted","dedup","categories"):
        if updated.get(name) and updated.get(name)!=archives.get(name):
            (output/(name+".enc")).write_bytes(updated[name])
    actual=(output/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
    if actual!=result or any((output/"v2/playlists/parts"/name).read_bytes()!=value for name,value in parts.items()):
        raise ValueError("Physical roundtrip failed")
    return {"base_sha256":checksum(raw),"result_sha256":checksum(actual),
            "records_before":len(split_records(raw)[1]),"records_after":len(split_records(actual)[1]),
            "parts":len(parts),"published":False}
