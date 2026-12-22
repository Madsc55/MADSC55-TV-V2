"""OWNER status-only access to existing authenticated evidence.

This job has no publication interface. It never accepts candidate URLs, writes
repository files, calls a stream, or exports decrypted material. Counts are
access receipts, not independently reviewed candidate admission decisions.
"""
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import zipfile

REPO = "Madsc55/MADSC55-TV-V2"
REPOSITORY_ID = 1435646455
RUN_ID = 44842556117
ARTIFACT_ID = 14681083208
ARTIFACT_NAME = "v2-497-existing-audit-preview"
ARTIFACT_HEAD = "53a3aa9f965fb964326d2d052f02209ec3f160a4"
MAX_ZIP = 8 * 1024 * 1024
MAX_MANIFEST = 8 * 1024 * 1024
SECRET_NAMES = (
    "DELETED_BROKEN_ARCHIVE_B64", "DEDUP_ARCHIVE_B64",
    "DELETED_BROKEN_ARCHIVE_SHA256", "DEDUP_ARCHIVE_SHA256",
    "V2_ARCHIVE_PASSPHRASE", "OWNER_APPROVED_DISCOVERY_RIGHTS_JSON",
    "V2_INDEPENDENT_SOURCE_EVIDENCE_B64", "V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256",
)
REJECTED = "OWNER_EVIDENCE_ACCESS_REJECTED"


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate evidence field")
        result[key] = value
    return result


def read_json(data):
    return json.loads(data, object_pairs_hook=unique_fields)


def require_context(env, event):
    expected = {
        "GITHUB_REPOSITORY": REPO, "GITHUB_EVENT_NAME": "issue_comment",
        "GITHUB_REF": "refs/heads/main", "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_ACTOR": "Madsc55", "GITHUB_TRIGGERING_ACTOR": "Madsc55",
    }
    if (any(env.get(k) != v for k, v in expected.items())
            or event.get("action") != "created"
            or event["repository"]["full_name"] != REPO
            or event["issue"]["number"] != 1428 or "pull_request" in event["issue"]
            or event["sender"]["login"] != "Madsc55"
            or event["comment"]["user"]["login"] != "Madsc55"
            or event["comment"]["author_association"] != "OWNER"
            or event["comment"]["body"] != "/owner-status"):
        raise ValueError("Unexpected OWNER evidence context")


def validate_artifact_metadata(doc, now):
    """Only the reviewed artifact and its exact producing run are permitted."""
    if not isinstance(doc, dict) or not isinstance(doc.get("artifacts"), list):
        raise ValueError("Missing artifact metadata")
    rows = doc["artifacts"]
    if len(rows) != 1:
        raise ValueError("Artifact identity is ambiguous")
    row = rows[0]
    run = row.get("workflow_run", {})
    if (row.get("id") != ARTIFACT_ID or row.get("name") != ARTIFACT_NAME
            or row.get("expired") is not False or run.get("id") != RUN_ID
            or run.get("repository_id") != REPOSITORY_ID
            or run.get("head_repository_id") != REPOSITORY_ID
            or run.get("head_sha") != ARTIFACT_HEAD
            or type(row.get("size_in_bytes")) is not int
            or not 0 < row["size_in_bytes"] <= MAX_ZIP):
        raise ValueError("Artifact provenance or retention invalid")
    expiry = datetime.fromisoformat(row["expires_at"].replace("Z", "+00:00"))
    if expiry.tzinfo is None or now.tzinfo is None or expiry <= now:
        raise ValueError("Artifact expired")


def read_artifact_manifest(payload):
    """Read exactly one bounded manifest in memory, never extract ZIP paths."""
    if not isinstance(payload, bytes) or not 0 < len(payload) <= MAX_ZIP:
        raise ValueError("Invalid artifact size")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        members = archive.infolist()
        if len(members) > 5000:
            raise ValueError("Too many artifact members")
        matches = [m for m in members if m.filename == "manifest.json"]
        if len(matches) != 1:
            raise ValueError("Missing or ambiguous manifest")
        member = matches[0]
        if (member.is_dir() or stat.S_ISLNK(member.external_attr >> 16)
                or not 0 < member.file_size <= MAX_MANIFEST):
            raise ValueError("Unsafe manifest")
        with archive.open(member) as handle:
            manifest = handle.read(MAX_MANIFEST + 1)
        if len(manifest) != member.file_size or len(manifest) > MAX_MANIFEST:
            raise ValueError("Manifest size mismatch")
        return manifest


def api_read(path, env, temp, *, runner=subprocess.run):
    """GET only, fixed routes, no shell, no archive secrets in the child."""
    allowed = {
        f"repos/{REPO}/actions/runs/{RUN_ID}/artifacts?name={ARTIFACT_NAME}",
        f"repos/{REPO}/actions/artifacts/{ARTIFACT_ID}/zip",
    }
    if path not in allowed or not env.get("GH_TOKEN"):
        raise ValueError("Invalid read-only API request")
    child = {"PATH": env.get("PATH", os.defpath), "GH_TOKEN": env["GH_TOKEN"],
             "GH_CONFIG_DIR": str(temp), "GH_PROMPT_DISABLED": "1",
             "GH_NO_UPDATE_NOTIFIER": "1", "HOME": str(temp), "TMPDIR": str(temp)}
    result = runner(["gh", "api", "--method", "GET", path], env=child,
                    cwd=temp, capture_output=True, check=True, timeout=45)
    if not isinstance(result.stdout, bytes) or not 0 < len(result.stdout) <= MAX_ZIP:
        raise ValueError("Invalid artifact response")
    return result.stdout


def fetch_manifest(env, temp, *, now=None, reader=api_read):
    meta = reader(f"repos/{REPO}/actions/runs/{RUN_ID}/artifacts?name={ARTIFACT_NAME}",
                  env, temp)
    validate_artifact_metadata(read_json(meta), now or datetime.now(timezone.utc))
    # An unavailable/expired download also throws, never falls back to old data.
    return read_artifact_manifest(reader(f"repos/{REPO}/actions/artifacts/{ARTIFACT_ID}/zip",
                                         env, temp))


def check_inputs(root, env, temp, *, fetch=fetch_manifest):
    """Reuse reviewed archive/evidence readers; no candidate eligibility claim."""
    from v2.package7_manual_discovery import archive_inputs, decode_archive
    from v2.package_a_transaction import authenticated_blocks, mandatory_category_blocks
    from v2.package7_production_proposal import rights_registry
    from v2.package3_common_engine import load_independent_source_evidence
    manifest = fetch(env, temp)
    historical = mandatory_category_blocks(manifest)
    deleted, dedup = archive_inputs({k: env[k] for k in SECRET_NAMES})
    blocked = authenticated_blocks(deleted, dedup, env["V2_ARCHIVE_PASSPHRASE"])
    ciphertext = decode_archive(env["V2_INDEPENDENT_SOURCE_EVIDENCE_B64"])
    pin = env["V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256"]
    if not re.fullmatch(r"[a-f0-9]{64}", pin) or hashlib.sha256(ciphertext).hexdigest() != pin:
        raise ValueError("Independent evidence digest mismatch")
    # Only the encrypted document is placed in private runner storage.
    path = temp / "common-independent-evidence.enc"
    with path.open("xb") as handle:
        os.chmod(path, 0o600)
        handle.write(ciphertext)
    evidence = load_independent_source_evidence(path, env["V2_ARCHIVE_PASSPHRASE"])
    rights = rights_registry(env)
    if not evidence or any(not isinstance(k, str) or not re.fullmatch(r"[a-f0-9]{64}", k)
                           or not isinstance(v, dict) or v.get("url_sha256") != k
                           for k, v in evidence.items()):
        raise ValueError("Independent evidence is missing or malformed")
    matched = set(rights) & set(evidence)
    if not matched:
        raise ValueError("No identity/right evidence overlap")
    return {"historical_count": len(historical), "blocked_count": len(blocked | historical),
            "rights_count": len(rights), "identity_evidence_count": len(evidence),
            "matched_digest_count": len(matched)}


def personal_scope(root):
    """Use the already authorized read-only personal status scope, never publication."""
    state = read_json((root / "v2/tasks/state.json").read_bytes())
    policy = state.get("package8_manual_review_20261222", {})
    return (policy.get("authorized") is True
            and policy.get("personal_playback_only") is True
            and policy.get("publication_allowed") is False
            and policy.get("public_repository_publication_allowed") is False
            and policy.get("scheduler_enabled") is False)


def check_personal_inputs(root, env, temp, *, fetch=fetch_manifest):
    """Report sealed inputs without requiring unrelated publication evidence."""
    from v2.package8_repository_inputs import repository_inputs
    from v2.package7_manual_discovery import archive_inputs
    from v2.package_b_readonly_acceptance import archive_coverage, verified_decision_blob
    from v2.package_a_transaction import authenticated_blocks, mandatory_category_blocks
    resolved = repository_inputs(root, env)
    deleted, dedup = archive_inputs(resolved)
    archive_coverage(deleted, dedup, resolved)
    _, decisions = verified_decision_blob(resolved)
    archived = authenticated_blocks(deleted, dedup, resolved["V2_ARCHIVE_PASSPHRASE"])
    receipt = {"archive_blocked_count": len(archived), "decision_count": len(decisions),
               "historical_hold_verified": False, "historical_count": 0}
    try:
        historical = mandatory_category_blocks(fetch(env, temp))
        receipt.update(historical_hold_verified=True, historical_count=len(historical))
    except Exception:
        # A failed legacy receipt is not an empty hold index or a publication allowance.
        pass
    return receipt


def mask_value(value):
    """Runner command, not report content; escape commands and multiline data."""
    escaped = value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print("::add-mask::" + escaped, flush=True)


def run_status(env, event, *, root, check=check_inputs, check_personal=check_personal_inputs,
               mask=mask_value, emit=print):
    """No exception details, no raw helper stdout/stderr, no secret return values."""
    try:
        for name in (*SECRET_NAMES, "GH_TOKEN"):
            value = env.get(name)
            if isinstance(value, str) and value:
                mask(value)
        require_context(env, event)
        base = Path(env["RUNNER_TEMP"]).resolve(strict=True)
        root = Path(root).resolve(strict=True)
        state = root / "v2/tasks/state.json"
        personal = state.is_file() and personal_scope(root)
        required = ("V2_ARCHIVE_PASSPHRASE", "GH_TOKEN") if personal else (*SECRET_NAMES, "GH_TOKEN")
        if any(not isinstance(env.get(k), str) or not env[k] for k in required):
            raise ValueError("Missing required input")
        if not base.is_dir() or base == root or root in base.parents or base in root.parents:
            raise ValueError("Invalid runner storage")
        with tempfile.TemporaryDirectory(prefix="owner-evidence-", dir=base) as folder:
            temp = Path(folder)
            with open(os.devnull, "w") as sink, redirect_stdout(sink), redirect_stderr(sink):
                counts = (check_personal if personal else check)(root, env, temp)
            if personal:
                keys = {"archive_blocked_count", "decision_count", "historical_count"}
                if (set(counts) != keys | {"historical_hold_verified"}
                        or any(type(counts[k]) is not int or counts[k] < 0 for k in keys)
                        or type(counts["historical_hold_verified"]) is not bool
                        or (not counts["historical_hold_verified"] and counts["historical_count"])):
                    raise ValueError("Invalid personal count-only receipt")
            else:
                keys = {"historical_count", "blocked_count", "rights_count",
                    "identity_evidence_count", "matched_digest_count"}
                if set(counts) != keys or any(type(v) is not int or v < 0 for v in counts.values()):
                    raise ValueError("Invalid count-only receipt")
        status = "OWNER_PERSONAL_INPUTS_READ" if personal else "OWNER_EVIDENCE_ACCESS_READ"
        emit(json.dumps({"status": status, **counts, "publication_allowed": False,
                         **({"publication_evidence_verified": False} if personal else {})}, sort_keys=True))
        return 0
    except Exception:
        emit(REJECTED)
        return 1


def main():
    if os.environ.get("GITHUB_ACTIONS") != "true":
        print(REJECTED)
        return 1
    try:
        event = read_json(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    except Exception:
        print(REJECTED)
        return 1
    return run_status(os.environ, event, root=Path(__file__).resolve().parents[1])


if __name__ == "__main__":
    raise SystemExit(main())
