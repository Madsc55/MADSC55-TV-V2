"""Manual OWNER backup/restore for existing encrypted V2 archives. No AWS dependency."""
import argparse
import json
import os
from pathlib import Path
import re

from v2.package5_archive_ibo import MAX_BYTES, drive_backup, drive_restore, verify_archive, retrieve_drive_revision, materialize_archive_pair
from v2.private_source_clients import KINDS
from v2.secure_archive import _read_regular_bounded, atomic_write

ID = re.compile(r"[A-Za-z0-9_-]{1,256}")
SHA256 = re.compile(r"[0-9a-f]{64}")
RECEIPT_FIELDS = {"kind", "file_id", "revision_id", "cipher_sha256", "plain_sha256"}


def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("Invalid Drive identifier")
    return value


def verify_destination(service, folder, approved_users):
    """Do not send ciphertext into an unreviewed, public, or organization-wide folder."""
    identifier(folder)
    metadata = service.files().get(
        fileId=folder, fields="id,mimeType,trashed,driveId,ownedByMe,capabilities(canAddChildren)"
    ).execute()
    if (metadata.get("id") != folder or metadata.get("trashed") is not False
            or metadata.get("mimeType") != "application/vnd.google-apps.folder"
            or "driveId" in metadata or metadata.get("ownedByMe") is not True
            or metadata.get("capabilities", {}).get("canAddChildren") is not True):
        raise ValueError("Invalid Drive backup folder")
    verify_audience(service, folder, approved_users)


def verify_audience(service, file_id, approved_users):
    """Check all grants on the specific Drive object, including inherited ones."""
    token = None
    seen = set()
    owners = 0
    for _ in range(10):
        params = {"fileId": file_id, "pageSize": 100,
                  "fields": "nextPageToken,permissions(type,role,emailAddress,deleted)"}
        if token:
            params["pageToken"] = token
        page = service.permissions().list(**params).execute()
        if not isinstance(page.get("permissions"), list):
            raise ValueError("Drive audience could not be verified")
        for row in page["permissions"]:
            if (not isinstance(row, dict) or row.get("type") != "user"
                    or row.get("deleted", False) is not False):
                raise ValueError("Unapproved Drive folder audience")
            if row.get("role") == "owner":
                owners += 1
            elif (row.get("role") not in {"reader", "commenter", "writer"}
                  or row.get("emailAddress", "").casefold() not in approved_users):
                raise ValueError("Unapproved Drive folder audience")
        token = page.get("nextPageToken")
        if token is None:
            if owners != 1:
                raise ValueError("Drive folder ownership could not be verified")
            return
        if not isinstance(token, str) or not token.strip() or token in seen:
            raise ValueError("Invalid Drive permissions page")
        seen.add(token)
    raise ValueError("Drive audience could not be verified")


def backup(service, folder, kind, source, expected, secret, *, approved_users=(), media_upload=None):
    """Validate the independently pinned original before performing any write."""
    blob = _read_regular_bounded(Path(source), MAX_BYTES)
    verify_archive(kind, blob, expected, secret)
    approved = {u.strip().casefold() for u in approved_users if u.strip()}
    verify_destination(service, folder, approved)
    report = drive_backup(service, folder, kind, blob, secret, media_upload=media_upload)
    receipt = {k: report[k] for k in RECEIPT_FIELDS}
    identifier(receipt["file_id"])
    identifier(receipt["revision_id"])
    pinned = service.revisions().get(
        fileId=receipt["file_id"], revisionId=receipt["revision_id"],
        fields="id,size,keepForever"
    ).execute()
    if (pinned.get("id") != receipt["revision_id"] or pinned.get("keepForever") is not True
            or pinned.get("size") != str(len(blob))):
        raise ValueError("Drive retention could not be verified")
    # Folder grants can change between the preflight and the completed upload.
    uploaded = service.files().get(
        fileId=receipt["file_id"],
        fields="id,parents,ownedByMe,trashed,driveId,headRevisionId,size,sha256Checksum",
    ).execute()
    if (uploaded.get("id") != receipt["file_id"] or uploaded.get("parents") != [folder]
            or uploaded.get("ownedByMe") is not True or uploaded.get("trashed") is not False
            or "driveId" in uploaded or uploaded.get("headRevisionId") != receipt["revision_id"]
            or uploaded.get("size") != str(len(blob)) or uploaded.get("sha256Checksum") != expected):
        raise ValueError("Drive file readback mismatch")
    verify_audience(service, receipt["file_id"], approved)
    return receipt


def unique_receipt_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate Drive receipt field")
        result[key] = value
    return result


def validate_receipt(receipt, expected):
    """Validate the independent pin and archive receipt before any network I/O."""
    if (not isinstance(receipt, dict) or set(receipt) != RECEIPT_FIELDS
            or receipt["kind"] not in KINDS
            or not isinstance(expected, str) or not SHA256.fullmatch(expected)
            or receipt["cipher_sha256"] != expected
            or not isinstance(receipt["plain_sha256"], str)
            or not SHA256.fullmatch(receipt["plain_sha256"])):
        raise ValueError("Invalid or unpinned Drive backup receipt")
    identifier(receipt["file_id"])
    identifier(receipt["revision_id"])


def validate_restore_inputs(receipt, destination, expected):
    validate_receipt(receipt,expected)
    path = Path(destination)
    if path.name != receipt["kind"]+".enc" or path.resolve().is_relative_to(Path(__file__).resolve().parents[1]) or not path.parent.is_dir():
        raise ValueError("New isolated archive output required")
    if path.exists() or any(p.is_symlink() for p in (path, *path.parents)):
        raise FileExistsError("Restore destination must be new")
    return path


def restore(service, receipt, destination, expected, secret):
    """Restore the exact retained revision to a new local file; never activate it."""
    path = validate_restore_inputs(receipt, destination, expected)
    return drive_restore(service, receipt, path, secret)


def validate_pair_inputs(receipts, destination, expected):
    if not isinstance(receipts,dict) or not isinstance(expected,dict) or set(receipts)!=set(KINDS) or set(expected)!=set(KINDS):
        raise ValueError("Both independently pinned Drive receipts required")
    target=Path(destination)
    if target.exists() or any(p.is_symlink() for p in (target,*target.parents)):
        raise FileExistsError("Restore directory must be new")
    if target.resolve().is_relative_to(Path(__file__).resolve().parents[1]) or not target.parent.is_dir():
        raise ValueError("Existing isolated private parent required")
    for kind in KINDS:
        receipt=receipts[kind]
        if not isinstance(receipt,dict) or receipt.get("kind")!=kind:
            raise ValueError("Receipt type mismatch")
        validate_receipt(receipt,expected[kind])
    if len({r["file_id"] for r in receipts.values()})!=len(KINDS):
        raise ValueError("Separate Drive files required")
    return target


def restore_pair(service, receipts, destination, expected, secret):
    """Recover the existing Drive revisions as one isolated pair; never upload."""
    target=validate_pair_inputs(receipts,destination,expected)
    blobs={}
    for kind in KINDS:
        blobs[kind],_=retrieve_drive_revision(service,receipts[kind],secret)
    result=materialize_archive_pair(blobs,expected,target,secret)
    return dict(result,drive_pinned_revisions_verified=True,
                external_storage_verified=True,production_accepted=False,playlist_modified=False)


def drive_service(token):
    # No ambient credential lookup and no secrets in command-line arguments.
    import httplib2
    from google.oauth2.credentials import Credentials
    from google_auth_httplib2 import AuthorizedHttp
    from googleapiclient.discovery import build
    return build("drive", "v3", cache_discovery=False,
                 http=AuthorizedHttp(Credentials(token=token), http=httplib2.Http(timeout=30)))


def main(argv=None, *, env=None, service_factory=drive_service):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("backup", "restore", "restore-pair"))
    parser.add_argument("--archive", choices=KINDS)
    parser.add_argument("--file", type=Path, required=True,
                        help="Existing encrypted source, or a new isolated restore path")
    parser.add_argument("--receipt", type=Path, required=True,
                        help="New receipt on backup; independently retained receipt on restore")
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    try:
        if env.get("GITHUB_ACTIONS", "").lower() == "true":
            raise ValueError("OWNER local execution only")
        if args.operation=="restore-pair":
            if args.archive is not None:
                raise ValueError("Pair restore does not accept a single archive selector")
            expected={kind:env[kind+"_SHA256"] for kind in KINDS}
            secret=env["V2_ARCHIVE_PASSPHRASE"]
            if not secret or not env.get("V2_ARCHIVE_DRIVE_ACCESS_TOKEN"):
                raise ValueError("Pinned archive digests and passphrase required")
            receipts=json.loads(_read_regular_bounded(args.receipt,16384),object_pairs_hook=unique_receipt_fields)
            validate_pair_inputs(receipts,args.file,expected)
            service=service_factory(env["V2_ARCHIVE_DRIVE_ACCESS_TOKEN"])
            restore_pair(service,receipts,args.file,expected,secret)
            print("Both retained Drive archive revisions restored to one isolated directory")
            return 0
        if args.archive is None:
            raise ValueError("Select one archive")
        expected = env[args.archive + "_SHA256"]
        secret = env["V2_ARCHIVE_PASSPHRASE"]
        if not SHA256.fullmatch(expected) or not secret or not env.get("V2_ARCHIVE_DRIVE_ACCESS_TOKEN"):
            raise ValueError("Pinned archive digest and passphrase required")
        if args.operation == "backup":
            if any(p.is_symlink() for p in (args.receipt, *args.receipt.parents)):
                raise ValueError("Unsafe receipt destination")
            approved = [u.strip() for u in env.get("V2_ARCHIVE_DRIVE_APPROVED_USERS", "").split(",") if u.strip()]
            if args.receipt.exists() or not args.receipt.parent.is_dir():
                raise FileExistsError("New receipt in an existing private directory required")
            service = service_factory(env["V2_ARCHIVE_DRIVE_ACCESS_TOKEN"])
            result = backup(service, env["V2_ARCHIVE_DRIVE_FOLDER_ID"], args.archive,
                            args.file, expected, secret, approved_users=approved)
            atomic_write(args.receipt, (json.dumps(result, sort_keys=True) + "\n").encode())
            print("Google Drive backup written; independent restore not yet verified")
        else:
            receipt = json.loads(_read_regular_bounded(args.receipt, 8192), object_pairs_hook=unique_receipt_fields)
            if not isinstance(receipt, dict) or receipt.get("kind") != args.archive:
                raise ValueError("Receipt archive does not match selected archive")
            validate_restore_inputs(receipt, args.file, expected)
            service = service_factory(env["V2_ARCHIVE_DRIVE_ACCESS_TOKEN"])
            restore(service, receipt, args.file, expected, secret)
            print("Google Drive pinned revision restored to an isolated file")
        return 0
    except Exception as error:
        # Transport exceptions can contain request paths or credentials.
        print(f"Manual Drive operation failed: {type(error).__name__}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
