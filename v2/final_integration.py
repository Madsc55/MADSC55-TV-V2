"""Shared restricted discovery, exclusion, quality and metadata proposal chain.
No network probes or production writes occur here. Adapters must supply independently
verified evidence; an incomplete provider cannot be reported as live acceptance.
"""
from collections import Counter
from channel_command_engine import record_url, key
from playlist_parts_manager import checksum,split_records,category
from package_a_transaction import authenticated_blocks,prepare_transaction
from v2.block3_publication import discover
from v2.package_b_acceptance import prepare_metadata
from v2.block3_turkic_admission import verified

def prepare(raw, expected_sha, archives, secret, adapters, quality_groups=(), metadata=None, *, backup_raw=None):
    if checksum(raw)!=expected_sha:
        raise ValueError("Stale source revision")
    blocked=authenticated_blocks(archives.get("deleted"),archives.get("dedup"),secret)
    from v2.discover import parse_inventory, parse_exclusion_inventory
    if not isinstance(raw,bytes) or not isinstance(backup_raw,bytes):
        raise ValueError("Independent YEDEKLER inventory required")
    parse_inventory(raw.decode("utf-8-sig"))
    parse_exclusion_inventory(backup_raw.decode("utf-8-sig"))
    rejected=[]
    candidates,status=discover(adapters,blocked,rejected)
    if any(x["status"]!="OBSERVED" for x in status.values()):
        raise ValueError("Incomplete provider observation")
    def spec(action,data):
        return dict(authority="OWNER_DIRECT_COMMAND",request="Restricted verified integration proposal",
                    expected_sha256=checksum(data),action=action)
    current,parts,manifest,updated=prepare_transaction(raw,spec("admit",raw),secret,archives,candidates+rejected,backup_raw=backup_raw)
    blocked=authenticated_blocks(updated["deleted"],updated["dedup"],secret)
    archives=updated
    for group in quality_groups:
        current,parts,manifest,_=prepare_transaction(current,spec("quality",current),secret,archives,group)
    if metadata is not None:
        proposals,observations,guide=metadata
        current,parts,manifest=prepare_metadata(current,proposals,observations,blocked,guide)
    before=Counter(record_url(r) for r in split_records(raw)[1])
    after=Counter(record_url(r) for r in split_records(current)[1])
    if before-after:
        raise ValueError("Unauthorized channel loss")
    foreign=key("YABANCI ARŞİVİ")
    def protected(data):
        return [r for r in split_records(data)[1] if key(category(r))==foreign]
    if protected(raw)!=protected(current):
        raise ValueError("Foreign archive is manual only")
    from channel_command_engine import parts_for
    parts,manifest=parts_for(current,expected_sha)
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=current:
        raise ValueError("Physical reconstruction failed")
    return current,parts,manifest,dict(providers=status,added=sum((after-before).values()),
                  deleted=0,published=False,live_accepted=False,archive_update_required=bool(rejected),
                  updated_deleted_archive=updated["deleted"] if rejected else None)


def prepare_owner(raw, command, secret, archives, observations, locked_inventory):
    """Reuse the existing authorized command engine without running media tests."""
    from v2.block2_owner_integration import parse_command
    spec = parse_command(command, checksum(raw))
    return prepare_transaction(raw, spec, secret, archives, observations,
                               locked_inventory=locked_inventory)

def prepare_metadata_discovery(raw, locked_inventory, *, index=None, adapters=None, archives=None, secret=None):
    """Read-only metadata review. No unverified record reaches a playlist."""
    import json
    from v2.package_a_transaction import mandatory_category_blocks, authenticated_blocks
    from v2.stage1_metadata_refresh import fetch, directory_index
    from v2.paket4_sources import collect, target_stream, feed_language_index
    from v2.owner_metadata_filter import excluded_metadata
    from v2.block3_turkic_admission import ORIGINS, allowed
    from v2.block2_metadata_commands import field
    from channel_command_engine import grouped, parts_for
    blocked = mandatory_category_blocks(locked_inventory)
    _, buckets, _ = grouped(raw)
    target = key("YEDEKLER")
    if target not in buckets:
        raise ValueError("Missing canonical backup category")
    if archives is not None:
        blocked |= authenticated_blocks(archives.get("deleted"), archives.get("dedup"), secret)
    elif index is None:
        raise ValueError("Both authenticated exclusion archives are required for online metadata")
    known = {record_url(r) for r in split_records(raw)[1]}
    encrypted_urls = set()
    feed_metadata, feed_status = {}, {"status": "NOT_REQUESTED"}
    if index is None:
        channels, streams = (json.loads(fetch("https://iptv-org.github.io/api/"+n+".json",25000000))
                             for n in ("channels","streams"))
        encrypted_urls = {s.get('url') for s in streams if isinstance(s, dict) and excluded_metadata(s)}
        index = directory_index(channels, streams, [])
        try:
            feeds = json.loads(fetch("https://iptv-org.github.io/api/feeds.json", 25000000))
            if not isinstance(feeds, list):
                raise ValueError("Invalid feed catalogue")
            feed_metadata = feed_language_index(index, feeds)
            feed_status = {"status": "OBSERVED", "matched_urls": len(feed_metadata)}
        except Exception as exc:
            feed_status = {"status": "INCOMPLETE", "error": type(exc).__name__}
    candidates, status = collect(index, adapters, blocked=blocked,
                                 excluded_urls=encrypted_urls | known, feed_metadata=feed_metadata)
    evidence = []
    for url, providers in candidates:
        cid, _ = next(iter(index[1][url]))
        channel = index[0][cid][0]
        row = dict(url=url, provider=providers[0], origin=channel.get("country"),
                   origin_review_verified=True, identity_evidence_verified=True,
                   diaspora_metadata_verified=target_stream(channel, url, feed_metadata) and channel.get("country") not in ORIGINS)
        if url in known or url in encrypted_urls or not target_stream(channel, url, feed_metadata) or excluded_metadata(channel) or not allowed(row,blocked, allow_diaspora_metadata=True):
            continue
        try:
            name = field(channel.get("name")).upper()
        except ValueError:
            continue
        # Catalogue labels are not measured resolution. Do not invent a quality suffix.
        if "," in name:
            continue
        evidence.append(dict(name=name, origin=row["origin"], provider=row["provider"],
                             url_sha256=checksum(url.encode()), status="REVIEW_ONLY"))
    parts, manifest = parts_for(raw, checksum(raw))
    return raw, parts, manifest, dict(
        providers=status, feed_language_catalogue=feed_status, added=0, deleted=0,
        live_tests=0, live_accepted=False, published=False,
        base_sha256=checksum(raw), result_sha256=checksum(raw),
        candidate_evidence=[], review_candidates=evidence,
    )

def metadata_proposal_delta(raw, result, parts, manifest, report):
    """Check that the offline proposal can be reconstructed before export."""
    from channel_command_engine import grouped, record_name, set_label

    base_sha = checksum(raw)
    if (report["base_sha256"] != base_sha or report["result_sha256"] != checksum(result)
            or manifest["source_sha256"] != base_sha):
        raise ValueError("Proposal digest mismatch")
    header, before = split_records(raw)
    after_header, after = split_records(result)
    entries = manifest["entries"]
    files = [entry["file"] for entry in entries]
    if (len(files) != len(set(files)) or set(files) != set(parts)
            or any(checksum(parts[entry["file"]]) != entry["sha256"] for entry in entries)
            or bytes.fromhex(manifest["header_hex"]) + b"".join(parts[name] for name in files) != result
            or manifest["total_records"] != len(after)):
        raise ValueError("Proposal parts do not reconstruct the result")

    evidence = report["candidate_evidence"]
    added = report["added"]
    if type(added) is not int or added < 0 or len(evidence) != added or len(after) != len(before) + added:
        raise ValueError("Proposal candidate count mismatch")
    if added == 0:
        if result != raw:
            raise ValueError("Empty proposal changed the playlist")
        return []

    target = key("YEDEKLER")
    positions = [i for i, record in enumerate(before) if key(category(record)) == target]
    if not positions:
        raise ValueError("Missing canonical backup category")
    insertion = positions[-1] + 1
    extra = after[insertion:insertion + added]
    label = category(extra[0])
    expected_label = f"{grouped(raw)[2][target]} ({len(positions) + added})"
    if label != expected_label or any(category(record) != label for record in extra):
        raise ValueError("Proposal candidates are not all in YEDEKLER")
    original_positions = set(positions)
    expected = [set_label(record, label) if i in original_positions else record
                for i, record in enumerate(before)]
    if (header != after_header or after[:insertion] != expected[:insertion]
            or after[insertion + added:] != expected[insertion:]):
        raise ValueError("Proposal changed an existing record")

    urls = {record_url(record) for record in before}
    for record, proof in zip(extra, evidence):
        url = record_url(record)
        if (not url or url in urls or checksum(url.encode()) != proof["url_sha256"]
                or checksum(record) != proof["record_sha256"] or record_name(record) != proof["name"]):
            raise ValueError("Proposal candidate evidence mismatch")
        urls.add(url)
    return [record.hex() for record in extra]


def main():
    import argparse,json,os
    from pathlib import Path
    from playlist_parts_manager import PLAYLIST
    p=argparse.ArgumentParser()
    p.add_argument("--locked",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--deleted-index",type=Path,required=True)
    p.add_argument("--dedup-index",type=Path,required=True)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    # Read only explicitly supplied current ledgers, never search legacy archives.
    archives = {name: path.read_bytes() for name, path in
                (("deleted", a.deleted_index), ("dedup", a.dedup_index)) if path is not None}
    result,parts,manifest,report=prepare_metadata_discovery(
        raw,a.locked.read_bytes(),archives=archives,secret=os.environ.get("V2_ARCHIVE_PASSPHRASE"))
    if metadata_proposal_delta(raw, result, parts, manifest, report):
        raise ValueError("Metadata-only discovery cannot emit publishable records")
    a.output.mkdir(parents=True, exist_ok=True)
    (a.output/"receipt.json").write_text(json.dumps(report, sort_keys=True))
    print(json.dumps(report,sort_keys=True))

if __name__=="__main__":
    main()
