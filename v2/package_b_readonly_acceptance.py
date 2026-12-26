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
from v2.package3_common_engine import decode_decisions, unique_checkpoint_keys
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
    _, decisions = verified_decision_blob(env)
    return {"status": "AUTHENTICATED_DECISION_INDEX", "decision_count": len(decisions),
            "runtime_integration_accepted": False}

def verified_decision_blob(env):
    """Only the current authenticated runtime format may be staged."""
    blob = decode_archive(env.get("V2_COMMON_DECISIONS_B64"))
    if hashlib.sha256(blob).hexdigest() != env.get("V2_COMMON_DECISIONS_SHA256"):
        raise ValueError("Decision digest mismatch")
    decisions = decode_decisions(blob, env["V2_ARCHIVE_PASSPHRASE"])
    if not decisions:
        raise ValueError("Authenticated nonempty decision memory required")
    return blob, decisions


def decision_runtime_roundtrip(env):
    """Test actual runtime reader in isolated temporary storage, never the live ledger."""
    import tempfile
    from v2.package3_common_engine import load_decisions
    from v2.secure_archive import atomic_write
    blob, expected = verified_decision_blob(env)
    with tempfile.TemporaryDirectory(prefix="decision-runtime-") as directory:
        path = Path(directory) / "common-decisions.enc"
        atomic_write(path, blob)
        restored = load_decisions(path, env["V2_ARCHIVE_PASSPHRASE"])
        if restored != expected:
            raise ValueError("Runtime decision readback mismatch")
    return {"status": "ISOLATED_RUNTIME_READBACK_VERIFIED",
            "decision_count": len(expected), "historical_28844_import_verified": False,
            "runtime_integration_accepted": False, "discovery_ran": False}


def input_readiness(env, names):
    # Presence only: no values, paths, ciphertext or key material in receipts.
    return {"missing_inputs":[name for name in names if not env.get(name)],
            "input_presence_only":True}


def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted main push required")
    from v2.package8_repository_inputs import repository_inputs
    inputs = repository_inputs(Path(__file__).resolve().parents[1], os.environ)
    report = {"playlist_modified":False,"channel_discovery":False,"publication_authorized":False}
    try:
        deleted,dedup = archive_inputs(inputs)
        report["archives"] = archive_coverage(deleted,dedup,inputs)
    except Exception:
        report["archives"] = dict(status="MISSING_OR_UNVERIFIED_INPUT", **input_readiness(inputs, ("DELETED_BROKEN_ARCHIVE_B64","DEDUP_ARCHIVE_B64","DELETED_BROKEN_ARCHIVE_SHA256","DEDUP_ARCHIVE_SHA256","V2_ARCHIVE_PASSPHRASE")))
    try:
        report["decisions"] = decision_coverage(inputs)
    except Exception:
        report["decisions"] = dict(status="MISSING_OR_UNVERIFIED_INPUT", **input_readiness(inputs, ("V2_COMMON_DECISIONS_B64","V2_COMMON_DECISIONS_SHA256","V2_ARCHIVE_PASSPHRASE")))
        readback_status = "NOT_ATTEMPTED_UNVERIFIED_INPUT"
    else:
        try:
            report["decision_runtime_readback"] = decision_runtime_roundtrip(inputs)
        except Exception:
            readback_status = "ISOLATED_RUNTIME_READBACK_UNVERIFIED"
        else:
            readback_status = None
    if readback_status is not None:
        report["decision_runtime_readback"] = {
            "status": readback_status,
            "historical_28844_import_verified": False,
            "runtime_integration_accepted": False,
            "discovery_ran": False,
        }
    root=Path(__file__).resolve().parents[1]
    if report["archives"].get("status")=="ARCHIVE_INPUTS_AUTHENTICATED":
        from v2.backup_runtime_acceptance import decision_filter_receipt,post_promotion_recovery
        if readback_status is None:
            try:
                report["decision_runtime_filter"]=decision_filter_receipt(deleted,dedup,inputs,root)
            except Exception:
                report["decision_runtime_filter"]={"status":"AUTHENTICATED_RUNTIME_FILTER_UNVERIFIED",
                                                   "runtime_integration_accepted":False}
        try:
            report["post_promotion_recovery"]=post_promotion_recovery(root)
        except Exception:
            report["post_promotion_recovery"]={"status":"REAL_PAYLOAD_POST_PROMOTION_RESTART_UNVERIFIED",
                                                "real_live_production_interruption_accepted":False}
    (Path(os.environ["RUNNER_TEMP"])/"package-b-acceptance.json").write_text(json.dumps(report,indent=2))
if __name__ == "__main__":
    main()
