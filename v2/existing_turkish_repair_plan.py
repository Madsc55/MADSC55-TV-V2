"""Offline repair plan inventory; no stream requests, mutation or publication."""
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path
from v2.active_target_tv_audit import ACTIVE, BACKUP, TURK_ARCHIVE, require_manual
from v2.playlist_parts_manager import ROOT, PLAYLIST, checksum, split_records, category
from v2.channel_command_engine import key, record_url
from v2.ibo_import_visibility_audit import record_fields, load_observation
from v2.discover import entries, excluded_claim
from v2.owner_metadata_filter import excluded_record
from v2.shared_url_identity import normalized_url
from v2.mpts_program_evidence import record_program
from v2.package4_owner_metadata import clean_new_name, prepare_existing_turkish_repair

REQUEST = "v2/tasks/EXISTING_TURKISH_REPAIR_REQUEST.json"
REVIEW = "v2/tasks/EXISTING_TURKISH_REPAIR_REVIEW.json"
OPERATIONS = ("video", "audio", "name", "logo")

def report(raw, state, env, review=None, *, archives=None):
    require_manual(env, state)
    plan = state["owner_system_first_plan_20261208"]
    if plan.get("existing_turkish_repair_enabled") is not True or plan.get("repair_publication_enabled") is not False:
        raise ValueError("Repair intent gate closed")
    digest = checksum(raw)
    if review is not None and (not isinstance(review, dict) or review.get("playlist_sha256") != digest
                               or not isinstance(review.get("records"), list)):
        raise ValueError("Stale or malformed reviewed evidence")
    proofs = defaultdict(list)
    for proof in (review or {}).get("records", []):
        if not isinstance(proof, dict) or type(proof.get("position")) is not int:
            raise ValueError("Malformed reviewed occurrence")
        proofs[proof["position"]].append(proof)
    records = split_records(raw)[1]
    identities = []
    for record in records:
        try:
            identities.append(normalized_url(record_url(record)))
        except (ValueError, UnicodeError):
            identities.append(None)
    shared = Counter(identities)
    output, skipped = [], Counter()
    for pos, record in enumerate(records, 1):
        try:
            group = key(category(record))
            if group not in ACTIVE | {BACKUP, TURK_ARCHIVE}:
                skipped["OUTSIDE_SCOPE"] += 1
                continue
            attrs, name, findings = record_fields(record)
            parsed = list(entries(record.decode("utf-8")))
            if findings or len(parsed) != 1 or excluded_record(record) or excluded_claim(parsed[0]):
                raise ValueError("Excluded or ambiguous metadata")
            row = parsed[0]
            identity = identities[pos-1]
            if not identity or shared[identity] != 1 or record_program(record) is not None:
                skipped["SHARED_OR_MPTS_OR_INVALID"] += 1
                continue
            if row.get("country") and row["country"].upper() != "TR":
                skipped["NON_TR_METADATA"] += 1
                continue
            bound = proofs[pos]
            proof = bound[0] if len(bound) == 1 else {}
            if not proof and row.get("country", "").upper() != "TR":
                skipped["ORIGIN_UNVERIFIED"] += 1
                continue
            checks = dict.fromkeys(OPERATIONS, "UNVERIFIED")
            display = name.decode("utf-8").strip()
            try:
                if clean_new_name(display) != display:
                    checks["name"] = "FORMAT_REVIEW"
            except ValueError:
                checks["name"] = "FORMAT_REVIEW"
            if not any(v.strip() for v in attrs.get(b"tvg-logo", [])):
                checks["logo"] = "MISSING_LOGO_REVIEW"
            authorized = False
            if proof and archives:
                # The existing single-record gate only accepts manual main context.
                # A push report is never a substitute for that authorization.
                if env.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
                    req = dict(playlist_sha256=digest, position=pos,
                               record_sha256=checksum(record), operations=list(OPERATIONS))
                    prepare_existing_turkish_repair(raw,state,env,req,proof,**archives)
                    authorized = True
                    for kind in ("video", "audio"):
                        value = proof.get("decoded_" + kind)
                        if type(value) is bool:
                            checks[kind] = "OBSERVED_OK" if value else "REVIEW_NEEDED"
                    # Official name/logo verification remains a separate evidence decision.
            output.append(dict(position=pos, category=group, record_sha256=checksum(record),
                               checks=checks, intent_authorized=authorized))
        except (ValueError, UnicodeError, KeyError, TypeError):
            skipped["EXCLUDED_OR_INVALID_OR_UNVERIFIED"] += 1
    return dict(playlist_sha256=digest, records=output, skipped=dict(skipped),
                counts={kind:dict(Counter(row["checks"][kind] for row in output)) for kind in OPERATIONS},
                authorized_records=sum(row["intent_authorized"] for row in output),
                playlist_modified=False, archives_modified=False, live_repair_started=False,
                discovery_enabled=False, scheduler_enabled=False, publication_authorized=False,
                network_used=False)

def main():
    env = os.environ
    state = load_observation((ROOT/"v2/tasks/state.json").read_text())
    require_manual(env,state)
    path = ROOT/REQUEST
    if path.is_symlink() or path.stat().st_size > 4096:
        raise ValueError("Invalid request")
    request = load_observation(path.read_text())
    raw = PLAYLIST.read_bytes()
    if request != {"confirmation":"READ_ONLY_TURKISH_REPAIR_PLAN","playlist_sha256":checksum(raw)}:
        raise ValueError("Exact current playlist request required")
    # Only inventory and metadata hints on push; independent review and authenticated
    # archive material must be supplied to report() in a separate trusted main context.
    result = report(raw,state,env)
    if PLAYLIST.read_bytes() != raw:
        raise ValueError("Playlist changed")
    temp = Path(env["RUNNER_TEMP"]).resolve()
    if temp == ROOT or ROOT in temp.parents or not temp.is_dir():
        raise ValueError("External runner temp required")
    with (temp/"existing-turkish-repair-plan.json").open("x",encoding="utf-8") as handle:
        json.dump(result,handle,ensure_ascii=False,indent=2)

if __name__ == "__main__":
    main()
