"""Package 5: private archive restore and offline IBO review. No live playlist writes."""
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from v2.secure_archive import atomic_write, decrypt, _read_regular_bounded
from v2.shared_url_identity import normalized_url, url_hashes
from v2.block2_archive_proposal import exclusion_index
from v2.block2_dedup_transaction import dead_exclusions

MAX_BYTES = 64 * 1024 * 1024
HASH = re.compile(r"[a-f0-9]{64}")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_archive(kind, blob, expected_sha, secret):
    if not isinstance(expected_sha,str) or not HASH.fullmatch(expected_sha) or not isinstance(blob, bytes) or not 0 < len(blob) <= MAX_BYTES or digest(blob) != expected_sha:
        raise ValueError("Archive digest mismatch")
    if kind == "DELETED_BROKEN_ARCHIVE":
        blocked = exclusion_index(blob, secret, all_records=True)
    elif kind == "DEDUP_ARCHIVE":
        blocked = dead_exclusions(blob, secret, all_records=True)
    else:
        raise ValueError("Unsupported archive type")
    plain = decrypt(blob, secret)
    return {"kind": kind, "cipher_sha256": expected_sha, "plain_sha256": digest(plain),
            "entries": len(json.loads(plain)["entries"]), "excluded_hashes": len(blocked)}


def restore_independent(kind, retrieved, destination, expected_sha, secret):
    path = Path(destination)
    root = Path(__file__).resolve().parents[1]
    if path.resolve().is_relative_to(root) or not path.parent.is_dir():
        raise ValueError("Isolated existing private parent required")
    if path.name != kind + ".enc" or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Unsafe restore destination")
    receipt = verify_archive(kind, retrieved, expected_sha, secret)
    atomic_write(path, retrieved)
    if _read_regular_bounded(path, MAX_BYTES) != retrieved:
        raise ValueError("Restore readback mismatch")
    return dict(receipt, isolated_restore_verified=True, external_storage_verified=False)


def s3_backup(client, bucket, prefix, kind, blob, secret):
    """Use an injected authenticated S3 client; versioning and no-clobber required."""
    sha = digest(blob)
    receipt = verify_archive(kind, blob, sha, secret)
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]", bucket) or not re.fullmatch(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*", prefix):
        raise ValueError("Invalid private S3 destination")
    if client.get_bucket_versioning(Bucket=bucket).get("Status") != "Enabled":
        raise ValueError("Versioned bucket required")
    key = prefix + "/" + kind + "/" + sha + ".enc"
    import base64
    result = client.put_object(Bucket=bucket, Key=key, Body=blob, IfNoneMatch="*",
                               ServerSideEncryption="AES256",
                               ChecksumSHA256=base64.b64encode(bytes.fromhex(sha)).decode())
    version = result.get("VersionId")
    if not isinstance(version, str) or not version or version == "null":
        raise ValueError("Missing S3 version")
    return dict(receipt, bucket=bucket, key=key, version_id=version,
                independent_restore_verified=False)


def s3_restore(client, receipt, destination, secret):
    response = client.get_object(Bucket=receipt["bucket"], Key=receipt["key"],
                                 VersionId=receipt["version_id"])
    body = response["Body"]
    try:
        if response.get("VersionId") != receipt["version_id"] or not 0 < response["ContentLength"] <= MAX_BYTES:
            raise ValueError("S3 version or size mismatch")
        blob = body.read(MAX_BYTES + 1)
        if len(blob) != response["ContentLength"]:
            raise ValueError("Truncated S3 download")
    finally:
        body.close()
    verified = verify_archive(receipt["kind"],blob,receipt["cipher_sha256"],secret)
    if verified["plain_sha256"] != receipt["plain_sha256"]:
        raise ValueError("Restore plaintext digest mismatch")
    result = restore_independent(receipt["kind"],blob,destination,receipt["cipher_sha256"],secret)
    return dict(result, version_id=receipt["version_id"])


def drive_backup(service, folder_id, kind, blob, secret, *, media_upload=None):
    """Create a new binary Drive file and pin its immutable revision for restore."""
    import io
    if not isinstance(folder_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", folder_id):
        raise ValueError("Invalid Drive folder ID")
    sha = digest(blob)
    receipt = verify_archive(kind, blob, sha, secret)
    if media_upload is None:
        from googleapiclient.http import MediaIoBaseUpload as media_upload
    upload = media_upload(io.BytesIO(blob), mimetype="application/octet-stream", resumable=True)
    file = service.files().create(
        body={"name": kind + "-" + sha + ".enc", "parents": [folder_id]},
        media_body=upload, keepRevisionForever=True, fields="id,headRevisionId,sha256Checksum,size,parents"
    ).execute()
    if (not file.get("id") or not file.get("headRevisionId") or file.get("parents") != [folder_id]
            or file.get("sha256Checksum") != sha or file.get("size") != str(len(blob))):
        raise ValueError("Drive upload receipt mismatch")
    return dict(receipt, file_id=file["id"], revision_id=file["headRevisionId"],
                independent_restore_verified=False)


def retrieve_drive_revision(service, receipt, secret):
    """Read and authenticate a retained revision without any local output."""
    revisions = service.revisions()
    params = {"fileId": receipt["file_id"], "revisionId": receipt["revision_id"]}
    revision = revisions.get(**params, fields="id,size,keepForever").execute()
    size_text = revision.get("size") if isinstance(revision, dict) else None
    if (not isinstance(size_text, str) or len(size_text) > len(str(MAX_BYTES))
            or not size_text.isascii() or not size_text.isdecimal()
            or size_text.startswith("0") or int(size_text) > MAX_BYTES
            or revision.get("id") != params["revisionId"]
            or revision.get("keepForever") is not True):
        raise ValueError("Invalid pinned Drive revision")
    size = int(size_text)
    blob = revisions.get_media(**params).execute()
    if not isinstance(blob, bytes) or len(blob) != size:
        raise ValueError("Invalid Drive revision media")
    verified = verify_archive(receipt["kind"], blob, receipt["cipher_sha256"], secret)
    if verified["plain_sha256"] != receipt["plain_sha256"]:
        raise ValueError("Restore plaintext digest mismatch")
    return blob, dict(verified, revision_id=params["revisionId"])


def drive_restore(service, receipt, destination, secret):
    blob, verified = retrieve_drive_revision(service,receipt,secret)
    result = restore_independent(receipt["kind"],blob,destination,receipt["cipher_sha256"],secret)
    return dict(result,revision_id=verified["revision_id"])


def reconcile_history(old_rows, current_rows):
    """Match exact legacy or normalized hashes, never infer identity from labels."""
    index = defaultdict(set)
    for row in current_rows:
        identity = normalized_url(row.get("url"))
        if identity:
            for h in url_hashes(row["url"]):
                index[h].add(digest(identity.encode()))
    matched, unresolved, conflicts = [], [], []
    for row in old_rows:
        h = row.get("url_sha256")
        if not isinstance(h, str) or not HASH.fullmatch(h):
            raise ValueError("Invalid historical hash")
        choices = index.get(h, set())
        if len(choices) == 1:
            matched.append({"legacy_hash": h, "normalized_hash": next(iter(choices))})
        elif choices:
            conflicts.append(h)
        else:
            unresolved.append(h)
    return {"matched": matched, "unresolved": unresolved, "conflicts": conflicts,
            "history_modified": False, "complete": not unresolved and not conflicts}


def favorite_plan(rows):
    """Allocate stable distinct IDs only for independently verified alternatives.
    Main IDs and unrelated rows remain unchanged; no EPG operation.
    """
    used = {row["tvg_id"] for row in rows if row.get("tvg_id")}
    groups = defaultdict(list)
    for row in rows:
        if row.get("tvg_id"):
            groups[row["tvg_id"]].append(row)
    changes = []
    for original, group in sorted(groups.items()):
        if len(group) < 2:
            continue
        mains = [r for r in group if r.get("primary") is True]
        identities = {normalized_url(r.get("url")) for r in group}
        if (len(mains) != 1 or None in identities or len(identities) != len(group)
                or any(r.get("identity_evidence_verified") is not True for r in group)
                or len({r.get("channel_identity") for r in group}) != 1
                or not group[0].get("channel_identity")):
            raise ValueError("Unverified favorite collision")
        from v2.owner_metadata_filter import target_channel, excluded_metadata
        if any(not target_channel(r) or excluded_metadata(r) for r in group):
            raise ValueError("Favorite collision outside target scope")
        for row in sorted(group, key=lambda r: normalized_url(r["url"])):
            if row is mains[0]:
                continue
            h = digest(normalized_url(row["url"]).encode())
            new = original + ".alt." + h
            if new in used:
                raise ValueError("Generated favorite ID collision")
            used.add(new)
            changes.append({"url_sha256": h, "old_tvg_id": original, "new_tvg_id": new})
    return {"changes": changes, "playlist_modified": False, "device_verified": False}


def restore_archive_pair(sources, retrieved, expected, destination, secret):
    """Validate both independent copies before creating an isolated directory."""
    from v2.private_source_clients import KINDS
    target=Path(destination)
    if set(sources)!=set(KINDS) or set(retrieved)!=set(KINDS) or set(expected)!=set(KINDS):
        raise ValueError("Both independent archive references required")
    if target.exists() or any(p.is_symlink() for p in (target,*target.parents)):
        raise ValueError("Restore destination must be new")
    blobs={}
    for kind in KINDS:
        src,copy=Path(sources[kind]),Path(retrieved[kind])
        if any(p.is_symlink() for p in (src,copy,*src.parents,*copy.parents)):
            raise ValueError("Symlinked independent archive input")
        if src.samefile(copy):
            raise ValueError("Independent archive copy required")
        original=_read_regular_bounded(src,MAX_BYTES)
        data=_read_regular_bounded(copy,MAX_BYTES)
        if original!=data:
            raise ValueError("Archive source/copy mismatch")
        verify_archive(kind,data,expected[kind],secret)
        blobs[kind]=data
    return materialize_archive_pair(blobs,expected,target,secret)


def materialize_archive_pair(blobs, expected, destination, secret):
    """Authenticate both ciphertexts before atomic, no-clobber promotion."""
    from v2.private_source_clients import KINDS
    from v2.production_payload_bundle import materialize_isolated_files
    if not isinstance(blobs,dict) or not isinstance(expected,dict) or set(blobs)!=set(KINDS) or set(expected)!=set(KINDS):
        raise ValueError("Both archive inputs required")
    receipts={k:verify_archive(k,blobs[k],expected[k],secret) for k in KINDS}
    files={k+".enc":blobs[k] for k in KINDS}
    def verify(staged):
        actual={k+".enc":_read_regular_bounded(staged/(k+".enc"),MAX_BYTES) for k in KINDS}
        if actual!=files:
            raise ValueError("Pair readback mismatch")
        return actual
    materialize_isolated_files(destination,files,verify)
    return {"archives":{k:dict(v,isolated_restore_verified=True) for k,v in receipts.items()},
            "pair_verified":True,"external_storage_verified":False}

def reconcile_decisions(old_rows,current_rows,decision_blob,secret):
    """Preserve historical rejections and add matched canonical hashes only."""
    from v2.secure_archive import encrypt
    def unique_object(pairs):
        result={}
        for key,value in pairs:
            if key in result:
                raise ValueError("Duplicate decision ledger key")
            result[key]=value
        return result
    doc=json.loads(decrypt(decision_blob,secret),object_pairs_hook=unique_object)
    if not isinstance(doc,dict):
        raise ValueError("Invalid decision ledger")
    if doc.get("schema")!="MADSC55-COMMON-DECISIONS-1":
        raise ValueError("Invalid decision ledger schema")
    decisions=doc.get("decisions")
    if not isinstance(decisions,dict) or any(not HASH.fullmatch(k) or v!="REJECT" for k,v in decisions.items()):
        raise ValueError("Invalid decision ledger")
    report=reconcile_history(old_rows,current_rows)
    updated=dict(decisions)
    for row in report["matched"]:
        if decisions.get(row["legacy_hash"])=="REJECT":
            updated[row["normalized_hash"]]="REJECT"
    payload=json.dumps(dict(doc,decisions=updated),sort_keys=True).encode()
    return report,encrypt(payload,secret)

def save_favorite_plan(raw,rows,expected_sha,destination,secret):
    """Persist an encrypted revision-bound plan, not a playlist or EPG mutation."""
    from v2.secure_archive import encrypt
    from v2.playlist_parts_manager import split_records
    from v2.channel_command_engine import record_url
    from v2.ibo_import_visibility_audit import record_fields
    if digest(raw)!=expected_sha:
        raise ValueError("Stale favorite plan")
    inventory={}
    for record in split_records(raw)[1]:
        attrs,_,_=record_fields(record)
        ids=attrs.get(b"tvg-id",[])
        if len(ids)>1:
            raise ValueError("Ambiguous favorite ID")
        url=normalized_url(record_url(record))
        if url in inventory:
            raise ValueError("Ambiguous favorite URL")
        inventory[url]=ids[0].decode() if ids else ""
    if len(rows)!=len(inventory) or {normalized_url(r.get("url")):r.get("tvg_id","") for r in rows}!=inventory:
        raise ValueError("Favorite inventory mismatch")
    plan=favorite_plan(rows)
    path=Path(destination)
    if path.name!="favorite-plan.enc" or any(p.is_symlink() for p in (path,*path.parents)):
        raise ValueError("Unsafe favorite plan destination")
    payload=json.dumps(dict(plan,playlist_sha256=expected_sha),sort_keys=True).encode()
    encrypted=encrypt(payload,secret)
    atomic_write(path,encrypted)
    if decrypt(_read_regular_bounded(path,MAX_BYTES),secret)!=payload:
        raise ValueError("Favorite plan readback mismatch")
    return dict(plan,playlist_sha256=expected_sha,plan_sha256=digest(encrypted))


def reconcile_archive_memory_restore(blobs, expected, secret, *, checkpoint,
                                     decisions, observations, historical_receipt,
                                     decision_sha256, drive_copies, s3_copies=None):
    """Authenticate current archive pair and historical migration in one preflight.

    Cloud copies are independently retrieved bytes supplied by the caller.
    Byte parity is not proof of cloud provenance; retain that distinction.
    No publication, network access, local writes or scheduling in this function.
    """
    from v2.private_source_clients import KINDS
    from v2.discovery_archive_readiness import verify_archives
    from v2.decision_memory_migrator import migrate
    required=set(KINDS)
    providers = {"drive": drive_copies}
    if s3_copies is not None:  # Historical dual-provider evidence, not a runtime prerequisite.
        providers["s3"] = s3_copies
    if any(not isinstance(x,dict) or set(x)!=required
           for x in (blobs,expected,*providers.values())):
        raise ValueError("Both archive inputs and both copies per configured provider required")
    archive_receipt=verify_archives(
        blobs[KINDS[0]],blobs[KINDS[1]],
        deleted_sha256=expected[KINDS[0]],dedup_sha256=expected[KINDS[1]],secret=secret)
    copies={}
    for provider,items in providers.items():
        for kind in KINDS:
            if items[kind]!=blobs[kind]:
                raise ValueError("Cloud copy byte mismatch")
            verify_archive(kind,items[kind],expected[kind],secret)
        copies[provider]={"byte_parity_verified":True,"storage_provenance_verified":False}
    if historical_receipt.get("restored_rows")!=28844:
        raise ValueError("Expected 28844 historical rows")
    encrypted, memory=migrate(checkpoint,decisions,observations,secret,
                              receipt=historical_receipt,decision_sha256=decision_sha256)
    if memory["historical_rows"]!=28844:
        raise ValueError("Historical row count mismatch")
    return encrypted,dict(archive=archive_receipt,decision_memory=memory,cloud_copies=copies,
                          migrated_cipher_sha256=digest(encrypted),production_accepted=False,
                          external_restore_verified=False,playlist_modified=False,
                          publication_authorized=False,scheduler_enabled=False)
