"""Lossless historical observation migration; never infer permanent rejection from AV failure."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
from v2.secure_archive import decrypt, encrypt, atomic_write, _read_regular_bounded, MAX_INPUT
from v2.package3_common_engine import decode_decisions, unique_checkpoint_keys
from v2.shared_url_identity import normalized_url, url_hashes
from v2.scan_checkpoint import SCHEMA, MAX_ROWS, _valid_result
from v2.stage3_identity_recovery import url_sha256
import math

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")

def migrate(checkpoint, decisions, observations, secret, *, receipt, decision_sha256):
    """Authenticate pinned inputs; preserve every historical row and observation byte.
    
    The runtime ledger contains explicit REJECT only. Historical positive and
    failed AV observations remain encrypted evidence, never automatic acceptance
    or rejection. Normalized aliases are added only for existing explicit rejects.
    """
    for blob, expected in ((checkpoint, receipt["checkpoint_sha256"]),
                           (observations, receipt["observations_sha256"]),
                           (decisions, decision_sha256)):
        if not isinstance(blob, bytes) or digest(blob) != expected:
            raise ValueError("Pinned input digest mismatch")
    plain = decrypt(checkpoint, secret)
    doc = json.loads(plain, object_pairs_hook=unique_checkpoint_keys)
    if (not isinstance(doc, dict) or doc.get("schema") != SCHEMA
            or doc.get("worldwide") is not True or not isinstance(doc.get("rows"), list)
            or not 0 < len(doc["rows"]) <= MAX_ROWS
            or len(doc["rows"]) != receipt["restored_rows"]):
        raise ValueError("Historical checkpoint scope or count mismatch")
    # Keep unmatched observations as exact original encrypted bytes too.
    observation_plain = decrypt(observations, secret)
    if not observation_plain:
        raise ValueError("Missing historical observations")
    existing = decode_decisions(decisions, secret)
    if not existing:
        raise ValueError("Existing explicit decision ledger required")
    updated = dict(existing)
    seen = set()
    alias_groups = {}
    positive = 0
    for row in doc["rows"]:
        if not isinstance(row, dict) or not isinstance(row.get("url"), str):
            raise ValueError("Invalid historical row")
        url = row["url"]
        if (url in seen or url_sha256(url) != row.get("url_sha256")
                or not _valid_result(row.get("result")) or "result" not in row
                or not isinstance(row.get("diagnostics"), dict)
                or type(row.get("checked_at")) not in (int,float)
                or not math.isfinite(row["checked_at"])
                or type(row.get("recovery_attempts",0)) is not int
                or not 0 <= row.get("recovery_attempts",0) <= 3):
            raise ValueError("Invalid historical row")
        seen.add(url)
        positive += row["result"] is not None
        identity = normalized_url(url)
        if identity is None:
            # Preserve the original observation; don't fabricate normalized identity.
            continue
        aliases = alias_groups.setdefault(identity, set())
        aliases.update(url_hashes(url))
        aliases.add(row["url_sha256"])
    if positive != receipt["prior_positive_rows_preserved"]:
        raise ValueError("Historical positive row count mismatch")
    # Resolve each exact normalized identity as one group, independent of
    # row order. An explicit rejection of ANY observed spelling covers the
    # normalized key and every observed spelling of that same URL. Path and
    # query variants remain independent; failure/positive observations alone
    # never seed a rejection.
    for aliases in alias_groups.values():
        if aliases.intersection(existing):
            updated.update({h:"REJECT" for h in aliases})
    payload = canonical({"schema":"MADSC55-COMMON-DECISIONS-1","decisions":updated})
    # Deterministic plaintext; encryption deliberately uses random nonce and salt.
    encrypted = encrypt(payload, secret)
    if decode_decisions(encrypted, secret) != updated:
        raise ValueError("Runtime ledger readback mismatch")
    summary = {"historical_rows":len(seen),"historical_positive_rows":positive,
               "historical_nonpositive_rows":len(seen)-positive,
               "existing_rejections":len(existing),"result_rejections":len(updated),
               "normalized_rejections_added":len(updated)-len(existing),
               "decision_plaintext_sha256":digest(payload),
               "historical_checkpoint_sha256":digest(checkpoint),
               "historical_observations_sha256":digest(observations),
               "fresh_av_verified":False,"distribution_rights_verified":False,
               "publication_authorized":False,"production_accepted":False}
    return encrypted, summary

def run(bundle, decision_path, output, secret, *, decision_sha256):
    root = Path(__file__).resolve().parents[1]
    bundle, decision_path, output = map(Path,(bundle,decision_path,output))
    for path in (bundle,decision_path,output):
        if any(p.is_symlink() for p in (path,*path.parents)):
            raise ValueError("Symlinked migration path")
    if output.resolve().is_relative_to(root) or output.exists():
        raise ValueError("New isolated private destination required")
    receipt = json.loads((root/"v2/reports/decision-memory-20261127-index.json").read_text())["receipt"]
    checkpoint = _read_regular_bounded(bundle/"ibo-scan-progress.enc", MAX_INPUT)
    observations = _read_regular_bounded(bundle/"fresh-observations.zip.enc", MAX_INPUT)
    decisions = _read_regular_bounded(decision_path, MAX_INPUT)
    migrated, summary = migrate(checkpoint,decisions,observations,secret,
                                receipt=receipt,decision_sha256=decision_sha256)
    # A failed write must not leave an apparently complete migration at the
    # requested location. Stage on the same filesystem, verify every byte,
    # and publish the directory only when its receipt also matches.
    with tempfile.TemporaryDirectory(prefix=".decision-migration-", dir=output.parent) as tmp:
        staged = Path(tmp) / "bundle"
        staged.mkdir(mode=0o700)
        for name,data in (("ibo-scan-progress.enc",checkpoint),
                          ("fresh-observations.zip.enc",observations),
                          ("original-common-decisions.enc",decisions),
                          ("common-decisions.enc",migrated),
                          ("receipt.json",canonical(summary))):
            atomic_write(staged/name,data)
            if _read_regular_bounded(staged/name,MAX_INPUT)!=data:
                raise ValueError("Migration readback mismatch")
        if output.exists() or output.is_symlink():
            raise FileExistsError("Migration destination already exists")
        staged.rename(output)
    return summary

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle",type=Path,required=True)
    parser.add_argument("--decisions",type=Path,required=True)
    parser.add_argument("--decision-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try:
        print(json.dumps(run(args.bundle,args.decisions,args.output,
                             os.environ["V2_ARCHIVE_PASSPHRASE"],
                             decision_sha256=args.decision_sha256),sort_keys=True))
    except Exception:
        raise SystemExit("Decision migration stopped: authentication, schema or readback failed") from None
