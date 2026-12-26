"""Keyed disaster-recovery drill on pinned Drive downloads in a private runner.

The source of the sealed files is always the downloaded media. The MAIN
checkout and the historical ledger are independent references, never fallbacks.
No URLs, archive content, IDs, plaintext, or credentials in the receipt.
"""
import io
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import zipfile

from v2.backup_runtime_acceptance import (decision_filter_receipt, interrupt_after_promotion,
                                          read_snapshot)
from v2.decision_memory_migrator import canonical, migrate
from v2.drive_recovery_reader import PINS, digest
from v2.package3_common_engine import unique_checkpoint_keys, decode_decisions
from v2.package5_archive_ibo import verify_archive
from v2.package6_setup_security import playlist_integrity
from v2.package7_production_proposal import historical_blocks
from v2.package8_repository_inputs import NAMES, DIRECTORY, sealed_runtime_inputs
from v2.playlist_parts_manager import ROOT
from v2.production_payload_bundle import MAX_FILE, reconcile_isolated_files
from v2.secure_archive import atomic_write, decrypt, _read_regular_bounded
from v2.step7_existing_health import existing_media_exclusions

INDEX = "v2/reports/decision-memory-20261127-index.json"
LOCK = "v2/reports/issue497-historical-exclusion-manifest.json"
QUARANTINE = "v2/archives/test001_quarantined_48.json"
HISTORY = {"before.enc", "ibo-scan-progress.enc", "fresh-observations.zip.enc", "receipt.json"}
SEALED = {(DIRECTORY / (name + ".enc")).as_posix() for name in NAMES}
MANIFEST = (DIRECTORY / "manifest.json").as_posix()
RECOVERY = SEALED | {MANIFEST, "review.json", "receipt.json"}


def document(data):
    return json.loads(data, object_pairs_hook=unique_checkpoint_keys)


def unpack(blob, pin, names):
    if len(blob) != pin["size"] or digest(blob) != pin["sha256"]:
        raise ValueError("Unexpected provider bytes")
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        members = archive.infolist()
        if (len(members) != len(names) or {e.filename for e in members} != names
                or sum(e.file_size for e in members) > MAX_FILE
                or any(e.is_dir() or e.file_size <= 0 or e.flag_bits & 1
                       or stat.S_ISLNK(e.external_attr >> 16) for e in members)):
            raise ValueError("Unexpected recovery members")
        # No extraction of paths supplied by the ZIP. Reading each complete
        # member also checks the CRC.
        return {name: archive.read(name) for name in names}


def checked_downloads(folder):
    receipt = document(_read_regular_bounded(folder / "downloads.json", 4096))
    if not isinstance(receipt, dict) or set(receipt) != set(PINS):
        raise ValueError("Incomplete Drive downloads")
    for kind, pin in PINS.items():
        row = receipt[kind]
        if (not isinstance(row, dict) or type(row.get("both_revisions_kept_verified_here")) is not bool
                or row.get("head_before_after_equal") is not True
                or row != {"revision_sha256": pin["revision"], "zip_sha256": pin["sha256"],
                           "bytes": pin["size"], "head_before_after_equal": True,
                           "both_revisions_kept_verified_here": row["both_revisions_kept_verified_here"]}):
            raise ValueError("Drive readback binding failed")
    return receipt


def inputs(root, folder):
    downloads = checked_downloads(folder)
    current, history = (unpack(_read_regular_bounded(folder / (kind + ".zip"), PINS[kind]["size"]),
                               PINS[kind], names)
                        for kind, names in (("recovery", RECOVERY), ("history", HISTORY)))
    index = document(_read_regular_bounded(root / INDEX, 65536))
    summary = document(current["receipt.json"])
    reference, pins, count = read_snapshot(root)
    if (index["artifact_zip_sha256"] != PINS["history"]["sha256"]
            or document(history["receipt.json"]) != index["receipt"]
            or digest(history["before.enc"]) != index["receipt"]["source_checkpoint_sha256"]
            or summary["sealed_sha256"] != pins or summary["historical_28844_import_verified"] is not True
            or summary["archive_records"] != [257, 23] or count != 18058
            or any(current[p] != reference[p] for p in SEALED)
            or current[MANIFEST] != _read_regular_bounded(root / MANIFEST, 4096)):
        raise ValueError("External backup and MAIN reference disagree")
    # Explicitly drop all three reference ciphertexts before building a runtime.
    files = {path: data for path, data in reference.items() if path not in SEALED}
    files.update({path: current[path] for path in SEALED | {MANIFEST}})
    files.update({"history/" + name: data for name, data in history.items()})
    for path in ("v2/ibo_authorized_change.json", "YEDEKLER_PLAYLISTESI.m3u8", QUARANTINE, LOCK):
        files[path] = _read_regular_bounded(root / path, MAX_FILE)
    return files, downloads, summary


def exact_files(path, files):
    if playlist_integrity(path) != playlist_integrity(ROOT):
        raise ValueError("Recovered canonical inventory mismatch")
    result = {}
    for name in files:
        p = path / name
        info = p.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o600):
            raise ValueError("Non-private recovery payload")
        result[name] = _read_regular_bounded(p, MAX_FILE)
    return result


def authenticate(path, source, temp, secret, expected):
    clean = {"V2_ARCHIVE_PASSPHRASE": secret}
    env, deleted, dedup, decisions = sealed_runtime_inputs(path, clean)
    records = [verify_archive(kind, blob, expected["sealed_sha256"][kind], secret)["entries"]
               for kind, blob in zip(NAMES[:2], (deleted, dedup))]
    if records != [257, 23] or len(decisions) != 152:
        raise ValueError("Incomplete authenticated archive or decision count")
    print("Both restored archives decrypted and verified", flush=True)
    history = path / "history"
    receipt = document(_read_regular_bounded(history / "receipt.json", 65536))
    if not decrypt(_read_regular_bounded(history / "before.enc", MAX_FILE), secret):
        raise ValueError("Empty historical baseline")
    encrypted = _read_regular_bounded(path / DIRECTORY / (NAMES[2] + ".enc"), MAX_FILE)
    ledger, replay = migrate(_read_regular_bounded(history / "ibo-scan-progress.enc", MAX_FILE),
                             encrypted, _read_regular_bounded(history / "fresh-observations.zip.enc", MAX_FILE),
                             secret, receipt=receipt, decision_sha256=expected["sealed_sha256"][NAMES[2]])
    if (replay["historical_rows"] != 28844 or replay["historical_positive_rows"] != 8696
            or replay["normalized_rejections_added"] != 0 or decode_decisions(ledger, secret) != decisions
            or any(replay[k] != expected[k] for k in (
                "decision_plaintext_sha256", "historical_checkpoint_sha256",
                "historical_observations_sha256", "historical_rows", "result_rejections"))):
        raise ValueError("Decision migration changed runtime semantics")
    print("Authenticated historical replay matches the permanent runtime ledger", flush=True)
    if _read_regular_bounded(temp / "package7-locked/manifest.json", MAX_FILE) != _read_regular_bounded(path / LOCK, MAX_FILE):
        raise ValueError("Pinned historical protection changed")
    live = existing_media_exclusions(source, temp, clean)
    recovered = existing_media_exclusions(path, temp, clean)
    if live != recovered or recovered != historical_blocks(source, temp) | set(decisions):
        raise ValueError("Step 7 runtime exclusions changed after recovery")
    filters = decision_filter_receipt(deleted, dedup, env, path)
    if (filters["read_only_runtime_filter_accepted"] is not True
            or filters["archive_occurrences"] != sum(records)
            or filters["decision_filter_rejected_occurrences"] != sum(records)
            or filters["isolated_candidate_pool_preblock"] <= 0
            or filters["isolated_candidate_pool_preblock"] != filters["isolated_candidate_pool_decision_rejected"]
            or filters["current_production_pool_escaped_archive_records"] != 0):
        raise ValueError("Unverified runtime filtering")
    return {"archive_counts": records, "decisions": len(decisions),
            "historical_rows": replay["historical_rows"], "new_rejections": 0,
            "runtime_exclusions_equal": True, "step7_exclusions": len(live),
            "accepted_from_archives": 0, "archive_occurrences_filtered": sum(records),
            "isolated_candidates_filtered": filters["isolated_candidate_pool_decision_rejected"]}


def recovery(mode, root, temp, env):
    folder, target = temp / "owner-drive-inputs", temp / "owner-drive-runtime"
    files, downloads, expected = inputs(root, folder)
    def verify(path):
        return exact_files(path, files)
    marker = folder / "interruption.json"
    if mode == "stage":
        exit_code = interrupt_after_promotion(target, files, verify)
        if verify(target) != files:
            raise ValueError("Incomplete recovery after atomic promotion")
        atomic_write(marker, canonical({"exit": exit_code, "inode": target.stat().st_ino,
                                        "device": target.stat().st_dev}))
        return
    if mode != "resume":
        raise ValueError("Unknown recovery phase")
    interrupted = document(_read_regular_bounded(marker, 1024))
    if interrupted != {"exit": -signal.SIGKILL, "inode": target.stat().st_ino, "device": target.stat().st_dev}:
        raise ValueError("Wrong promotion after interruption")
    result = reconcile_isolated_files(target, files, verify)
    if result["rewritten"] or result["files"] != len(files):
        raise ValueError("Unexpected repair on restart")
    print("Recovered the exact atomic promotion in a fresh process", flush=True)
    runtime = authenticate(target, root, temp, env["V2_ARCHIVE_PASSPHRASE"], expected)
    if (inputs(root, folder) != (files, downloads, expected) or verify(target) != files
            or target.stat().st_ino != interrupted["inode"]):
        raise ValueError("Source or recovered files changed")
    receipt = {"schema": "v2-direct-drive-readback-1", "run": int(env["GITHUB_RUN_ID"]),
               "commit": env["GITHUB_SHA"], "downloads": downloads, "runtime": runtime,
               "files": len(files), "parts": 22, "records": 18058, "child_exit": interrupted["exit"],
               "direct_keyed_drive_restore": True, "all_bytes_identical": True,
               "runtime_restarted": True, "publication_authorized": False,
               "source_changed": False, "discovery": False, "production_service_interrupted": False,
               "private_fernet_vault_restored": False}
    atomic_write(temp / "direct-drive-recovery.json", canonical(receipt))
    print("Direct keyed Drive restore and lossless production-input restart verified", flush=True)


def main():
    os.umask(0o077)
    temp = Path(os.environ["RUNNER_TEMP"])
    if (not temp.is_absolute() or any(p.is_symlink() for p in (temp, *temp.parents))
            or temp.resolve().is_relative_to(ROOT) or os.environ["GITHUB_REPOSITORY"] != "Madsc55/MADSC55-TV-V2"
            or os.environ["GITHUB_REF"] != "refs/heads/main" or os.environ["GITHUB_EVENT_NAME"] != "push"
            or os.environ["GITHUB_ACTOR"] != "Madsc55" or os.environ["GITHUB_TRIGGERING_ACTOR"] != "Madsc55"
            or os.environ["GITHUB_RUN_ATTEMPT"] != "1" or len(sys.argv) != 2
            or subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, timeout=15).decode().strip()
            != os.environ["GITHUB_SHA"]):
        raise ValueError("Trusted MAIN checkout required")
    recovery(sys.argv[1], ROOT, temp, os.environ)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Keyed restore stopped. No production acceptance recorded.") from None
