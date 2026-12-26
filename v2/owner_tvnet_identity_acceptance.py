"""One exact existing TVNET news record: independent publisher and same-capture identity.
Read-only, authenticated exclusions, no new channel or URL, no duplicate quality acceptance.
"""
import json
import os
import re
import subprocess
from pathlib import Path

from v2.owner_media_engine_acceptance import OfficialPage, label_key, sha, summarize, redacted_attempt
from v2.owner_ocr_subtitle_followup import current_targets, ocr_frames, PLAYLIST_SHA, SIGNED

BASE = "c486e9d5e1030ec04e51f65b2f1c15da9b09aeb7"
PAGE = "https://www.tvnet.com.tr/canli-yayin"
TARGET = (1377, "a1d28422b194944afb5d8eb7fc19efa87a3a017ebd001f805d7c43b9343a2807",
          "9837791759889078ced6b6da31f282014546f750cdfec7e29c20b0ba6113dfbd", ("TVNET", "TV NET"))


def exact_publisher(address, read, blocked):
    from v2.shared_url_identity import url_hashes
    if sha(address.encode()) != TARGET[2]:
        raise ValueError("Wrong pinned URL")
    if url_hashes(address) & blocked:
        return {"status": "AUTHENTICATED_EXCLUSION_BLOCKED"}
    page = read(PAGE, 2_000_000, 12)
    parser = OfficialPage(PAGE)
    parser.feed(page.decode("utf-8", "strict"))
    title = label_key(" ".join(parser.title))
    exact = ("tvnet" in title or "tv net" in title) and address in parser.streams
    return {"status": "EXACT_OFFICIAL_PLAYER_SOURCE" if exact else "EXACT_PLAYER_SOURCE_NOT_VERIFIED",
            "publisher_page_sha256": sha(page), "publisher_url_confirmed": bool(exact)}


def identity_acceptance(attempts, publisher):
    """Two distinct sample hashes, same AV program, two independent OCR frame hashes."""
    result = summarize(attempts, publisher, {})
    frames = []
    for rows in attempts:
        if len(rows) != 1:
            continue
        local = rows[0].get("language_review", {})
        hits = local.get("ocr_frames", {}).get("matching_frame_hashes", [])
        if (local.get("ocr", {}).get("catalogue_label_observed") is True
            and isinstance(hits, list) and hits and all(isinstance(h, str) and re.fullmatch(r"[a-f0-9]{64}", h) for h in hits)):
            frames.append(set(hits))
    distinct_frames = len(frames) == 2 and len(frames[0] | frames[1]) >= 2
    ocr = result["ocr_live_branding_verified"] and distinct_frames
    same = result["publisher_page_and_broadcast_identity_verified"] and ocr
    return {"publisher_page_url_verified": publisher.get("publisher_url_confirmed") is True,
            "asr_live_turkish_samples_verified": result["asr_live_turkish_samples_verified"],
            "ocr_live_branding_verified": bool(ocr),
            "publisher_page_and_broadcast_identity_verified": bool(same),
            "same_capture_full_identity_verified": bool(same),
            "independent_subtitle_language_verified": False, "perceptual_lip_sync_verified": False,
            "publication_authorized": False, "new_quality_acceptance_claimed": False}


def redact(attempts):
    output = []
    for rows in attempts:
        redacted = redacted_attempt(rows)
        for record, original in zip(redacted, rows):
            frames = original.get("language_review", {}).get("ocr_frames", {})
            record["local"]["ocr_frames"] = {k: frames[k] for k in ("frames_observed", "ocr_attempts", "matching_frame_hashes", "branding_seen") if k in frames}
        output.append(redacted)
    return output


def main():
    from v2.playlist_parts_manager import ROOT, PLAYLIST
    from v2.package6_setup_security import playlist_integrity
    from v2.step7_existing_health import existing_media_exclusions
    from v2.shared_url_identity import url_hashes
    from v2.stage1_metadata_refresh import fetch, metadata_failure_reason
    from v2.setup_scope_guard import _unique
    from shared_url_safe_probe import owner_iptv_scope, program_table
    from v2.yedekler_quality_review import get_quality_decoder, inspect
    from v2.stage2_unified_runner import observe_local
    from v2.stream_health_job import write_output
    from faster_whisper import WhisperModel

    env = os.environ
    expected = {"GITHUB_REPOSITORY": "Madsc55/MADSC55-TV-V2", "GITHUB_ACTOR": "Madsc55",
                "GITHUB_TRIGGERING_ACTOR": "Madsc55", "GITHUB_REF": "refs/heads/main",
                "GITHUB_EVENT_NAME": "push", "GITHUB_RUN_ATTEMPT": "1", "V2_TVNET_IDENTITY_BASE": BASE}
    if any(env.get(k) != v for k, v in expected.items()):
        raise ValueError("Exact OWNER one-shot required")
    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes(), object_pairs_hook=_unique)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if (event.get("before") != BASE or event.get("after") != head or head != env["GITHUB_SHA"]
        or subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, text=True).strip()):
        raise ValueError("Unverified MAIN")
    state = json.loads((ROOT / "v2/tasks/state.json").read_bytes(), object_pairs_hook=_unique)
    plan = state["owner_nine_step_plan_20261223"]
    if (plan.get("technical_setup_complete") is not True
        or state["owner_scope_20261222"].get("channel_discovery_on_hold") is not True
        or any(plan.get(k) is not False for k in ("channel_search_enabled", "automatic_merge_enabled", "physical_channel_writes_enabled"))):
        raise ValueError("Read-only limits changed")
    integrity = playlist_integrity(ROOT)
    targets = current_targets(PLAYLIST.read_bytes(), (ROOT / SIGNED).read_bytes(), (TARGET,))
    address, labels = targets[TARGET[2]]
    temp = Path(env["RUNNER_TEMP"]).resolve()
    if temp == ROOT or ROOT in temp.parents or not temp.is_dir():
        raise ValueError("Isolated runner required")
    blocked = existing_media_exclusions(ROOT, temp, env)
    env.pop("V2_ARCHIVE_PASSPHRASE", None)
    publisher = {"status": "AUTHENTICATED_EXCLUSION_BLOCKED"}
    attempts = []
    if not url_hashes(address) & blocked:
        try:
            publisher = exact_publisher(address, fetch, blocked)
        except Exception as exc:
            publisher = {"status": metadata_failure_reason(exc)}
        if publisher.get("publisher_url_confirmed") is True:
            exe = get_quality_decoder()
            if not exe:
                raise ValueError("Local decoder unavailable")
            model = WhisperModel(env["V2_AUDIT_WHISPER_MODEL"], device="cpu", compute_type="int8",
                                 cpu_threads=2, num_workers=1, local_files_only=True)
            def capture(data, fmt):
                programs = program_table(data) if fmt == "mpegts" else []
                if len(programs) != 1 or not programs[0]["video_pids"] or not programs[0]["audio_pids"]:
                    return {"capture_status": "UNVERIFIED_PROGRAM", "program_count": len(programs)}
                local = observe_local(data, fmt, exe, model, identity_labels=labels)
                frames = ocr_frames(data, fmt, exe, labels)
                # The only accepted brand observation is from exact multi-frame OCR on these same bytes.
                local["ocr"] = {"catalogue_label_observed": frames["branding_seen"]}
                local["ocr_frames"] = frames
                local.update(single_av_program=True, program_count=1,
                             program_sha256=sha(json.dumps(programs[0], sort_keys=True).encode()))
                return local
            with owner_iptv_scope(address, blocked, {address}, active_audit=True):
                for _ in range(2):
                    attempts.append(inspect(address, exe, seconds=20, timeout=180, language_probe=capture))
    if playlist_integrity(ROOT) != integrity:
        raise ValueError("Playlist changed")
    report = {"source": {"repository": env["GITHUB_REPOSITORY"], "head_sha": head, "run_id": int(env["GITHUB_RUN_ID"]),
                         "event": "push", "run_attempt": 1}, "playlist_sha256": PLAYLIST_SHA,
              "target_url_sha256": TARGET[2], "target_record_sha256": TARGET[1], "publisher": publisher,
              "attempts": redact(attempts), "subtitle": {"status": "NOT_ATTEMPTED_IDENTITY_ONLY"},
              "acceptance": identity_acceptance(attempts, publisher), "new_discovery": False, "physical_changes": False}
    write_output(temp / "owner-tvnet-identity-acceptance.json", report, ROOT, temp)
    print("OWNER_TVNET_IDENTITY_OBSERVED", publisher.get("status"), len(attempts), flush=True)


if __name__ == "__main__":
    main()
