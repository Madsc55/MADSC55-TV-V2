"""Reconcile actual existing-media receipts without any network or production admission.

Standalone detector observations and the strict combined production gate are
different facts. A silence interval does not erase an independently decoded OCR
frame or detected speech, but must never qualify that sample for the strict gate.
"""
import hashlib
import json
import re
from pathlib import Path

from v2.owner_media_engine_acceptance import finite_number
from v2.setup_scope_guard import _unique

CHECKPOINT = "d3589f17ea6755fa25b41f865c7dec98e38fbbff"
PLAYLIST_SHA = "48a7c7bc68963d2223032ec895a9cc75690e5bc3d8d899c7b2bd781883b58bae"
ILKE = "7a9a514c7b93bf56a0223dfdcf289822429772e1b47eb12a06e40508a134bfa7"
TVNET = "9837791759889078ced6b6da31f282014546f750cdfec7e29c20b0ba6113dfbd"
TRT = {"fd47978b37ad69740dbde58b2c8e53fc05e4ffc6fec651380007237a096abf40",
       "f4953401db258c27a0de01d4972ad26d95cd330b401de820e2954067e530428c"}
INPUTS = {
    "ilke_media": ("owner-media-engine-acceptance-20261226.json", "bca9703bbd4f5ca312658b2ddcac8804e104f352488a363947e4d8f1f9836cb7",
                   "f41cdf2b56b7bd88600aacc7997f3f5bf17e501b", 51944281815, ILKE),
    "ilke_ocr": ("owner-ocr-subtitle-followup-20261226.json", "965363810e26a7bc2333dc0adf5774b7db2419a28d55ca23416ca4ceed1024e4",
                 "ef0f207feca35b0154619072666c4c51e6764909", 51951526101, None),
    "trt_exclusion": ("owner-trt-variant-ocr-20261226.json", "7338138fa696fa05c4c4445366f12f7156a2c52f85bd82b2ffe99ad54fd446ce",
                      "d443d8049f3cd52b34d95a44a566afc6f90c7542", 51968136374, None),
    "tvnet_initial": ("owner-tvnet-identity-acceptance-20261226.json", "4c96492cc2817c4adf68266426f0226ba30851222ed9e6347e1dd2686d01f8ff",
                      "96ec03064fd794926db8176f183b2de16d694be0", 51974233268, TVNET),
    "tvnet_completion": ("owner-tvnet-identity-completion-20261226.json", "e425fa9b586c510d7ae2644f3943f3e7d7e2b7b91d2041ca736d4e77c1dc0d9a",
                         "bbcb8790c1f9618ff0a750f95d90bb128efab6b7", 51975865677, TVNET),
}
OUTPUT = "v2/reports/owner-media-engine-live-evidence-reconciliation-20261226.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def hex64(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def load_receipts(root):
    root = Path(root)
    result = {}
    for key, (filename, pin, head, run, target) in INPUTS.items():
        raw = (root / "v2/reports" / filename).read_bytes()
        if digest(raw) != pin:
            raise ValueError(f"{key}: exact actual receipt digest mismatch")
        value = json.loads(raw, object_pairs_hook=_unique)
        if (value.get("source") != {"repository":"Madsc55/MADSC55-TV-V2", "head_sha":head,
                                    "run_id":run, "event":"push", "run_attempt":1}
            or value.get("playlist_sha256") != PLAYLIST_SHA or value.get("physical_changes") is not False
            or value.get("new_discovery") is not False
            or (target is not None and value.get("target_url_sha256") != target)):
            raise ValueError(f"{key}: actual source or scope mismatch")
        if target is not None and value.get("acceptance", {}).get("publication_authorized") is not False:
            raise ValueError(f"{key}: publication claim forbidden")
        if target is None and any(r.get("acceptance", {}).get("publication_authorized") is not False for r in value["results"]):
            raise ValueError(f"{key}: publication claim forbidden")
        result[key] = value
    prior, completion = result["tvnet_initial"], result["tvnet_completion"]
    if (completion.get("prior_receipt_sha256") != INPUTS["tvnet_initial"][1]
        or completion.get("prior_receipt_run") != INPUTS["tvnet_initial"][3]
        or completion.get("prior_flagged_sample_reused") is not False
        or prior["target_record_sha256"] != completion["target_record_sha256"]):
        raise ValueError("TVNET prior receipt binding mismatch")
    if ({r["url_sha256"] for r in result["trt_exclusion"]["results"]} != TRT
        or any(r["publisher"].get("status") != "AUTHENTICATED_EXCLUSION_BLOCKED" or r["captures"]
               for r in result["trt_exclusion"]["results"])):
        raise ValueError("TRT exclusion evidence not preserved")
    return result


def observed_samples(reports):
    """Deduplicate by actual sample digest, never by title or MPEG program alone."""
    groups = {}
    sample_targets = {}
    for report in reports:
        if report["publisher"].get("publisher_url_confirmed") is not True:
            continue
        target = report["target_url_sha256"]
        for rows in report["attempts"]:
            if not isinstance(rows, list) or len(rows) != 1:
                continue
            r = rows[0]
            l = r.get("local", {})
            if not (r.get("video") is True and r.get("audio") is True and r.get("full_sample") is True
                    and r.get("contiguous_timestamps") is True and l.get("status") == "CAPTURED"
                    and l.get("single_av_program") is True and l.get("program_count") == 1
                    and hex64(l.get("sample_sha256")) and hex64(l.get("program_sha256"))):
                continue
            flags = r.get("quality_flags")
            if not isinstance(flags, list) or any(flag != "SILENCE_INTERVAL" for flag in flags):
                continue
            frame_info = l.get("ocr_frames", {})
            frames = frame_info.get("matching_frame_hashes", [])
            brand = (l.get("branding_seen") is True and frame_info.get("branding_seen") is True
                     and isinstance(frames, list) and bool(frames) and all(hex64(h) for h in frames))
            speech = (l.get("speech_detected") is True and l.get("language") in {"tr", "tur"}
                      and finite_number(l.get("confidence"), .8, 1))
            sample = {"sample_sha256": l["sample_sha256"], "program_sha256": l["program_sha256"],
                      "quality_flags": flags, "speech": speech, "speech_confidence": l.get("confidence") if speech else None,
                      "brand": brand, "frame_hashes": sorted(set(frames)) if brand else [],
                      "av_timestamp_aligned": r.get("av_timestamp_evidence", {}).get("status") == "AV_TIMESTAMP_ALIGNED"}
            previous_target = sample_targets.setdefault(sample["sample_sha256"], target)
            if previous_target != target:
                raise ValueError("Identical sample assigned to distinct sources")
            group = groups.setdefault(target, {})
            old = group.get(sample["sample_sha256"])
            if old is not None and old != sample:
                raise ValueError("Conflicting repeated sample")
            group[sample["sample_sha256"]] = sample
    return groups


def reconcile(root):
    receipts = load_receipts(root)
    ilke = receipts["ilke_media"]
    tv = receipts["tvnet_initial"]
    more = receipts["tvnet_completion"]
    groups = observed_samples([ilke,tv,more])
    all_samples = [a for g in groups.values() for a in g.values()]
    tv_samples = list(groups.get(TVNET, {}).values())
    brand = [a for a in tv_samples if a["brand"]]
    speech = [a for a in tv_samples if a["speech"]]
    same_observed = [a for a in brand if a["speech"]]
    clean_pair = [a for a in same_observed if not a["quality_flags"] and a["av_timestamp_aligned"]]
    frames = {f for a in brand for f in a["frame_hashes"]}
    program_consistent = len({a["program_sha256"] for a in same_observed}) == 1
    detector_observed = len(brand) >= 2 and len(frames) >= 2 and len(speech) >= 2
    exact_publisher_observation = (tv["publisher"]["publisher_url_confirmed"] is True and
                                   len(same_observed) >= 2 and len(frames) >= 2 and program_consistent)
    # Strict acceptance is not inferred from diagnostic results. Only actual runner
    # receipts can grant it. The current two clean paired samples are still missing.
    actual_strict = any(a["acceptance"].get("same_capture_full_identity_verified") is True or
                        a["acceptance"].get("publisher_page_and_broadcast_identity_verified") is True
                        for a in (ilke,tv,more))
    publisher_strict = actual_strict and len(clean_pair) >= 2 and program_consistent
    av_observed = ilke["acceptance"].get("av_timestamp_alignment_verified") is True
    perceptual = any(a["acceptance"].get("perceptual_lip_sync_verified") is True for a in (ilke,tv,more))
    quality = ilke["acceptance"].get("quality_metrics_verified") is True
    rows = {
       "dash_live": {"motor_live_evidence_verified":False,"strict_acceptance":False,
                     "reason":"NO_ELIGIBLE_OFFICIAL_DASH", "scope":ilke["dash_scope"]},
       "mpts_pid_live": {"motor_live_evidence_verified":False,"strict_acceptance":False,
                         "reason":"NO_VERIFIED_MULTIPROGRAM_INPUT", "scope":ilke["mpts_scope"]},
       "av_synchronization": {"motor_live_evidence_verified":av_observed,"strict_acceptance":av_observed and perceptual,
                              "timestamp_alignment_verified":av_observed,
                              "perceptual_lip_sync_verified":perceptual,
                              "distinct_aligned_samples":sum(a["av_timestamp_aligned"] for a in all_samples)},
       "independent_broadcaster_identity": {"motor_live_evidence_verified":exact_publisher_observation,
                                          "strict_acceptance":publisher_strict,"official_exact_tvnet_source_verified":tv["publisher"].get("publisher_url_confirmed") is True,
                                          "same_capture_observed_samples":len(same_observed),
                                          "clean_same_capture_samples":len(clean_pair),
                                          "strict_production_gate_unchanged":True},
       "asr_ocr_live": {"motor_live_evidence_verified":detector_observed,"strict_acceptance":publisher_strict,
                        "distinct_tvnet_speech_samples":len(speech),"distinct_tvnet_ocr_positive_samples":len(brand),
                        "distinct_tvnet_ocr_matching_frames":len(frames),
                        "distinct_all_speech_samples":sum(a["speech"] for a in all_samples),
                        "sample_quality_flags_preserved":True},
       "subtitle_language_live": {"motor_live_evidence_verified":False,"strict_acceptance":False,
                                  "reason":"NO_ACTUAL_VERIFIED_SUBTITLE_CUES"},
       "new_quality_metrics": {"motor_live_evidence_verified":quality,"strict_acceptance":quality,
                               "source_run":INPUTS["ilke_media"][3]},
    }
    total = len(rows)
    motor = sum(row["motor_live_evidence_verified"] for row in rows.values())
    strict = sum(row["strict_acceptance"] for row in rows.values())
    return {"schema":1,"checkpoint_main":CHECKPOINT,"playlist_sha256":PLAYLIST_SHA,
            "source_receipts":{k:{"path":"v2/reports/"+v[0],"sha256":v[1],"run_id":v[3],"head_sha":v[2]} for k,v in INPUTS.items()},
            "items":rows,"counts":{"total":total,"motor_live_evidence_verified":motor,
                                 "strict_accepted":strict,"partial_live_evidence":motor-strict,"no_eligible_live_evidence":total-motor},
            "read_only":True,"network_requests":0,"production_admission_authorized":False,
            "playlist_modified":False,"new_discovery":False,"strict_gate_changed":False}


def serialized(root):
    return json.dumps(reconcile(root), ensure_ascii=False, sort_keys=True, indent=2) + "\n"


if __name__ == "__main__":
    from v2.playlist_parts_manager import ROOT
    print(serialized(ROOT), end="")
