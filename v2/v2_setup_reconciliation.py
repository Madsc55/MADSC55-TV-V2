"""V2-only offline setup evidence. Never writes canonical data or accesses streams."""
from collections import defaultdict
from pathlib import Path
from v2.playlist_parts_manager import split_records, checksum
from v2.ibo_import_visibility_audit import record_fields
from v2.channel_command_engine import record_url,key
from v2.shared_url_identity import normalized_url
from v2.mpts_program_evidence import record_program

def collision_plan(raw, expected_sha, *, expected_count=18435, expected_groups=135):
    """Revision-bound proposals only; no inferred primary or broadcaster identity."""
    if checksum(raw)!=expected_sha:
        raise ValueError("Stale V2 revision")
    _,records=split_records(raw)
    if len(records)!=expected_count:
        raise ValueError("Unexpected V2 record count")
    groups=defaultdict(list)
    used=set()
    for pos,record in enumerate(records,1):
        try:
            attrs,_,findings=record_fields(record)
            ids=attrs.get(b"tvg-id",[])
            categories=attrs.get(b"group-title",[])
            if len(ids)!=1 or len(categories)!=1 or findings:
                continue
            ident=ids[0].decode().strip()
            group=key(categories[0].decode())
            url=normalized_url(record_url(record))
            if not ident or not url:
                continue
        except (ValueError,UnicodeError):
            continue
        used.add(ident.casefold())
        groups[ident.casefold()].append((pos,record,ident,group,url))
    collisions=[(ident,rows) for ident,rows in sorted(groups.items()) if len({r[3] for r in rows})>1]
    result=[]
    for ident,rows in collisions:
        choices=[]
        distinct_urls=len({r[4] for r in rows})
        for pos,record,original,group,url in rows:
            # Candidate IDs are occurrence-bound; they do not prove a channel
            # identity or authorize changing foreign/protected archive records.
            h=checksum((expected_sha+":"+str(pos)+":"+checksum(record)).encode())
            alternate="v2.alt."+h
            if alternate.casefold() in used:
                raise ValueError("Alternative ID collision")
            used.add(alternate.casefold())
            choices.append(dict(position=pos,record_sha256=checksum(record),
                proposed_tvg_id=alternate,program_number=record_program(record),
                protected_category=any(t in group.upper() for t in ("YABANCI","FOREIGN","ANA AR","SIFRE","ŞİFRE")),
                requires_owner_and_identity_review=True))
        result.append(dict(group_id_sha256=checksum(ident.encode()),occurrences=choices,distinct_normalized_urls=distinct_urls,
                           primary_selected=False,publication_authorized=False))
    return dict(playlist_sha256=expected_sha,records=len(records),groups=len(result),
                expected_groups=expected_groups,group_count_matches=len(result)==expected_groups,
                distinct_url_groups=sum(g["distinct_normalized_urls"]>1 for g in result),
                collisions=result,playlist_modified=False,device_verified=False,
                publication_authorized=False)

def connector_contract_inventory():
    from v2.package2_connectors import registry,allowed_source,inspect_configured
    from v2.package2_provider_routing import capability_plan
    rows=registry()
    capabilities=capability_plan()
    result={}
    def forbidden(*args):
        raise AssertionError("Unexpected source access")
    for provider,row in rows.items():
        bad="https://unapproved.invalid/catalogue"
        receipt=inspect_configured(provider,bad,reader=forbidden,cooldowns={})
        if receipt["requests"]!=0 or allowed_source(provider,bad):
            raise ValueError("Source boundary failed")
        result[provider]=dict(item=row["item"],mode=capabilities[provider]["mode"],
                              rejected_unapproved_origin=True,live_verified=False)
    return result

def isolated_pair_receipt(sources,copies,expected,destination,secret):
    from v2.package5_archive_ibo import restore_archive_pair
    from v2.secure_archive import decrypt
    # Compare complete authenticated plaintext and ciphertext on both sides.
    before={k:Path(v).read_bytes() for k,v in sources.items()}
    result=restore_archive_pair(sources,copies,expected,destination,secret)
    for k,data in before.items():
        restored=(Path(destination)/(k+".enc")).read_bytes()
        if restored!=data or decrypt(restored,secret)!=decrypt(data,secret) or Path(sources[k]).read_bytes()!=data:
            raise ValueError("Lossless archive readback failed")
    return dict(result,source_bytes_unchanged=True,plaintext_exact=True)
