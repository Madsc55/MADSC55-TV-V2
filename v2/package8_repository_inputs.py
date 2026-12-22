"""Build and load encrypted, revision-pinned inputs for read-only discovery."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import tempfile

from v2.channel_command_engine import record_url
from v2.decision_memory_migrator import migrate
from v2.dedup_archive import SCHEMA
from v2.discovery_archive_readiness import MAX_ARCHIVE_BYTES
from v2.package3_common_engine import unique_checkpoint_keys
from v2.package_b_readonly_acceptance import archive_coverage
from v2.playlist_parts_manager import split_records
from v2.secure_archive import atomic_write, encrypt, _read_regular_bounded

NAMES = ("DELETED_BROKEN_ARCHIVE", "DEDUP_ARCHIVE", "V2_COMMON_DECISIONS")
DIRECTORY = Path("v2/config/package8-production-inputs")
SNAPSHOTS = (
    ("archive/snapshots/cleanup_20261212/deleted_and_replaced.m3u", 257,
     "20eec668866604c6f469bd170bd7af814c4c2b7e866ad7d4177cda55b85bdd9a", 1),
    ("archive/snapshots/dedup_20261212_23/duplicates.m3u", 23,
     "be9024949c7700a365a03767a0c3a8194e97c4bb02fb409a31e2fd6772a78d4e", SCHEMA),
)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def repository_inputs(root, env):
    if env.get("V2_ARCHIVE_INPUT_MODE", "base64") != "base64":
        raise ValueError("Only sealed archive inputs are enabled; S3 is cancelled")
    folder = root / DIRECTORY
    path = folder / "manifest.json"
    if all(env.get(name + suffix) for name in NAMES for suffix in ("_B64", "_SHA256")):
        return env
    if any(p.is_symlink() for p in (folder, *folder.parents, path)):
        raise ValueError("Invalid production manifest path")
    if not path.exists():
        if folder.exists():
            raise ValueError("Incomplete production bundle")
        return env
    manifest = json.loads(_read_regular_bounded(path, 4096), object_pairs_hook=unique_checkpoint_keys)
    if (type(manifest.get("schema")) is not int or manifest["schema"] != 1
            or set(manifest) != {"schema", "sha256"} or not isinstance(manifest["sha256"], dict)
            or set(manifest["sha256"]) != set(NAMES)):
        raise ValueError("Invalid production input manifest")
    if any(env.get(k + s) for k in NAMES for s in ("_B64", "_SHA256")):
        raise ValueError("Cannot mix partial external credentials with sealed inputs")
    resolved = dict(env)
    for name in NAMES:
        key, pin = name + "_B64", name + "_SHA256"
        expected = manifest["sha256"][name]
        blob = _read_regular_bounded(folder / (name + ".enc"), MAX_ARCHIVE_BYTES)
        if digest(blob) != expected:
            raise ValueError("Repository ciphertext digest mismatch")
        resolved[key] = base64.b64encode(blob).decode("ascii")
        resolved[pin] = expected
    return resolved


def sealed_runtime_inputs(root, env):
    """Authenticate the complete current exclusion set before any eligible media.

    Legacy routes share the same exact sealed input resolver. No S3, no new
    archive or empty substitute, and no inferred publication permission.
    """
    from v2.package7_manual_discovery import archive_inputs
    from v2.package_b_readonly_acceptance import verified_decision_blob
    resolved = repository_inputs(root, env)
    deleted, dedup = archive_inputs(resolved)
    archive_coverage(deleted, dedup, resolved)
    _, decisions = verified_decision_blob(resolved)
    return resolved, deleted, dedup, decisions


def build(root, history, decisions, decision_sha, secret):
    folder = root / DIRECTORY
    if folder.exists() or folder.is_symlink():
        raise FileExistsError("Production bundle already exists")
    receipt = json.loads((root / "v2/reports/decision-memory-20261127-index.json").read_bytes())["receipt"]
    ledger, _ = migrate(_read_regular_bounded(history / "ibo-scan-progress.enc", MAX_ARCHIVE_BYTES),
                        _read_regular_bounded(decisions, MAX_ARCHIVE_BYTES),
                        _read_regular_bounded(history / "fresh-observations.zip.enc", MAX_ARCHIVE_BYTES),
                        secret, receipt=receipt, decision_sha256=decision_sha)
    blobs = {NAMES[2]: ledger}
    for name, (path, count, pin, schema) in zip(NAMES, SNAPSHOTS):
        source = _read_regular_bounded(root / path, MAX_ARCHIVE_BYTES)
        records = split_records(source)[1]
        if digest(source) != pin or len(records) != count:
            raise ValueError("Snapshot revision mismatch")
        # Snapshot membership prevents rediscovery. It never certifies dead AV.
        entries = {str(i): dict(record_b64=base64.b64encode(r).decode("ascii"),
                                record_sha256=digest(r), url_sha256=digest(record_url(r).encode()),
                                reason="HISTORICAL_SNAPSHOT", source_sha256=pin)
                   for i, r in enumerate(records, 1)}
        blobs[name] = encrypt(json.dumps(dict(schema=schema, entries=entries)).encode(), secret)
    pins = {name: digest(blob) for name, blob in blobs.items()}
    auth = {name + "_SHA256": pin for name, pin in pins.items()}
    archive_coverage(blobs[NAMES[0]], blobs[NAMES[1]], dict(auth, V2_ARCHIVE_PASSPHRASE=secret))
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        staged = Path(tmp) / "bundle"
        staged.mkdir(mode=0o700)
        for name, blob in blobs.items():
            atomic_write(staged / (name + ".enc"), blob)
        atomic_write(staged / "manifest.json", json.dumps(dict(schema=1, sha256=pins)).encode())
        staged.rename(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", required=True, type=Path)
    parser.add_argument("--decisions", required=True, type=Path)
    parser.add_argument("--decision-sha256", required=True)
    args = parser.parse_args()
    build(Path(__file__).resolve().parents[1], args.history, args.decisions,
          args.decision_sha256, os.environ["V2_ARCHIVE_PASSPHRASE"])
