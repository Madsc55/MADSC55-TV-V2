"""Prepare revision-bound Paket B OWNER queue; execution is explicit and local only."""
import argparse
import json
from pathlib import Path
from collections import Counter

from scripts import apply_owner_manifest as owner
from v2.active_target_tv_audit import select, quarantine_decision, owner_diagnostic_decision, owner_record_sample_status, QUARANTINE_CATEGORY
from v2.shared_url_identity import normalized_url, url_hashes
from v2.final_ibo_identity_audit import reviewed_alternative_ids, reconcile_scope
from v2.package4_owner_metadata import require_original_logo


def prepare(raw, audit, *, approved_positions, blocked, logo_proofs=(), id_reviews=()):
    base = owner.digest(raw)
    if audit.get("playlist_sha256") != base:
        raise ValueError("Stale audit")
    if not isinstance(blocked, (set, frozenset)):
        raise ValueError("Authenticated exclusion inventory required")
    _, records = owner.split(raw)
    selected, _ = select(raw, owner_category_review=True)
    by_pos = {r["position"]: r for r in selected}
    commands, deferred, metadata, moves = [], [], {}, []
    seen = set()

    def exact(pos, fingerprint):
        row = by_pos.get(pos)
        if (row is None or pos not in approved_positions
                or row["record_sha256"] != fingerprint
                or owner.digest(records[pos-1]) != fingerprint
                or not row["target_metadata_hint"]
                or url_hashes(row["url"]) & blocked):
            raise ValueError("Unapproved or protected record")
        return row

    def selector(row):
        return dict(source=owner.logical(records[row["position"]-1]).decode(),
                    url=row["url"],
                    name=records[row["position"]-1].splitlines()[0].rsplit(b",",1)[-1].decode(),
                    record_sha256=row["record_sha256"])

    for group in audit["results"]:
        for item in group["records"]:
            pos = item["position"]
            if pos in seen:
                raise ValueError("Repeated audit position")
            seen.add(pos)
            if pos not in approved_positions:
                continue
            current_format = "status" in item or "diagnostic_only" in audit or "archive_complete" in audit
            if current_format:
                if ("program_sample_status" in item or type(audit.get("archive_complete")) is not bool
                        or audit.get("diagnostic_only") is not (not audit["archive_complete"])):
                    raise ValueError("Inconsistent diagnostic receipt")
                if audit["diagnostic_only"] or item.get("decision", {}).get("action") == "KEEP":
                    continue
            row = exact(pos, item["record_sha256"])
            if group["url_sha256"] != owner.digest(normalized_url(row["url"]).encode()):
                raise ValueError("Audit URL mismatch")
            if current_format:
                samples = group["attempts"]
                if len(samples) != 2 or any(type(s.get(k)) is not bool for s in samples for k in ("video", "audio")):
                    raise ValueError("Incomplete diagnostic samples")
                good = sum(s["video"] and s["audio"] for s in samples)
                aggregate = ("NOT_WORKING_IN_SAMPLES", "INTERMITTENT", "WORKING_SAMPLE")[good]
                status = owner_record_sample_status(dict(group, status=aggregate), row.get("program_number"))
                decision = owner_diagnostic_decision(row, status, audit["archive_complete"])
                if (item["status"] != status or item.get("archive_overlap") is not False
                        or item.get("decision", {}).get("action") != decision["action"]):
                    raise ValueError("Diagnostic decision mismatch")
                if decision["action"] != "QUARANTINE":
                    continue
            else:
                status = item["program_sample_status"]
                decision = quarantine_decision(row, status)
                if decision["action"] != "QUARANTINE":
                    continue
                samples = group.get("attempts", [])
                if (row.get("program_number") is not None or len(samples) != 2
                        or any(s.get("multiprogram") or s.get("status") in
                               (None, "PROBE_ERROR", "UNVERIFIED") for s in samples)):
                    deferred.append(dict(position=pos, reason="RETEST_REQUIRED"))
                    continue
                good = sum(s.get("video") is True and s.get("audio") is True for s in samples)
                expected = "INTERMITTENT" if good == 1 else "NOT_WORKING_IN_SAMPLES" if good == 0 else "WORKING_SAMPLE"
                if expected != status:
                    raise ValueError("Sample verdict mismatch")
            moves.append(dict(action="move_channel", category=QUARANTINE_CATEGORY,
                              original_category=selector(row)["source"], **selector(row)))

    for proof in logo_proofs:
        pos = proof["position"]
        row = exact(pos, proof["record_sha256"])
        if proof.get("playlist_sha256") != base:
            raise ValueError("Stale logo proof")
        logo = require_original_logo(row["url"], proof["logo"], [proof])
        fields = metadata.setdefault(pos, {})
        if "tvg-logo" in fields:
            raise ValueError("Repeated logo proof")
        fields["tvg-logo"] = logo

    if id_reviews:
        plans = reviewed_alternative_ids(raw, base, id_reviews)["plans"]
        for plan in plans:
            for alternative in plan["alternatives"]:
                for pos in alternative["positions"]:
                    row = by_pos[pos]
                    exact(pos, row["record_sha256"])
                    fields = metadata.setdefault(pos, {})
                    if "tvg-id" in fields:
                        raise ValueError("Repeated identity plan")
                    fields["tvg-id"] = alternative["tvg_id"]

    moving = {m["record_sha256"] for m in moves}
    for pos, fields in sorted(metadata.items()):
        row = by_pos[pos]
        if row["record_sha256"] in moving:
            deferred.append(dict(position=pos, reason="METADATA_AFTER_QUARANTINE"))
            continue
        commands.append(dict(action="update_metadata", metadata=fields, **selector(row)))
    # Existing queue rejects duplicate URL within destination; don't drop memberships.
    counts = Counter(m["url"] for m in moves)
    existing = {owner.digest(normalized_url(r["url"]).encode()) for r in selected
                if r.get("original_category") == QUARANTINE_CATEGORY}
    for move in moves:
        if counts[move["url"]] != 1 or owner.digest(normalized_url(move["url"]).encode()) in existing:
            deferred.append(dict(record_sha256=move["record_sha256"], reason="SHARED_QUARANTINE_URL"))
        else:
            commands.append(move)
    return dict(queue=dict(version=1, owner_override=False, base_sha256=base, commands=commands),
                deferred=deferred, ibo693=reconcile_scope(raw, base),
                device_verified=False, playlist_modified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--authorization", type=Path, required=True,
                        help="Previously authenticated OWNER input with exact snapshot, approved positions and exclusion hashes")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = (owner.ROOT / owner.PLAY).read_bytes()
    auth = json.loads(args.authorization.read_text())
    if auth.get("playlist_sha256") != owner.digest(raw):
        raise ValueError("Stale authorization")
    result = prepare(raw, json.loads(args.audit.read_text()),
                     approved_positions=set(auth["approved_positions"]),
                     blocked=set(auth["blocked_hashes"]),
                     logo_proofs=auth.get("logo_proofs", []), id_reviews=auth.get("id_reviews", []))
    # A proposal only: separate OWNER authorization and existing --queue
    # execution are required. No overwrite of the canonical command queue.
    if args.output.resolve() == (owner.ROOT / "v2/owner_command_queue.json").resolve():
        raise ValueError("Use a separate proposal path")
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
