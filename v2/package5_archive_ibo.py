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
    if not isinstance(blob, bytes) or not 0 < len(blob) <= MAX_BYTES or digest(blob) != expected_sha:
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
    result = restore_independent(receipt["kind"], blob, destination,
                                 receipt["cipher_sha256"], secret)
    if result["plain_sha256"] != receipt["plain_sha256"]:
        raise ValueError("Restore plaintext digest mismatch")
    return dict(result, version_id=receipt["version_id"])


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
        for row in group:
            if row is mains[0]:
                continue
            h = digest(normalized_url(row["url"]).encode())
            new = original + ".alt." + h
            if new in used:
                raise ValueError("Generated favorite ID collision")
            used.add(new)
            changes.append({"url_sha256": h, "old_tvg_id": original, "new_tvg_id": new})
    return {"changes": changes, "playlist_modified": False, "device_verified": False}
