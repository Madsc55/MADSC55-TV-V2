"""Read-only authenticated index and decision receipt. No discovery, archive writes or publication."""
import base64
import hashlib
import json
import os
from pathlib import Path
from v2.package7_manual_discovery import archive_inputs, decode_archive
from v2.discovery_archive_readiness import verify_archives
from v2.package_a_transaction import authenticated_blocks
from v2.secure_archive import decrypt
from v2.package3_common_engine import unique_checkpoint_keys
from v2.shared_url_identity import url_hashes
from v2.channel_command_engine import record_url

def archive_coverage(deleted, dedup, env):
    secret = env["V2_ARCHIVE_PASSPHRASE"]
    report = verify_archives(deleted, dedup, deleted_sha256=env["DELETED_BROKEN_ARCHIVE_SHA256"], dedup_sha256=env["DEDUP_ARCHIVE_SHA256"], secret=secret)
    blocked = authenticated_blocks(deleted, dedup, secret)
    counts = []
    for blob in (deleted, dedup):
        doc = json.loads(decrypt(blob, secret), object_pairs_hook=unique_checkpoint_keys)
        entries = doc["entries"]
        for entry in entries.values():
            record = base64.b64decode(entry["record_b64"], validate=True)
            identities = url_hashes(record_url(record))
            if not identities or not identities <= blocked or entry["url_sha256"] not in blocked:
                raise ValueError("Archive index incomplete")
        counts.append(len(entries))
    return dict(report, archived_record_counts=counts, all_record_hashes_covered=True, legacy_hash_only_complete=False)

def decision_coverage(env):
    import re
    blob = decode_archive(env.get("V2_COMMON_DECISIONS_B64"))
    if hashlib.sha256(blob).hexdigest() != env.get("V2_COMMON_DECISIONS_SHA256"):
        raise ValueError("Decision digest mismatch")
    doc = json.loads(decrypt(blob, env["V2_ARCHIVE_PASSPHRASE"]), object_pairs_hook=unique_checkpoint_keys)
    if doc.get("schema") != "MADSC55-COMMON-DECISIONS-1" or not isinstance(doc.get("decisions"), dict) or not doc["decisions"]:
        raise ValueError("Authenticated nonempty decision memory required")
    if any(not re.fullmatch(r"[a-f0-9]{64}", k) or v != "REJECT" for k,v in doc["decisions"].items()):
        raise ValueError("Invalid decision index")
    return {"status":"AUTHENTICATED_DECISION_INDEX", "decision_count":len(doc["decisions"]), "runtime_integration_accepted":False}

def input_readiness(env, names):
    # Presence only: no values, paths, ciphertext or key material in receipts.
    return {"missing_inputs":[name for name in names if not env.get(name)],
            "input_presence_only":True}


def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted main push required")
    report = {"playlist_modified":False,"channel_discovery":False,"publication_authorized":False}
    try:
        deleted,dedup = archive_inputs(os.environ)
        report["archives"] = archive_coverage(deleted,dedup,os.environ)
    except Exception:
        report["archives"] = dict(status="MISSING_OR_UNVERIFIED_INPUT", **input_readiness(os.environ, ("DELETED_BROKEN_ARCHIVE_B64","DEDUP_ARCHIVE_B64","DELETED_BROKEN_ARCHIVE_SHA256","DEDUP_ARCHIVE_SHA256","V2_ARCHIVE_PASSPHRASE")))
    try:
        report["decisions"] = decision_coverage(os.environ)
    except Exception:
        report["decisions"] = dict(status="MISSING_OR_UNVERIFIED_INPUT", **input_readiness(os.environ, ("V2_COMMON_DECISIONS_B64","V2_COMMON_DECISIONS_SHA256","V2_ARCHIVE_PASSPHRASE")))
    (Path(os.environ["RUNNER_TEMP"])/"package-b-acceptance.json").write_text(json.dumps(report,indent=2))
if __name__ == "__main__":
    main()
