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

def prepare(raw, expected_sha, archives, secret, adapters, quality_groups=(), metadata=None):
    if checksum(raw)!=expected_sha:
        raise ValueError("Stale source revision")
    blocked=authenticated_blocks(archives.get("deleted"),archives.get("dedup"),secret)
    rejected=[]
    candidates,status=discover(adapters,blocked,rejected)
    if any(x["status"]!="OBSERVED" for x in status.values()):
        raise ValueError("Incomplete provider observation")
    def spec(action,data):
        return dict(authority="OWNER_DIRECT_COMMAND",request="Restricted verified integration proposal",
                    expected_sha256=checksum(data),action=action)
    current,parts,manifest,updated=prepare_transaction(raw,spec("admit",raw),secret,archives,candidates+rejected)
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
