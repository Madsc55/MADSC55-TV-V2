#!/usr/bin/env python3
"""Validate manually collected IBO Player device evidence without claiming playback."""
import argparse
import datetime as dt
import json
import pathlib
import re
import sys

SHA256 = re.compile(r"[0-9a-f]{64}\Z")
REQUIRED_UI_CHECKS = (
    "playlist_loaded",
    "categories_visible",
    "yedekler_visible",
    "favorites_visible",
    "epg_visible",
)
TOP_LEVEL_KEYS = {
    "schema_version", "session_id", "tested_at", "device_model",
    "player_app_version", "playlist_url", "playlist_sha256",
    "ui_checks", "channel_results", "errors", "evidence_refs",
}
CHANNEL_KEYS = {
    "channel_id", "entry_sha256", "video_observed", "audio_observed",
    "observed_seconds", "evidence_refs",
}


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _session_header(report, fields, schema):
    if not isinstance(report, dict) or set(report) != fields:
        raise ValueError("device report has missing or unexpected top-level fields")
    if type(report["schema_version"]) is not int or report["schema_version"] != schema:
        raise ValueError("unsupported device evidence schema")
    for key in ("session_id", "device_model", "player_app_version"):
        if not _nonempty(report[key]):
            raise ValueError(f"missing {key}")
    if not _nonempty(report["tested_at"]):
        raise ValueError("missing tested_at")
    try:
        timestamp = dt.datetime.fromisoformat(report["tested_at"].replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError("tested_at must be an ISO-8601 timestamp") from exc
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("tested_at must include a timezone")
    if report["playlist_url"] != "https://raw.githubusercontent.com/Madsc55/MADSC55-TV-V2/main/MADSC55_TV_IBO_CALISANLAR_TEST.m3u8":
        raise ValueError("device evidence must reference the canonical main playlist")
    if not isinstance(report["playlist_sha256"], str) or SHA256.fullmatch(report["playlist_sha256"]) is None:
        raise ValueError("invalid playlist SHA-256")


def validate_report(report):
    """Return a validation summary; this function can never grant production PASS."""
    _session_header(report, TOP_LEVEL_KEYS, 1)
    ui = report["ui_checks"]
    if not isinstance(ui, dict) or set(ui) != set(REQUIRED_UI_CHECKS):
        raise ValueError("incomplete UI/category/EPG checks")
    if any(type(ui[key]) is not bool for key in REQUIRED_UI_CHECKS):
        raise ValueError("UI checks must be explicit booleans")
    if not isinstance(report["channel_results"], list) or not report["channel_results"]:
        raise ValueError("at least one manually tested channel is required")
    seen_ids, seen_hashes = set(), set()
    for item in report["channel_results"]:
        if not isinstance(item, dict) or set(item) != CHANNEL_KEYS:
            raise ValueError("channel result has missing or unexpected fields")
        if not _nonempty(item["channel_id"]):
            raise ValueError("missing exact channel_id")
        digest = item["entry_sha256"]
        if not isinstance(digest, str) or SHA256.fullmatch(digest) is None:
            raise ValueError("invalid channel entry SHA-256")
        if item["channel_id"] in seen_ids or digest in seen_hashes:
            raise ValueError("duplicate channel identity or entry hash")
        seen_ids.add(item["channel_id"])
        seen_hashes.add(digest)
        if type(item["video_observed"]) is not bool or type(item["audio_observed"]) is not bool:
            raise ValueError("video/audio observations must be explicit booleans")
        if type(item["observed_seconds"]) is not int or item["observed_seconds"] <= 0:
            raise ValueError("observed_seconds must be a positive integer")
        refs = item["evidence_refs"]
        if not isinstance(refs, list) or not refs or any(not _nonempty(ref) for ref in refs):
            raise ValueError("each channel needs at least one evidence reference")
    if not isinstance(report["errors"], list) or any(not _nonempty(e) for e in report["errors"]):
        raise ValueError("errors must be a list of non-empty descriptions")
    if not isinstance(report["evidence_refs"], list) or not report["evidence_refs"] or any(not _nonempty(ref) for ref in report["evidence_refs"]):
        raise ValueError("session evidence references are required")
    complete = (
        all(ui.values())
        and all(x["video_observed"] and x["audio_observed"] for x in report["channel_results"])
        and not report["errors"]
    )
    return {
        "status": "EVIDENCE_COMPLETE_REQUIRES_HUMAN_REVIEW" if complete else "EVIDENCE_RECORDED_WITH_FAILURES",
        "production_accepted": False,
        "device_playback_certified": False,
        "channels_reviewed": len(report["channel_results"]),
        "channels_with_video_and_audio_observed": sum(
            x["video_observed"] and x["audio_observed"] for x in report["channel_results"]
        ),
        "ui_checks_passed": sum(ui.values()),
        "ui_checks_total": len(REQUIRED_UI_CHECKS),
        "errors_recorded": len(report["errors"]),
        "playlist_sha256": report["playlist_sha256"],
    }


CATEGORY_UI_CHECKS = {"playlist_loaded", "categories_visible", "yedekler_visible"}
CATEGORY_REPORT_KEYS = (TOP_LEVEL_KEYS - {"channel_results"}) | {"category_counts"}


def _count_audit():
    # Keep both the historical direct script entry point and package mode
    # working without requiring an externally provided PYTHONPATH.
    here = pathlib.Path(__file__).resolve().parent
    for directory in (here.parent, here):
        if str(directory) not in sys.path:
            sys.path.insert(0, str(directory))
    from v2 import ibo_import_visibility_audit
    return ibo_import_visibility_audit


def validate_category_report(report, playlist_bytes):
    """Validate a Section 1 count readback without AV, EPG or favorite changes."""
    _session_header(report, CATEGORY_REPORT_KEYS, 2)
    ui = report["ui_checks"]
    if (not isinstance(ui, dict) or set(ui) != CATEGORY_UI_CHECKS
            or any(type(value) is not bool for value in ui.values())):
        raise ValueError("category readback requires explicit playlist and category UI checks")
    errors, refs = report["errors"], report["evidence_refs"]
    if not isinstance(errors, list) or any(not _nonempty(error) for error in errors):
        raise ValueError("errors must be a list of non-empty descriptions")
    if not isinstance(refs, list) or not refs or any(not _nonempty(ref) for ref in refs):
        raise ValueError("session evidence references are required")
    counts = _count_audit().compare_observation(playlist_bytes, {
        "playlist_sha256": report["playlist_sha256"], "counts": report["category_counts"],
    })["device_observation"]
    status = "CATEGORY_COUNTS_MATCH_REQUIRES_HUMAN_REVIEW"
    if counts["full_inventory_counts_match"] is not True:
        status = counts["status"]
    elif errors or not all(ui.values()):
        status = "CATEGORY_READBACK_RECORDED_WITH_FAILURES"
    return {
        "status": status, "scope": "SECTION1_CATEGORY_COUNTS_ONLY",
        "category_observation": counts, "ui_checks_passed": sum(ui.values()),
        "errors_recorded": len(errors), "production_accepted": False,
        "device_payload_digest_verified": False, "device_playback_certified": False,
        "epg_tested": False, "favorites_interaction_tested": False,
        "player_cache_cause_verified": False,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=pathlib.Path, required=True)
    parser.add_argument("--current-playlist", type=pathlib.Path,
                        help="Canonical local bytes for schema 2 category-only evidence")
    args = parser.parse_args()
    text = args.report.read_text(encoding="utf-8")
    if args.current_playlist:
        report = _count_audit().load_observation(text)
        result = validate_category_report(report, args.current_playlist.read_bytes())
    else:
        result = validate_report(json.loads(text))
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()


def validate_import_evidence(report,canonical,imported,*,read_evidence):
    """Validate digest-bound payload and evidence bytes; human origin review remains required."""
    import hashlib
    from v2.ibo_import_visibility_audit import compare_import_payload
    if not isinstance(report,dict):
        raise ValueError("Missing device report")
    result=validate_category_report(report,imported)
    refs=report["evidence_refs"]
    for ref in refs:
        if not SHA256.fullmatch(ref):
            raise ValueError("Evidence reference must be exact SHA-256")
        data=read_evidence(ref)
        if not isinstance(data,bytes) or not 0<len(data)<=64*1024*1024 or hashlib.sha256(data).hexdigest()!=ref:
            raise ValueError("Device evidence digest mismatch")
    compared=compare_import_payload(canonical,imported,{"playlist_sha256":report["playlist_sha256"],"counts":report["category_counts"]})
    return {"status":compared["status"],"category_report":result,"import_comparison":compared,
            "evidence_bytes_verified":True,"production_accepted":False,"player_cache_cause_verified":False}


def validate_favorite_evidence(report, playlist_bytes, *, read_evidence):
    """Revision-bound manual favorite observations; no EPG or playlist writes."""
    import hashlib
    from v2.package_d_ibo_acceptance import inventory
    fields = (TOP_LEVEL_KEYS - {"channel_results", "ui_checks"}) | {"collision_observations"}
    _session_header(report, fields, 3)
    current = inventory(playlist_bytes)
    if report["playlist_sha256"] != current["playlist_sha256"]:
        raise ValueError("Stale favorite observation")
    groups = {g["tvg_id_sha256"]: {r["ordinal"]: r["record_sha256"] for r in g["records"]}
              for g in current["item53"]["collision_review"]}
    observations = report["collision_observations"]
    if not isinstance(observations, list) or not observations:
        raise ValueError("Missing collision observations")
    if not isinstance(report["errors"], list) or any(not _nonempty(x) for x in report["errors"]):
        raise ValueError("Invalid error observations")
    def verify_refs(refs):
        if not isinstance(refs, list) or not refs:
            raise ValueError("Missing evidence")
        for ref in refs:
            if not isinstance(ref, str) or not SHA256.fullmatch(ref):
                raise ValueError("Invalid evidence digest")
            data = read_evidence(ref)
            if not isinstance(data, bytes) or not 0 < len(data) <= 64 * 1024 * 1024 or hashlib.sha256(data).hexdigest() != ref:
                raise ValueError("Evidence digest mismatch")
    verify_refs(report["evidence_refs"])
    seen = set()
    failures = 0
    for row in observations:
        if not isinstance(row, dict) or set(row) != {"group_sha256", "records", "distinct_favorites_observed", "persisted_after_reload", "evidence_refs"}:
            raise ValueError("Invalid favorite observation fields")
        key = row["group_sha256"]
        if not isinstance(key, str) or key in seen or key not in groups:
            raise ValueError("Unknown or duplicate collision group")
        records = row["records"]
        if not isinstance(records, list) or any(not isinstance(x, dict) or set(x) != {"ordinal", "record_sha256"} or type(x["ordinal"]) is not int for x in records):
            raise ValueError("Invalid record bindings")
        if len(records) != len(groups[key]) or {x["ordinal"]: x["record_sha256"] for x in records} != groups[key]:
            raise ValueError("Incomplete collision group binding")
        checks = (row["distinct_favorites_observed"], row["persisted_after_reload"])
        if any(type(x) is not bool for x in checks):
            raise ValueError("Explicit favorite observations required")
        verify_refs(row["evidence_refs"])
        failures += not all(checks)
        seen.add(key)
    return {"status": "OBSERVATIONS_RECORDED_REQUIRES_HUMAN_REVIEW",
            "groups_reviewed": len(seen), "groups_total": len(groups),
            "coverage_complete": seen == set(groups), "groups_with_failures": failures,
            "errors_recorded": len(report["errors"]), "evidence_bytes_verified": True,
            "device_certified": False, "production_accepted": False,
            "playlist_modified": False, "epg_tested": False}
