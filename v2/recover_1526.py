"""One-time OWNER recovery after #1526. No publication or inferred AV decisions."""
import json
import os
import sys
from pathlib import Path
import time

from v2.decision_memory_migrator import canonical, digest, migrate
from v2.discovery_archive_readiness import MAX_ARCHIVE_BYTES
from v2.package3_common_engine import (configured_adapters, independent_source_review,
    load_independent_source_evidence, run_catalogues, unique_checkpoint_keys)
from v2.package6_setup_security import playlist_integrity
from v2.package7_manual_discovery import archive_inputs, decode_archive
from v2.package7_production_proposal import historical_blocks
from v2.package8_live_discovery import active_sources, source_acceptance_summary
from v2.package8_repository_inputs import NAMES, DIRECTORY, repository_inputs
from v2.package8_workflow import configured_rights
from v2.package_a_transaction import authenticated_blocks
from v2.package_b_readonly_acceptance import archive_coverage, verified_decision_blob
from v2.secure_archive import atomic_write, decrypt, encrypt, _read_regular_bounded
from v2.stream_health_job import snapshot_documents

PINS = ("b933314f10f09e6f74fa8293c789fd8012a5c33eef8867b9e04ef58f4952d7a7",
        "736f3601f0861aa0f703ffde545fc89384b6dae5782b8aa4bfd04f39d4aaebef")


def read_pinned(folder, name, pin):
    path = folder / name
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Symlink in recovery source")
    blob = _read_regular_bounded(path, MAX_ARCHIVE_BYTES)
    if digest(blob) != pin:
        raise ValueError("Recovery source changed")
    return blob


def require_fresh(root, env):
    if (root / DIRECTORY).exists() or (root / DIRECTORY).is_symlink() or any(
            env.get(k + s) for k in NAMES for s in ("_B64", "_SHA256")):
        raise ValueError("Existing or partial inputs require reconciliation")


def recover(root, temp, env):
    require_fresh(root, env)
    secret = env["V2_ARCHIVE_PASSPHRASE"]
    docs = snapshot_documents(root)
    pair = [read_pinned(temp / "pair", k + ".enc", pin)
            for k, pin in zip(NAMES[:2], PINS)]
    for name, blob in zip(NAMES, pair):
        if json.loads(decrypt(blob, secret), object_pairs_hook=unique_checkpoint_keys) != docs[name][0]:
            raise ValueError("Exclusion snapshot mismatch")
    pins = dict(zip(NAMES, PINS))
    auth = {k + "_SHA256": v for k, v in pins.items()}
    auth["V2_ARCHIVE_PASSPHRASE"] = secret
    coverage = archive_coverage(*pair, auth)
    if coverage["archived_record_counts"] != [257, 23] or not coverage["all_record_hashes_covered"]:
        raise ValueError("Archive coverage mismatch")
    # OWNER excludes re-adding archived URLs. Never promote retry queues,
    # quarantine or a failed/positive observation to a permanent decision.
    blocks = authenticated_blocks(*pair, secret)
    seed = encrypt(canonical({"schema": "MADSC55-COMMON-DECISIONS-1",
                              "decisions": dict.fromkeys(blocks, "REJECT")}), secret)
    receipt = json.loads((root / "v2/reports/decision-memory-20261127-index.json").read_bytes())["receipt"]
    checkpoint = read_pinned(temp / "history", "ibo-scan-progress.enc", receipt["checkpoint_sha256"])
    observations = read_pinned(temp / "history", "fresh-observations.zip.enc", receipt["observations_sha256"])
    ledger, summary = migrate(checkpoint, seed, observations, secret,
                              receipt=receipt, decision_sha256=digest(seed))
    if summary["historical_rows"] != 28844 or summary["historical_positive_rows"] != 8696:
        raise ValueError("History count mismatch")
    pins[NAMES[2]] = digest(ledger)
    stage = temp / "sealed-1526"
    stage.mkdir(mode=0o700)
    folder = stage / DIRECTORY
    for name, blob in zip(NAMES, pair + [ledger]):
        atomic_write(folder / (name + ".enc"), blob)
    atomic_write(folder / "manifest.json", canonical({"schema": 1, "sha256": pins}))
    resolved = repository_inputs(stage, {"V2_ARCHIVE_PASSPHRASE": secret})
    restored, decisions = verified_decision_blob(resolved)
    if (restored != ledger or archive_inputs(resolved) != tuple(pair)
            or not blocks.issubset(decisions) or len(decisions) != summary["result_rejections"]):
        raise ValueError("Production readback mismatch")
    summary.update(archive_records=[257, 23], history_run=46060758978, archive_run=51061808197,
                   decision_source="OWNER_ARCHIVE_REENTRY_EXCLUSIONS", sealed_sha256=pins,
                   historical_28844_import_verified=True, playlist_modified=False)
    atomic_write(stage / "receipt.json", canonical(summary))
    return pair, decisions, stage


def review(root, temp, env, pair, decisions, report):
    secret = env["V2_ARCHIVE_PASSPHRASE"]
    prior = json.loads((root / "v2/reports/package8-catalogue-review-20261222.json").read_bytes())
    raw = (root / "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
    if digest(raw) != prior["inventories"]["playlist_sha256"]:
        raise ValueError("Inventory changed")
    sources = active_sources(root)
    if {s["id"] for s in sources} != set(prior["catalogue_sha256"]):
        raise ValueError("Unreviewed source set")
    runtime = dict(decisions)
    runtime.update(dict.fromkeys(historical_blocks(root, temp), "REJECT"))
    report["stage"] = "CATALOGUES"
    report["grants_present"] = bool(env.get("OWNER_APPROVED_DISCOVERY_RIGHTS_JSON"))
    report["proof_inputs_present"] = bool(env.get("V2_INDEPENDENT_SOURCE_EVIDENCE_B64")
                                            and env.get("V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256"))
    result = run_catalogues(sources, configured_adapters(sources), raw,
        deleted=pair[0], dedup=pair[1], secret=secret, decisions=runtime,
        checkpoint=temp / "common-discovery.enc", backup_raw=(root / "YEDEKLER_PLAYLISTESI.m3u8").read_bytes())
    audit = result["source_audit"]
    counts = source_acceptance_summary(sources, audit)
    report["coverage"] = counts
    report["same_catalogues"] = {r["source"]: r.get("catalogue_sha256") for r in audit} == prior["catalogue_sha256"]
    if result["status"] != "METADATA_COMPLETE" or counts["parsed"] != 35:
        return
    candidates = result["candidates"]
    report["after_decisions"] = len(candidates)
    report["stage"] = "PUBLISHER_GRANTS"
    if not env.get("OWNER_APPROVED_DISCOVERY_RIGHTS_JSON"):
        report.update(stage="NO_PUBLISHER_GRANTS", authorized_candidates=0)
        return
    rights = configured_rights(env)
    report["stage"] = "SOURCE_PROOF"
    blob = decode_archive(env.get("V2_INDEPENDENT_SOURCE_EVIDENCE_B64"))
    if digest(blob) != env.get("V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256"):
        raise ValueError("Evidence digest mismatch")
    path = temp / "common-independent-evidence.enc"
    atomic_write(path, blob)
    evidence = load_independent_source_evidence(path, secret)
    eligible = [r for r in candidates if independent_source_review(
        r, rights, evidence, now=time.time(), source_audit=audit)]
    report.update(stage="REVIEWED", authorized_candidates=len(eligible))


def main():
    root = Path(__file__).resolve().parents[1]
    temp = Path(os.environ["RUNNER_TEMP"]).resolve()
    if (os.environ["GITHUB_EVENT_NAME"] != "push" or os.environ["GITHUB_REF"] != "refs/heads/main"
            or os.environ["GITHUB_REPOSITORY"] != "Madsc55/MADSC55-TV-V2"
            or os.environ["GITHUB_ACTOR"] != "Madsc55" or temp == root or root in temp.parents
            or playlist_integrity(root)["parts"] != 22):
        raise SystemExit("Incorrect recovery context")
    if sys.argv[1:] == ["--review-sealed"]:
        inputs = repository_inputs(root, os.environ)
        pair = archive_inputs(inputs)
        coverage = archive_coverage(*pair, inputs)
        ledger, decisions = verified_decision_blob(inputs)
        receipt = json.loads((root / "v2/reports/package8-recovery-1526.json").read_bytes())
        pins = dict(zip(NAMES, map(digest, (*pair, ledger))))
        if (pins != receipt["sealed_sha256"] or len(decisions) != receipt["result_rejections"]
                or coverage["archived_record_counts"] != receipt["archive_records"]):
            raise ValueError("Readback mismatch")
        output = temp / "review-1526.json"
    elif len(sys.argv) == 1:
        pair, decisions, stage = recover(root, temp, os.environ)
        output = stage / "review.json"
    else:
        raise SystemExit("Unexpected arguments")
    report = {"publication_authorized": False, "media_probes": 0, "stage": "EXCLUSIONS"}
    try:
        review(root, temp, os.environ, pair, decisions, report)
    except Exception:
        # Keep a verified archive even when an independent provider is unavailable.
        report["review_incomplete"] = True
    atomic_write(output, canonical(report))


if __name__ == "__main__":
    main()
