"""Owner-only manual discovery with authenticated exclusion inputs.

No publisher credentials, private snapshots or archive contents are exported.
Publication is deliberately not enabled by this read-only workflow.
"""
import base64
import binascii
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from v2.discovery_archive_readiness import verify_archives, MAX_ARCHIVE_BYTES
from v2.secure_archive import atomic_write

REPO = "Madsc55/MADSC55-TV-V2"


def require_owner_context(env, state):
    expected = {"GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF": "refs/heads/main",
                "GITHUB_REPOSITORY": REPO, "GITHUB_ACTOR": "Madsc55",
                "GITHUB_TRIGGERING_ACTOR": "Madsc55"}
    if any(env.get(k) != v for k, v in expected.items()):
        raise ValueError("OWNER manual main dispatch required")
    plan = state["owner_system_first_plan_20261208"]
    if plan.get("channel_search_enabled") is not True or plan.get("section2_enabled") is not True:
        raise ValueError("OWNER system-first hold: no live discovery or media until explicit release")
    if (plan.get("owner_section2_authorized") is not True
            or plan.get("owner_authorized_package") != 7
            or plan.get("scheduler_enabled") is not False):
        raise ValueError("Paket 7 authorization unavailable")


def decode_archive(value):
    if not isinstance(value, str) or not value or len(value) > (MAX_ARCHIVE_BYTES + 2)//3*4:
        raise ValueError("Missing or oversized archive input")
    try:
        return base64.b64decode(value, validate=True)
    except (ValueError, binascii.Error):
        raise ValueError("Invalid archive encoding") from None


def archive_inputs(env):
    mode = env.get("V2_ARCHIVE_INPUT_MODE", "base64")
    if mode == "s3":
        from v2.private_source_clients import load_s3_archives
        return load_s3_archives(env)
    if mode != "base64":
        raise ValueError("Unknown archive input mode")
    deleted = decode_archive(env.get("DELETED_BROKEN_ARCHIVE_B64"))
    dedup = decode_archive(env.get("DEDUP_ARCHIVE_B64"))
    verify_archives(deleted, dedup,
                    deleted_sha256=env.get("DELETED_BROKEN_ARCHIVE_SHA256"),
                    dedup_sha256=env.get("DEDUP_ARCHIVE_SHA256"),
                    secret=env.get("V2_ARCHIVE_PASSPHRASE"))
    return deleted, dedup


def run(root, env, *, runner=subprocess.run):
    root = Path(root)
    require_owner_context(env, json.loads((root/"v2/tasks/state.json").read_text()))
    deleted, dedup = archive_inputs(env)
    with tempfile.TemporaryDirectory(prefix="v2-package7-") as directory:
        a, b = Path(directory)/"deleted.enc", Path(directory)/"dedup.enc"
        atomic_write(a, deleted)
        atomic_write(b, dedup)
        # Keep the archive passphrase only in the authenticated discovery process.
        child_env = {k:v for k,v in env.items() if k not in {
            "DELETED_BROKEN_ARCHIVE_B64", "DEDUP_ARCHIVE_B64",
            "DELETED_BROKEN_ARCHIVE_SHA256", "DEDUP_ARCHIVE_SHA256"}}
        runner([sys.executable, "-m", "v2.discover",
                "--deleted-broken-archive", str(a), "--dedup-archive", str(b), "--snapshot-output"],
               cwd=root, env=child_env, check=True, timeout=1800)


if __name__ == "__main__":
    try:
        run(Path(__file__).resolve().parents[1], os.environ)
    except Exception:
        raise SystemExit("Package 7 stopped: OWNER, archive authentication or discovery failed") from None
