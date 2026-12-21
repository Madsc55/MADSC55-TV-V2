"""Turkic-only admission proposals; no live publication or network calls."""
from collections import Counter
from v2.clear_stream_policy import encrypted, clear_verified
from v2.owner_metadata_filter import excluded_metadata, valid_stream_url
from v2.owner_metadata_filter import TURKISH_LANGUAGES
from v2.shared_url_identity import normalized_url, url_hashes, label
from v2.discovery_metadata_queue import positive_av
from v2.dedup_archive import quality
from v2.stage1_metadata_refresh import public_asset
from v2.block2_metadata_commands import edit_record, field
from channel_command_engine import grouped, key, record_url, parts_for, _retag_and_recount
from playlist_parts_manager import checksum, split_records

PROVIDERS={"github","gist","gitlab","codeberg","youtube","official_tv"}
ORIGINS={"TR","CY-NORTH","AZ","TM","KZ","UZ","KG"}
LANGUAGES={"tr","tur","az","aze","tk","tuk","kk","kaz","uz","uzb","ky","kir"}
QUERIES=("Türk TV","Türkiye canlı TV","KKTC TV","Azərbaycan TV","Türkmenistan TV","Қазақстан TV","O‘zbekiston TV","Кыргызстан TV","Türkçe IPTV")

def allowed(row,blocked, *, allow_diaspora_metadata=False):
    if blocked is None:
        raise ValueError("Authenticated exclusion index required")
    if encrypted(row) or excluded_metadata(row):
        return False
    address = row.get("url")
    if not valid_stream_url(address) or normalized_url(address) is None:
        return False
    speech_verified = row.get("speech_review_verified") is True
    language = row.get("language")
    target_speech = isinstance(language, str) and language.strip().casefold() in LANGUAGES
    if speech_verified and not target_speech:
        return False
    provider = row.get("provider")
    origin = row.get("origin")
    supported_provider = isinstance(provider, str) and (
        provider in PROVIDERS or (allow_diaspora_metadata and provider in {"public_lists", "free_tv"})
    )
    reviewed_origin = (row.get("origin_review_verified") is True
                       and isinstance(origin, str) and origin in ORIGINS)
    diaspora = (isinstance(origin, str) and len(origin) == 2 and origin.isalpha()
                and origin not in ORIGINS and speech_verified
                and isinstance(language, str) and language.strip().casefold() in TURKISH_LANGUAGES)
    return (supported_provider and not (url_hashes(address) & blocked)
            and (reviewed_origin or diaspora)
            and row.get("identity_evidence_verified") is True)


def consistent_claims(rows, blocked):
    """Quarantine conflicting URL claims as a batch, without persisting a rejection."""
    if blocked is None:
        raise ValueError("Authenticated exclusion index required")
    by_url = {}
    for row in rows:
        identity = normalized_url(row.get("url"))
        if identity is not None:
            by_url.setdefault(identity, []).append(row)
    result = []
    for claims in by_url.values():
        names = {label(row.get("name")) for row in claims}
        ids = {label(row.get("tvg_id")) for row in claims if label(row.get("tvg_id"))}
        # Separate MPTS admission has its own independent program proof.
        if (len(names) != 1 or not next(iter(names)) or len(ids) > 1
                or any(row.get("program_number") is not None or not allowed(row, blocked)
                       for row in claims)):
            continue
        result.extend(claims)
    return result


def verified(row,blocked):
    return clear_verified(row) and allowed(row,blocked) and row.get("url_sha256")==checksum(row["url"].encode()) and row["url_sha256"] in positive_av([row])

def admit(raw,candidates,blocked,expected_sha256, *, backup_raw=None):
    if checksum(raw)!=expected_sha256 or blocked is None:
        raise ValueError("Stale playlist or unavailable archive index")
    header,buckets,labels=grouped(raw)
    target=key("YEDEKLER")
    if target not in buckets:
        raise ValueError("Backup category absent")
    before=Counter(record_url(r) for rs in buckets.values() for r in rs)
    known = {normalized_url(url) for url in before}
    if backup_raw is not None:
        from v2.discover import parse_exclusion_inventory
        backup_rows = parse_exclusion_inventory(backup_raw.decode("utf-8-sig"))
        known.update(normalized_url(r["url"]) for r in backup_rows)
    added=[]
    for row in consistent_claims(candidates, blocked):
        identity = normalized_url(row.get("url"))
        if identity is None or identity in known or not verified(row,blocked):
            continue
        name=field(row["name"])
        if "," in name:
            raise ValueError("Ambiguous display name")
        rec=f'#EXTINF:-1 group-title="{labels[target]}",{name}\n{row["url"]}\n'.encode()
        buckets[target].append(rec)
        known.add(identity)
        added.append(row["url"])
    if not added:
        result=raw
    else:
        records,_=_retag_and_recount(buckets,labels)
        if Counter(map(record_url,records))!=before+Counter(added):
            raise ValueError("URL conservation failure")
        result=header+b"".join(records)
    parts,manifest=parts_for(result,checksum(raw))
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=result:
        raise ValueError("Parts mismatch")
    return result,parts,manifest,{"added":len(added),"deleted":0}

def quality_order(rows,blocked):
    """Rank only independently verified same-channel, same-region alternatives."""
    if not rows or any(not verified(r,blocked) or quality(r) is None for r in rows):
        raise ValueError("Incomplete AV/identity evidence")
    if len({(r["content_identity"],r["region_identity"]) for r in rows})!=1:
        raise ValueError("Mixed identities")
    if len({normalized_url(r["url"]) for r in rows})!=len(rows):
        raise ValueError("Duplicate URL")
    return sorted(rows,key=lambda r:(quality(r),r["url_sha256"]))

def metadata_patch(record,row,patch,blocked):
    """Apply only missing metadata from the existing independent publisher verifier."""
    if not allowed(row,blocked) or record_url(record)!=row["url"] or patch.get("record_sha256")!=checksum(record) or patch.get("url_sha256")!=checksum(row["url"].encode()):
        raise ValueError("Metadata identity mismatch")
    from v2.package2_evidence import assets
    from v2.stage1_metadata_refresh import attr
    changes=patch.get("changes",{})
    evidence=patch.get("evidence",{})
    if evidence.get("identity_evidence_verified") is not True or evidence.get("observed_channel_id")!=patch.get("channel_id"):
        raise ValueError("Unverified metadata")
    values=assets(patch["channel_id"],evidence)
    head=record.splitlines()[0].decode()
    accepted={}
    for k,v in changes.items():
        if k not in ("tvg-id","tvg-logo") or attr(head,k) or values.get(k)!=v or not v:
            raise ValueError("Unverified or nonempty metadata")
        if k=="tvg-logo" and not public_asset(v):
            raise ValueError("Unsafe logo")
        accepted[k]=v
    return edit_record(record,accepted)
