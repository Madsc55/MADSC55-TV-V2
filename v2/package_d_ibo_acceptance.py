"""Section-one IBO acceptance: immutable input, explicit evidence limits."""
import hashlib
import json
import os
from pathlib import Path
from collections import Counter, defaultdict
from v2.ibo_import_visibility_audit import audit, record_fields, load_observation
from v2.ibo_device_acceptance import validate_category_report
from v2.ibo_package_acceptance import package, verify_bound_package
from v2.playlist_parts_manager import split_records, verified_parts
from v2.channel_command_engine import record_url
from v2.shared_url_identity import normalized_url

ROOT=Path(__file__).resolve().parents[1]
TARGETS=(1000,2000,2500)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def inventory(raw):
    summary=audit(raw)
    header,records=split_records(raw)
    ids=defaultdict(list)
    issues=Counter()
    missing=ambiguous=0
    for ordinal, record in enumerate(records, 1):
        try:
            attrs,_,findings=record_fields(record)
            values=attrs.get(b"tvg-id",[])
            identity=normalized_url(record_url(record))
            if findings or len(values)>1 or not identity:
                ambiguous+=1
                issues.update(findings or ({"REPEATED_ID"} if len(values)>1 else {"INVALID_URL_IDENTITY"}))
                continue
            if not values or not values[0].strip():
                missing+=1
                continue
            identifier = values[0].decode().strip().casefold()
            ids[identifier].append((ordinal, digest(record), digest(identity.encode())))
        except (ValueError,UnicodeError):
            ambiguous+=1
            issues["UNPARSEABLE_IDENTITY"] += 1
    collisions = []
    for identifier, rows in ids.items():
        distinct = len({url_hash for _, _, url_hash in rows})
        if distinct > 1:
            collisions.append({
                "tvg_id_sha256": digest(identifier.encode()),
                "distinct_normalized_urls": distinct,
                "records": [
                    {"ordinal": ordinal, "record_sha256": record_hash, "normalized_url_sha256": url_hash}
                    for ordinal, record_hash, url_hash in rows
                ],
            })
    collisions.sort(key=lambda group: group["records"][0]["ordinal"])
    packages={}
    for target in TARGETS:
        rows=records[:target]
        candidate=header+b"".join(rows)
        recovered_header,recovered_rows=split_records(candidate)
        if recovered_header!=header or recovered_rows!=rows:
            raise ValueError("Lossless prefix reconstruction failed")
        packages[str(target)]={"records":len(rows),"exact_target":len(rows)==target,
            "source_bound_sha256":digest(candidate),"structural_readback_verified":True,
            "independent_av_verified":False,"device_import_verified":False}
    return {"playlist_sha256":digest(raw),"item52":{"physical_records":len(records),
        "category_count":summary["category_count"],"header_mismatches":sum(r["header_matches_records"] is False for r in summary["categories"].values()),
        "malformed_records":len(summary["malformed_records"]),"device_verified":False,"cache_cause_verified":False},
        "item53":{"distinct_url_id_collision_groups":len(collisions),
        "collision_review":collisions,"ambiguity_reasons":dict(issues),
        "missing_ids":missing,"ambiguous_records":ambiguous,"favorites_interaction_verified":False},
        "item54":packages,"playlist_modified":False,"production_accepted":False}

def package_receipts(source, inputs, read_evidence):
    if set(inputs)!=set(TARGETS):
        raise ValueError("All three target packages required")
    result={}
    for target in TARGETS:
        row=inputs[target]
        checked=verify_bound_package(source,target,row["evidence"],row["output"],row["manifest"],read_evidence=read_evidence)
        result[str(target)]={"records":checked["records"],"evidence_bytes_verified":checked["evidence_bytes_verified"],"device_import_verified":False}
    return result

def physical_inventory(raw, parts_dir):
    reconstructed, manifest = verified_parts(parts_dir)
    if reconstructed != raw:
        raise ValueError("Canonical playlist and parts differ")
    report = inventory(raw)
    report["item52"]["physical_category_counts"] = {
        row["label"]: row["file_records"] for row in audit(raw)["categories"].values()
    }
    report["item52"]["verified_parts"] = len(manifest["entries"])
    report["item52"]["uncounted_records"] = report["item52"]["physical_records"] - sum(
        report["item52"]["physical_category_counts"].values())
    return report


def prepare_bound_packages(source, evidence, read_evidence):
    """Prepare three packages in memory, without publishing or claiming device acceptance."""
    if not isinstance(source, bytes):
        raise ValueError("Exact source bytes required")
    text = source.decode("utf-8")
    inputs = {}
    for target in TARGETS:
        output, manifest = package(text, target, evidence)
        inputs[target] = {"output": output.encode("utf-8"), "manifest": manifest,
                          "evidence": evidence}
    receipts = package_receipts(text, inputs, read_evidence)
    return {target: {"output": inputs[target]["output"],
                     "manifest": inputs[target]["manifest"],
                     "receipt": receipts[str(target)]}
            for target in TARGETS}


def main():
    if os.environ.get("GITHUB_EVENT_NAME")!="push" or os.environ.get("GITHUB_REF")!="refs/heads/main":
        raise SystemExit("Trusted main push required")
    state=json.loads((ROOT/"v2/tasks/state.json").read_text())["owner_system_first_plan_20261208"]
    if any(state.get(k) is not False for k in ("channel_search_enabled","channel_transfer_enabled","section2_enabled","scheduler_enabled")):
        raise SystemExit("Production hold required")
    path=ROOT/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
    raw=path.read_bytes()
    receipt=physical_inventory(raw, ROOT/"v2/playlists/parts")
    try:
        observation=load_observation(os.environ["V2_SETUP_IBO_CATEGORY_REPORT_JSON"])
        checked=validate_category_report(observation,raw)
        receipt["item52"]["category_report_status"]=checked["status"]
        comparison = checked["category_observation"]
        receipt["item52"]["category_count_comparison"] = {
            field: comparison[field] for field in (
                "compared_to_this_file", "unreported_categories", "count_mismatches"
            )
        }
        receipt["item52"]["category_count_comparison"]["unknown_category_count"] = len(comparison["unknown_categories"])
    except Exception:
        receipt["item52"]["category_report_status"]="MISSING_OR_UNVERIFIED_DEVICE_REPORT"
    if path.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed")
    (Path(os.environ["RUNNER_TEMP"])/"package-d-acceptance.json").write_text(json.dumps(receipt,indent=2))
if __name__=="__main__":
    main()
