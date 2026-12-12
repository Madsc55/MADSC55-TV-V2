"""Offline, program-bound evidence and archive proposal primitives.

No network, playlist writes, automatic deletion or publication. Caller must
supply independently reviewed publisher evidence and authenticated ledgers.
"""
import base64
import hashlib
import json
import math
import re
import subprocess
from collections import Counter
from fractions import Fraction

from v2.package3_common_engine import unique_checkpoint_keys
from v2.shared_url_identity import normalized_url, url_hashes
from v2.shared_url_safe_probe import program_table
from v2.stage2_unified_runner import language_tracks, broadcast_label_match, packet_video_bitrate
from v2.package8_media_quality import language_observations
from v2.stage1_metadata_refresh import image_decode, normalized_label
from v2.secure_archive import encrypt, decrypt
from v2.playlist_parts_manager import checksum, split_records, category
from v2.channel_command_engine import record_url, record_name
from v2.dedup_archive import SCHEMA
from v2.turkic_auto_pipeline import require_owner

HASH = re.compile(r"[0-9a-f]{64}")

def valid_program(number):
    return type(number) is int and 1 <= number <= 65535

def program_key(url, number):
    identity = normalized_url(url)
    if not identity or not valid_program(number):
        raise ValueError("Invalid program identity")
    return checksum(("MPTS1\n"+identity+"\n"+str(number)).encode())

def record_program(record):
    values = re.findall(rb"(?im)^#EXTVLCOPT:program=([^\r\n]*)", record)
    if len(values)!=1 or not re.fullmatch(rb"[0-9]{1,5}",values[0]):
        return None
    n=int(values[0])
    return n if valid_program(n) else None

def measure_program(data, number, *, runner=subprocess.run):
    if not valid_program(number) or not 0<len(data)<=3_000_000:
        raise ValueError("Invalid local sample")
    def probe(args):
        p=runner(["/usr/bin/ffprobe","-v","error","-protocol_whitelist","pipe",
                  "-f","mpegts","-select_streams",f"p:{number}:v:0",*args,
                  "-of","json","pipe:0"],input=data,stdout=subprocess.PIPE,
                 stderr=subprocess.DEVNULL,timeout=30,check=False)
        if p.returncode or len(p.stdout)>8_000_000:
            return {}
        return json.loads(p.stdout)
    streams=probe(["-show_streams"]).get("streams",[])
    if len(streams)!=1 or streams[0].get("codec_type")!="video":
        return {}
    v=streams[0]
    def positive(value):
        try:
            return max(0,int(value))
        except (ValueError,TypeError,OverflowError):
            return 0
    try:
        fps=float(Fraction(v.get("avg_frame_rate","0/1")))
        if not math.isfinite(fps) or not 0<fps<=240:
            fps=0
    except (ValueError,TypeError,ZeroDivisionError,OverflowError):
        fps=0
    bitrate=packet_video_bitrate(probe(["-show_packets","-show_entries",
        "packet=dts_time,duration_time,size"]).get("packets",[]))
    return dict(width=positive(v.get("width")),height=positive(v.get("height")),
                fps=fps,video_bitrate=bitrate,
                bitrate_method="video_packet_bytes_per_observed_second" if bitrate else "unavailable")

def observe_program(data, number, exe, model, *, runner=subprocess.run, transcriber=None):
    if not valid_program(number) or not 0<len(data)<=3_000_000:
        raise ValueError("Invalid local sample")
    matches=[p for p in program_table(data) if p["program_number"]==number]
    if len(matches)!=1:
        return {"program_number":number,"status":"PROGRAM_UNVERIFIED"}
    # Remux ONLY the selected program to a local pipe before any ASR/OCR/cue
    # decoding. No network protocol and no optional map fallback.
    p=runner([str(exe),"-nostdin","-hide_banner","-loglevel","error",
              "-protocol_whitelist","pipe","-f","mpegts","-i","pipe:0",
              "-map",f"0:p:{number}","-c","copy","-f","mpegts","pipe:1"],
             input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
             timeout=30,check=False)
    if p.returncode or not 0<len(p.stdout)<=6_000_000:
        return {"program_number":number,"status":"PROGRAM_REMUX_UNAVAILABLE"}
    observation=language_tracks(p.stdout,"mpegts",exe,model,runner,transcriber)
    ocr=observation.get("ocr",{})
    text=ocr.pop("_identity_text","")
    sample=dict(capture_status="CAPTURED",sample_sha256=checksum(data),
                asr_tracks=observation.get("asr_tracks",[]),
                webvtt_tracks=observation.get("webvtt_tracks",[]))
    return dict(program_number=number,status="PROGRAM_OBSERVED",
                sample_sha256=checksum(data),program_sample_sha256=checksum(p.stdout),
                language=language_observations([sample]),measurements=measure_program(data,number,runner=runner),
                branding_text=text,publication_authorized=False)

def verify_name_logo(url, number, observations, publisher, logo_bytes=None, *, decode_logo=image_decode):
    """Review independently supplied exact-program publisher evidence, not URL-only claims."""
    identity=program_key(url,number)
    name=publisher.get("name")
    labels=publisher.get("labels")
    result=dict(program_key=identity,identity_verified=False,logo_verified=False)
    if (publisher.get("program_key")!=identity or publisher.get("publisher_program_verified") is not True
            or not isinstance(name,str) or not name.strip()
            or not isinstance(labels,list) or not all(isinstance(s,str) for s in labels)
            or normalized_label(name) not in {normalized_label(x) for x in labels}
            or not isinstance(publisher.get("page_sha256"),str) or not HASH.fullmatch(publisher["page_sha256"])):
        return result
    matched = [o for o in observations
             if o.get("program_number")==number and o.get("status")=="PROGRAM_OBSERVED"
             and isinstance(o.get("sample_sha256"),str) and HASH.fullmatch(o["sample_sha256"])
             and isinstance(o.get("program_sample_sha256"), str) and HASH.fullmatch(o["program_sample_sha256"])
             and broadcast_label_match(o.get("branding_text",""),labels)]
    samples = {o["sample_sha256"] for o in matched}
    if len(samples)<2 or len({o["program_sample_sha256"] for o in matched}) < 2:
        return result
    result.update(identity_verified=True,name=name,branding_samples=len(samples))
    if (isinstance(logo_bytes,bytes) and 0<len(logo_bytes)<=4_000_000
            and publisher.get("official_logo_program_verified") is True
            and publisher.get("logo_sha256")==checksum(logo_bytes)):
        try:
            decode_logo(logo_bytes)
            result.update(logo_verified=True,logo_sha256=checksum(logo_bytes))
        except Exception:
            pass
    return result

def archive_indexes(deleted,dedup,secret):
    """Read both encrypted ledgers; retain all old URL blocks, isolate explicit program entries."""
    if not deleted or not dedup or not secret:
        raise ValueError("Both archives required")
    whole,programs=set(),set()
    for cipher,schema in ((deleted,1),(dedup,SCHEMA)):
        doc=json.loads(decrypt(cipher,secret), object_pairs_hook=unique_checkpoint_keys)
        if doc.get("schema")!=schema or not isinstance(doc.get("entries"),dict):
            raise ValueError("Invalid ledger")
        policy=doc.get("stream_policy_blocks",{})
        if not isinstance(policy,dict) or any(not HASH.fullmatch(h) or r!="ENCRYPTED_STREAM" for h,r in policy.items()):
            raise ValueError("Invalid policy")
        if policy and doc.get("stream_policy_url_identity_version")!=1:
            raise ValueError("Unverified normalized policy")
        whole.update(policy)
        for e in doc["entries"].values():
            record=base64.b64decode(e["record_b64"],validate=True)
            url=record_url(record)
            hashes=url_hashes(url)
            if not hashes or checksum(record)!=e["record_sha256"] or checksum(url.encode())!=e["url_sha256"]:
                raise ValueError("Archive integrity mismatch")
            if e.get("scope")=="PROGRAM":
                k=program_key(url,record_program(record))
                if e.get("program_key")!=k:
                    raise ValueError("Program archive mismatch")
                programs.add(k)
            else:
                whole.update(hashes)
    return whole,programs

def blocked_program(url,number,indexes):
    whole,programs=indexes
    if not normalized_url(url):
        return True
    if url_hashes(url)&whole:
        return True
    if not valid_program(number):
        return True
    return program_key(url,number) in programs

def archive_program_proposal(raw,spec,identity,deleted,dedup,secret):
    """Prepare encrypted ledger and exact remaining records in memory only.

    The legacy URL-level transaction cannot consume this proposal until
    program-level exclusion readers and publication validation are integrated.
    """
    require_owner(spec)
    if spec.get("expected_sha256")!=checksum(raw):
        raise ValueError("Stale request")
    indexes=archive_indexes(deleted,dedup,secret)
    header,records=split_records(raw)
    pos=spec.get("position")
    if type(pos) is not int or not 1<=pos<=len(records):
        raise ValueError("Invalid selection")
    record=records[pos-1]
    url=record_url(record)
    number=record_program(record)
    k=program_key(url,number)
    if (spec.get("record_sha256")!=checksum(record) or identity.get("program_key")!=k
            or identity.get("identity_verified") is not True
            or normalized_label(identity.get("name",""))!=normalized_label(record_name(record))
            or blocked_program(url,number,indexes)):
        raise ValueError("Unverified selection")
    siblings=[r for r in records if normalized_url(record_url(r))==normalized_url(url)]
    if any(record_program(r) is None for r in siblings):
        raise ValueError("Ambiguous shared URL")
    reason=spec.get("reason")
    if reason=="OWNER_DELETED":
        if sum(record_program(r)==number for r in siblings)!=1:
            raise ValueError("Ambiguous program occurrence")
        cipher,schema=deleted,1
    elif reason=="EXACT_PROGRAM_COPY":
        if sum(r==record for r in siblings)<2:
            raise ValueError("No exact surviving copy")
        cipher,schema=dedup,SCHEMA
    else:
        raise ValueError("Unsupported reason")
    doc=json.loads(decrypt(cipher,secret), object_pairs_hook=unique_checkpoint_keys)
    doc["entries"][checksum(raw)+":"+str(pos)]=dict(
        record_b64=base64.b64encode(record).decode(),record_sha256=checksum(record),
        url_sha256=checksum(url.encode()),program_key=k,scope="PROGRAM",reason=reason,
        category=category(record),name=record_name(record))
    payload=json.dumps(doc,sort_keys=True).encode()
    encrypted=encrypt(payload,secret)
    if decrypt(encrypted,secret)!=payload:
        raise ValueError("Archive roundtrip failure")
    remaining=records[:pos-1]+records[pos:]
    if not remaining:
        raise ValueError("Cannot remove entire playlist")
    return dict(remaining_records=remaining,encrypted_archive=encrypted,archive_schema=schema,
                removed_program_key=k,publication_authorized=False,playlist_modified=False)


def prepare_scoped_archive(raw,spec,identity,archives,secret):
    """Build a bounded program archive proposal; not a publication receipt."""
    from v2.channel_command_engine import grouped,key,_retag_and_recount,parts_for
    header,records=split_records(raw)
    pos=spec.get("position")
    if type(pos) is not int or not 1<=pos<=len(records):
        raise ValueError("Invalid program occurrence")
    proposal=archive_program_proposal(raw,spec,identity,archives.get("deleted"),archives.get("dedup"),secret)
    group=key(category(records[pos-1]))
    _,buckets,labels=grouped(header+b"".join(proposal["remaining_records"]))
    rebuilt,_=_retag_and_recount(buckets,labels,groups={group})
    expected=Counter((record_url(r),record_program(r),record_name(r)) for r in proposal["remaining_records"])
    if Counter((record_url(r),record_program(r),record_name(r)) for r in rebuilt)!=expected:
        raise ValueError("Program conservation failure")
    result=header+b"".join(rebuilt)
    updated=dict(archives)
    updated["deleted" if proposal["archive_schema"]==1 else "dedup"]=proposal["encrypted_archive"]
    archive_indexes(updated["deleted"],updated["dedup"],secret)
    parts,manifest=parts_for(result,checksum(raw))
    return dict(result=result,parts=parts,manifest=manifest,archives=updated,
                publication_authorized=False)


def verified_program_candidates(rows, existing, indexes, proofs):
    """Select separately verified program claims for review, not automatic publication."""
    rows=list(rows)
    occupied=set()
    ambiguous=set()
    for row in existing:
        url=normalized_url(row.get("url"))
        number=row.get("program_number")
        if url:
            if valid_program(number):
                occupied.add(program_key(url,number))
            else:
                ambiguous.add(url)
    accepted={}
    conflicts=set()
    claims={}
    from v2.owner_metadata_filter import excluded_metadata,target_channel
    for row in rows:
        url=normalized_url(row.get("url"))
        number=row.get("program_number")
        if not url or not valid_program(number):
            continue
        k=program_key(url,number)
        signature=(normalized_label(row.get("name","")),row.get("tvg_id"))
        if k in claims and claims[k]!=signature:
            conflicts.add(k)
        claims[k]=signature
        if excluded_metadata(row) or not target_channel(row):
            conflicts.add(k)
    from v2.owner_metadata_filter import excluded_metadata,target_channel
    for row in rows:
        url=normalized_url(row.get("url"))
        number=row.get("program_number")
        if not url or url in ambiguous or not valid_program(number) or blocked_program(url,number,indexes):
            continue
        k=program_key(url,number)
        proof=proofs.get(k,{})
        if k in occupied or k in conflicts or excluded_metadata(row) or not target_channel(row):
            continue
        if (proof.get("program_key")!=k or proof.get("identity_verified") is not True
                or proof.get("logo_verified") is not True or proof.get("distribution_rights_verified") is not True
                or proof.get("clear_stream_verified") is not True
                or normalized_label(proof.get("name",""))!=normalized_label(row.get("name",""))):
            continue
        if k in accepted and accepted[k].get("tvg_id")!=row.get("tvg_id"):
            conflicts.add(k)
        accepted[k]=dict(row,program_key=k,publication_authorized=False)
    return [row for k,row in accepted.items() if k not in conflicts]


def prepare_program_admission(raw, backup_raw, rows, proofs, archives, secret, spec):
    """OWNER-bound in-memory proposal, never a production publication authorization."""
    require_owner(spec)
    if spec.get("expected_sha256")!=checksum(raw) or not isinstance(backup_raw,bytes):
        raise ValueError("Stale revision or missing backup")
    from v2.discover import parse_inventory
    from v2.channel_command_engine import grouped,key,_retag_and_recount,parts_for
    from v2.package4_owner_metadata import clean_new_name
    from v2.stage1_metadata_refresh import public_asset
    from v2.package_a_transaction import protected_group
    indexes=archive_indexes(archives.get("deleted"),archives.get("dedup"),secret)
    existing=[]
    for data in (raw,backup_raw):
        parse_inventory(data.decode("utf-8-sig"))
        for rec in split_records(data)[1]:
            existing.append(dict(url=record_url(rec),program_number=record_program(rec)))
    accepted=verified_program_candidates(rows,existing,indexes,proofs)
    header,buckets,labels=grouped(raw)
    target=key("YEDEKLER")
    if target not in buckets:
        raise ValueError("YEDEKLER missing")
    added=[]
    for row in accepted:
        proof=proofs[row["program_key"]]
        logo=proof.get("logo")
        if proof.get("independent_av_verified") is not True or not public_asset(logo):
            continue
        name=clean_new_name(row["name"])
        if any(c in logo for c in ('"', "\\", "\n", "\r")):
            raise ValueError("Invalid logo")
        record=(f'#EXTINF:-1 tvg-logo="{logo}" group-title="{labels[target]}",{name}\n'
                f'#EXTVLCOPT:program={row["program_number"]}\n{row["url"]}\n').encode()
        buckets[target].append(record)
        added.append(row["program_key"])
    if added:
        rebuilt,_=_retag_and_recount(buckets,labels,groups={target})
        result=header+b"".join(rebuilt)
        before=Counter((record_url(r),record_program(r),record_name(r)) for r in split_records(raw)[1])
        after=Counter((record_url(r),record_program(r),record_name(r)) for r in split_records(result)[1])
        if before-after or sum(after.values())!=sum(before.values())+len(added):
            raise ValueError("Program admission conservation failure")
        if [r for r in split_records(raw)[1] if protected_group(category(r))]!=[r for r in split_records(result)[1] if protected_group(category(r))]:
            raise ValueError("Protected records changed")
    else:
        result=raw
    parts,manifest=parts_for(result,checksum(raw))
    return dict(result=result,parts=parts,manifest=manifest,added_programs=added,
                publication_authorized=False,playlist_modified=False)


def prepare_verified_program_measurements(url, samples, number, exe, model, *,
                                          expected_sample_hashes, runner=subprocess.run,
                                          transcriber=None):
    """Bind two independent local captures to one exact program before review.

    Returns evidence only; never authorizes publication or archive mutation.
    """
    if not valid_program(number) or not isinstance(samples, (list, tuple)) or len(samples) != 2:
        raise ValueError("Two selected-program captures required")
    if any(not isinstance(data, bytes) or not 0 < len(data) <= 3_000_000 for data in samples):
        raise ValueError("Invalid local capture")
    hashes = [checksum(data) for data in samples]
    if hashes != expected_sample_hashes or len(set(hashes)) != 2:
        raise ValueError("Independent capture digest mismatch")
    observations = []
    for data, digest in zip(samples, hashes):
        row = observe_program(data, number, exe, model, runner=runner, transcriber=transcriber)
        if (row.get("status") != "PROGRAM_OBSERVED" or row.get("program_number") != number
                or row.get("sample_sha256") != digest
                or not isinstance(row.get("program_sample_sha256"), str)
                or not HASH.fullmatch(row["program_sample_sha256"])
                or row.get("publication_authorized") is not False):
            raise ValueError("Selected program measurement incomplete")
        observations.append(row)
    if len({r.get("program_sample_sha256") for r in observations}) != 2:
        raise ValueError("Independent program samples required")
    return {"program_key": program_key(url, number), "observations": observations,
            "publication_authorized": False, "production_accepted": False}


def prepare_authenticated_program_archive(raw, spec, identity, archives, secret, *,
                                          expected_archive_hashes, locked_inventory):
    """Production-input preflight for an isolated, exact program archive proposal.

    Both original archive ciphertexts must match independently reviewed digests.
    The existing transaction path protects foreign records and historical blocks.
    No filesystem or publication permission is granted by this receipt.
    """
    from v2.package_a_transaction import prepare_transaction
    if spec.get("action") != "program_archive":
        raise ValueError("Explicit program archive action required")
    if not isinstance(expected_archive_hashes, dict) or set(expected_archive_hashes) != {"deleted", "dedup"}:
        raise ValueError("Both reviewed archive digests required")
    if not isinstance(archives, dict):
        raise ValueError("Both archives required")
    # The legacy whole-URL verifier deliberately rejects program-scoped entries.
    # Verify exact ciphertext digests here, then use the program-aware reader.
    from v2.discovery_archive_readiness import MAX_ARCHIVE_BYTES
    for kind in ("deleted", "dedup"):
        blob, digest = archives.get(kind), expected_archive_hashes[kind]
        if (not isinstance(blob, bytes) or not 0 < len(blob) <= MAX_ARCHIVE_BYTES
                or not isinstance(digest, str) or not HASH.fullmatch(digest)
                or checksum(blob) != digest):
            raise ValueError("Archive digest mismatch")
    archive_indexes(archives["deleted"], archives["dedup"], secret)
    result, parts, manifest, updated = prepare_transaction(
        raw, spec, secret, archives, [identity], locked_inventory=locked_inventory)
    return {"result": result, "parts": parts, "manifest": manifest, "archives": updated,
            "base_sha256": checksum(raw), "result_sha256": checksum(result),
            "publication_authorized": False, "production_accepted": False}
