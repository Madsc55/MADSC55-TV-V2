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
    return (exclusion_index(deleted, secret, all_records=True)
            | dead_exclusions(dedup, secret, all_records=True))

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
    # Keep the exact legacy hashes and add normalized aliases wherever the
    # archived URL itself is available. The 685 hash-only records stay intact.
    from v2.shared_url_identity import url_hashes
    blocked = set(hashes) | {checksum(row["url"].encode()) for row in quarantine}
    for row in quarantine:
        blocked.update(url_hashes(row["url"]))
    return blocked


MANUAL_ACTIONS = frozenset(("move","copy","reorder","recount","archive","add","edit",
                            "hide_category","restore_category","delete","category_reorder"))

def verified_target(row, blocked):
    from v2.block3_turkic_admission import verified, ORIGINS
    return (row.get("origin") in ORIGINS and row.get("origin_review_verified") is True
            and verified(row, blocked))

def optional_owner_blocks(archives, secret):
    """Only supplied current ledgers are read; absent legacy archives are not searched."""
    blocks = set()
    for name, reader in (("deleted",exclusion_index),("dedup",dead_exclusions)):
        value = archives.get(name)
        if value is not None:
            blocks.update(reader(value,secret))
    return blocks

def protected_group(label):
    import unicodedata
    label = unicodedata.normalize("NFKD",label.translate(str.maketrans({"ı":"i","İ":"I"})))
    label = "".join(c for c in label if not unicodedata.combining(c)).upper()
    return any(token in label for token in ("YABANCI","FOREIGN","SIFRELI","ENCRYPTED","DRM",
                                              "YASAKLI","BLOCKED","DELETED","DEDUP","ANA ARSIV"))

def protected_snapshot(raw, evidence):
    """Record bytes and category-relative positions of all noneligible occurrences."""
    from channel_command_engine import key, record_url
    from playlist_parts_manager import category
    positions = Counter()
    snapshot = []
    for record in split_records(raw)[1]:
        group = category(record)
        ident = key(group)
        positions[ident] += 1
        if protected_group(group) or checksum(record_url(record).encode()) not in evidence:
            snapshot.append((ident,positions[ident],record))
    return snapshot

def owner_preflight(raw, spec, blocked, observations):
    from channel_command_engine import grouped, lookup_category, record_url, resolve_selectors
    from playlist_parts_manager import category
    evidence = {row["url_sha256"] for row in (observations or ()) if verified_target(row,blocked)}
    _, buckets, labels = grouped(raw)
    action = spec["action"]
    def require_record(record):
        if protected_group(category(record)) or checksum(record_url(record).encode()) not in evidence:
            raise ValueError("Protected or unverified owner channel")
    def require_url(url):
        if checksum(url.encode()) not in evidence:
            raise ValueError("New URL lacks verified clear target evidence")
    if action in ("move","copy","reorder","archive","edit"):
        for _,_,record in resolve_selectors(buckets,spec):
            require_record(record)
    if action in ("move","copy","archive","add") and protected_group(spec["target"]):
        raise ValueError("Protected destination")
    if action == "add":
        require_url(spec["url"])
        from v2.package4_owner_metadata import require_original_logo
        require_original_logo(spec["url"],spec.get("tvg-logo"),observations)
    if action == "edit" and "url" in spec["changes"]:
        from v2.shared_url_identity import normalized_url
        new_url=spec["changes"]["url"]
        require_url(new_url)
        selected=resolve_selectors(buckets,spec)
        if len(selected)!=1:
            raise ValueError("One exact URL occurrence required")
        g,p,old=selected[0]
        if new_url!=record_url(old):
            if any(normalized_url(record_url(record))==normalized_url(new_url)
                   for group,records in buckets.items() for pos,record in enumerate(records,1)
                   if (group,pos)!=(g,p)):
                raise ValueError("Replacement URL already belongs to another record")
            # Two independently healthy URLs do not establish the same channel.
            # The signed controlled repair route is the only changing-URL path.
            raise ValueError("Replacement requires exact signed same-channel OWNER repair")
    if action == "edit" and "tvg-logo" in spec["changes"]:
        from v2.package4_owner_metadata import require_original_logo
        selected=resolve_selectors(buckets,spec)
        if len(selected)!=1:
            raise ValueError("One exact logo edit required")
        address=spec["changes"].get("url",record_url(selected[0][2]))
        require_original_logo(address,spec["changes"]["tvg-logo"],observations)
    if action in ("hide_category","restore_category") and protected_group(spec["category"]):
        raise ValueError("Protected category")
    if action == "hide_category":
        for record in buckets[lookup_category(spec["category"],buckets)]:
            require_record(record)
    if action == "delete":
        rows = split_records(raw)[1]
        if "positions" not in spec:
            selected = resolve_selectors(buckets,spec)
            occurrences = {(g,p) for g,p,_ in selected}
            from channel_command_engine import key
            positions = Counter()
            spec = dict(spec,positions=[])
            for i,record in enumerate(rows,1):
                g = key(category(record))
                positions[g] += 1
                if (g,positions[g]) in occurrences:
                    spec["positions"].append(i)
        positions = spec.get("positions")
        if not isinstance(positions,list) or not positions or any(type(p) is not int or not 1<=p<=len(rows) for p in positions):
            raise ValueError("Invalid deletion occurrences")
        for p in positions:
            require_record(rows[p-1])
    return spec,evidence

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
    evidence = {row["url_sha256"] for row in (observations or ()) if verified_target(row, blocked)}
    before = [(g, record) for g, records in buckets.items() for record in records]
    after = [(g, record) for g in order for record in buckets[g]]
    for old, new in zip(before, after):
        if old == new:
            continue
        for g, record in (old, new):
            if not active_metadata_group(labels[g]) or checksum(record_url(record).encode()) not in evidence:
                raise ValueError("Category order would affect a protected or unverified record")
    records = [record for _, record in after]
    result = header + b"".join(records)
    if split_records(result) != (header, records):
        raise ValueError("Category order would merge or split playlist records")
    parts, manifest = parts_for(result, checksum(raw))
    return result, parts, manifest


def prepare_transaction(raw, spec, secret, archives, candidates=None, *, locked_inventory=None, backup_raw=None):
    require_owner(spec)
    if spec.get("expected_sha256") != checksum(raw):
        raise ValueError("Stale owner request")
    archives = dict(archives or {})
    action = spec["action"]
    if action == "program_admit":
        from v2.mpts_program_evidence import prepare_program_admission, program_key
        from v2.shared_url_identity import url_hashes
        blocked=mandatory_category_blocks(locked_inventory)
        rows=list(candidates or ())
        proofs=spec.get("program_proofs")
        if not isinstance(proofs,dict):
            raise ValueError("Independent program proofs required")
        if any(url_hashes(row.get("url")) & blocked for row in rows):
            raise ValueError("Protected URL")
        scoped=prepare_program_admission(raw,backup_raw,rows,proofs,archives,secret,spec)
        validate_program_parts(raw,scoped["result"],scoped["parts"],scoped["manifest"])
        return scoped["result"],scoped["parts"],scoped["manifest"],archives
    if action == "program_archive":
        # Explicit owner command, both authenticated ledgers and exact occurrence.
        from v2.mpts_program_evidence import prepare_scoped_archive, program_key, record_program
        from v2.channel_command_engine import record_url
        from v2.playlist_parts_manager import category
        rows=split_records(raw)[1]
        pos=spec.get("position")
        if type(pos) is not int or not 1<=pos<=len(rows):
            raise ValueError("Invalid program occurrence")
        record=rows[pos-1]
        if protected_group(category(record)):
            raise ValueError("Protected program")
        url=record_url(record)
        k=program_key(url,record_program(record))
        if mandatory_category_blocks(locked_inventory).intersection(
                __import__("v2.shared_url_identity",fromlist=["url_hashes"]).url_hashes(url)):
            raise ValueError("Protected URL")
        proofs=[r for r in (candidates or ()) if r.get("program_key")==k
                and r.get("identity_verified") is True
                and r.get("clear_stream_verified") is True
                and r.get("origin_review_verified") is True]
        if len(proofs)!=1:
            raise ValueError("Independent program proof required")
        scoped=prepare_scoped_archive(raw,spec,proofs[0],archives,secret)
        # This is proposal material only. Preserve the existing publication gate.
        validate_program_parts(raw,scoped["result"],scoped["parts"],scoped["manifest"])
        return scoped["result"],scoped["parts"],scoped["manifest"],scoped["archives"]
    manual = action in MANUAL_ACTIONS
    if manual:
        from v2.block2_owner_integration import bind_exact_selectors
        spec=bind_exact_selectors(raw,spec)
        if action=="add":
            from v2.package4_owner_metadata import clean_new_name
            spec=dict(spec,name=clean_new_name(spec["name"]))
        blocked = mandatory_category_blocks(locked_inventory) | optional_owner_blocks(archives,secret)
        spec,evidence = owner_preflight(raw,spec,blocked,candidates)
    else:
        blocked = authenticated_blocks(archives.get("deleted"),archives.get("dedup"),secret)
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
        verify_category_delta(raw,result,spec,secret,archives.get("categories"),updated["categories"])
    elif action == "delete":
        result,parts,manifest,updated["deleted"] = archive_selection(raw,spec,secret,archives.get("deleted"))
    elif action == "dedup":
        result,parts,manifest,updated["dedup"] = prepare(raw,spec,candidates,secret,archives["dedup"])
    elif action == "quality":
        result,parts,manifest = promote(raw,candidates,blocked,checksum(raw))
    elif action == "admit":
        from v2.discover import parse_inventory
        if not isinstance(backup_raw,bytes):
            raise ValueError("Independent YEDEKLER inventory required")
        parse_inventory(backup_raw.decode("utf-8-sig"))
        from v2.clear_stream_policy import reject_encrypted_candidates, encrypted
        candidates=list(candidates or ())
        if any(encrypted(row) for row in candidates):
            updated["deleted"]=reject_encrypted_candidates(candidates,updated["deleted"],secret)
            blocked=authenticated_blocks(updated["deleted"],updated["dedup"],secret)
        result,parts,manifest,_ = admit(raw,filter_discovery(candidates,blocked),blocked,checksum(raw),backup_raw=backup_raw)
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
    if manual:
        if protected_snapshot(raw,evidence) != protected_snapshot(result,evidence):
            raise ValueError("Owner command would change a protected record or its category position")
        optional_owner_blocks(updated,secret)
    else:
        authenticated_blocks(updated["deleted"],updated["dedup"],secret)
    return result,parts,manifest,updated

def validate_program_parts(raw,result,parts,manifest):
    from v2.playlist_parts_manager import category
    if manifest["source_sha256"]!=checksum(raw):
        raise ValueError("Unbound program proposal")
    entries=manifest["entries"]
    if len(entries)!=len(parts) or set(parts)!={e["file"] for e in entries}:
        raise ValueError("Unexpected program parts")
    if any(checksum(parts[e["file"]])!=e["sha256"] for e in entries):
        raise ValueError("Program part digest mismatch")
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in entries)!=result:
        raise ValueError("Program reconstruction mismatch")
    if [r for r in split_records(raw)[1] if protected_group(category(r))]!=[r for r in split_records(result)[1] if protected_group(category(r))]:
        raise ValueError("Protected program records changed")


def materialize_transaction(raw,spec,secret,archives,output,candidates=None, *, locked_inventory=None, backup_raw=None):
    if spec.get("action") in {"program_admit","program_archive"}:
        raise ValueError("Program proposals require independent production publication authorization")
    result,parts,manifest,updated=prepare_transaction(raw,spec,secret,archives,candidates,locked_inventory=locked_inventory,backup_raw=backup_raw)
    from v2.production_payload_bundle import materialize_isolated_files, MAX_FILE
    from v2.secure_archive import _read_regular_bounded
    output=Path(output)
    receipt={"operation":spec["action"],"base_sha256":checksum(raw),"result_sha256":checksum(result),
             "request":spec["request"],"channels":[]}
    def encoded(value):
        return (json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode()
    files={"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8":result,
           "v2/ibo_authorized_change.json":encoded(receipt),
           "v2/playlists/parts/manifest.json":encoded(manifest)}
    files.update({"v2/playlists/parts/"+name:payload for name,payload in parts.items()})
    for name in ("deleted","dedup","categories"):
        if updated.get(name) and updated.get(name)!=archives.get(name):
            files[name+".enc"]=updated[name]
    def verify(path):
        actual={name:_read_regular_bounded(path/name,MAX_FILE) for name in files}
        rebuilt=bytes.fromhex(manifest["header_hex"])+b"".join(
            actual["v2/playlists/parts/"+entry["file"]] for entry in manifest["entries"])
        if rebuilt!=result or actual["MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"]!=result:
            raise ValueError("Physical roundtrip failed")
        return actual
    materialize_isolated_files(output,files,verify)
    actual=result
    return {"base_sha256":checksum(raw),"result_sha256":checksum(actual),
            "records_before":len(split_records(raw)[1]),"records_after":len(split_records(actual)[1]),
            "parts":len(parts),"published":False}


def verify_category_delta(raw,result,spec,secret,previous,current):
    """Verify exact removed/restored bytes and conservation of unrelated archive entries."""
    import base64
    from v2.secure_archive import decrypt
    from v2.channel_command_engine import grouped,key
    before=json.loads(decrypt(previous,secret))["categories"] if previous else {}
    after=json.loads(decrypt(current,secret))["categories"]
    ident=key(spec["category"])
    h1,b1,_=grouped(raw)
    h2,b2,_=grouped(result)
    if h1!=h2 or {k:v for k,v in b1.items() if k!=ident}!={k:v for k,v in b2.items() if k!=ident}:
        raise ValueError("Unrelated category changed")
    if {k:v for k,v in before.items() if k!=ident}!={k:v for k,v in after.items() if k!=ident}:
        raise ValueError("Unrelated archived category changed")
    if spec["action"]=="hide_category":
        if ident not in b1 or ident in b2 or ident in before or ident not in after:
            raise ValueError("Category hide mismatch")
        saved=after[ident]
        expected=b1[ident]
    elif spec["action"]=="restore_category":
        if ident in b1 or ident not in b2 or ident not in before or ident in after:
            raise ValueError("Category restore mismatch")
        saved=before[ident]
        expected=b2[ident]
    else:
        raise ValueError("Invalid category action")
    if [base64.b64decode(r,validate=True) for r in saved["records"]]!=expected or saved["sha256"]!=checksum(b"".join(expected)):
        raise ValueError("Category byte conservation failure")
