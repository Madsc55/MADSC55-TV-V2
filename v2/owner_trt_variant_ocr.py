"""One-shot OCR acceptance on two existing, independently linked TRT Haber variants.
No new channel discovery, playlist edits, audio transcription or quality reacceptance.
"""
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urljoin

from v2.owner_ocr_subtitle_followup import (
    OfficialTRTPage, TRT_PAGE, TRT_PARENT, current_targets, ocr_frames, evaluate,
    PLAYLIST_SHA, SIGNED, sha, label_key,
)

BASE = "9513328f828e56d02abd6a95f8c9e23e4849cdaf"
TARGETS = (
    (345, "94367afd6c838e26335b67dad8c198a750459a377c7262cc0fb1edaad0d41dfb",
     "fd47978b37ad69740dbde58b2c8e53fc05e4ffc6fec651380007237a096abf40", ("TRT HABER", "TRTHABER")),
    (1267, "8689eb0a971ce149682e6bd5d1f7b44a01f6fdebe5092e504fed190279fb9cea",
     "f4953401db258c27a0de01d4972ad26d95cd330b401de820e2954067e530428c", ("TRT HABER", "TRTHABER")),
)


def official_variant_links(read, blocked):
    """Fixed page and exact master only. Never fetch any variant or segment here."""
    from v2.shared_url_identity import url_hashes
    from v2.clear_stream_policy import manifest_status
    if url_hashes(TRT_PARENT) & blocked:
        return {}, {"status": "AUTHENTICATED_EXCLUSION_BLOCKED"}
    page = read(TRT_PAGE, 2_000_000, 12)
    text = page.decode("utf-8", "strict")
    parser = OfficialTRTPage()
    parser.feed(text)
    if "trt haber" not in label_key(" ".join(parser.title)):
        return {}, {"status": "PUBLISHER_LABEL_NOT_VERIFIED", "publisher_page_sha256": sha(page)}
    # Exact player source property or a source/video element, not a bare CDN hostname.
    links = set(re.findall(r"""\bsrc\s*:\s*["'](https://tv-trthaber\.medya\.trt\.com\.tr/master\.m3u8)["']""", text)) | parser.sources
    receipt = {"publisher_page_sha256": sha(page)}
    if TRT_PARENT not in links:
        return {}, dict(receipt, status="EXACT_PLAYER_SOURCE_NOT_VERIFIED")
    master = read(TRT_PARENT, 256000, 12)
    receipt["master_sha256"] = sha(master)
    if manifest_status(master) == "ENCRYPTED":
        return {}, dict(receipt, status="ENCRYPTED_MASTER")
    lines = master.decode("utf-8-sig").splitlines()
    if not lines or lines[0].strip() != "#EXTM3U":
        return {}, dict(receipt, status="INVALID_MASTER")
    allowed = {x[2] for x in TARGETS}
    verified = {}
    for previous, line in zip(lines, lines[1:]):
        if not previous.startswith("#EXT-X-STREAM-INF:") or not line or line.startswith("#"):
            continue
        address = urljoin(TRT_PARENT, line)
        identity = sha(address.encode())
        if identity in allowed and not (url_hashes(address) & blocked):
            verified[identity] = address
    return verified, dict(receipt, status="EXACT_OFFICIAL_VARIANTS_OBSERVED",
        master_subtitle_declared=any(l.startswith("#EXT-X-MEDIA:") and re.search(r'(?:^|[:,])TYPE=SUBTITLES(?:,|$)', l) for l in lines))


def main():
    from v2.playlist_parts_manager import ROOT, PLAYLIST
    from v2.package6_setup_security import playlist_integrity
    from v2.step7_existing_health import existing_media_exclusions
    from v2.shared_url_identity import url_hashes
    from v2.stage1_metadata_refresh import fetch, metadata_failure_reason
    from v2.setup_scope_guard import _unique
    from shared_url_safe_probe import owner_iptv_scope, program_table
    from v2.yedekler_quality_review import get_quality_decoder, inspect
    from v2.stream_health_job import write_output

    env = os.environ
    expected = {"GITHUB_REPOSITORY": "Madsc55/MADSC55-TV-V2", "GITHUB_ACTOR": "Madsc55",
                "GITHUB_TRIGGERING_ACTOR": "Madsc55", "GITHUB_REF": "refs/heads/main",
                "GITHUB_EVENT_NAME": "push", "GITHUB_RUN_ATTEMPT": "1", "V2_TRT_VARIANT_BASE": BASE}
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
    targets = current_targets(PLAYLIST.read_bytes(), (ROOT / SIGNED).read_bytes(), TARGETS)
    temp = Path(env["RUNNER_TEMP"]).resolve()
    if temp == ROOT or ROOT in temp.parents or not temp.is_dir():
        raise ValueError("Isolated runner required")
    blocked = existing_media_exclusions(ROOT, temp, env)
    env.pop("V2_ARCHIVE_PASSPHRASE", None)
    exe = get_quality_decoder()
    if not exe:
        raise ValueError("Local decoder unavailable")
    try:
        linked, proof = official_variant_links(fetch, blocked)
    except Exception as exc:
        linked, proof = {}, {"status": metadata_failure_reason(exc)}
    results = []
    for identity, (address, labels) in targets.items():
        captures = []
        verified = linked.get(identity) == address and not (url_hashes(address) & blocked)
        publisher = {**proof, "publisher_url_confirmed": bool(verified)}
        if verified:
            def capture(data, fmt):
                programs = program_table(data) if fmt == "mpegts" else []
                if len(programs) != 1 or not programs[0]["video_pids"] or not programs[0]["audio_pids"]:
                    return {"single_av_program": False, "program_count": len(programs)}
                return {"single_av_program": True, "sample_sha256": sha(data), **ocr_frames(data, fmt, exe, labels)}
            with owner_iptv_scope(address, blocked, {address}, active_audit=True):
                for _ in range(2):
                    rows = inspect(address, exe, timeout=12, seconds=20, language_probe=capture)
                    if len(rows) == 1 and rows[0].get("video") is True and rows[0].get("full_sample") is True and not rows[0].get("quality_flags"):
                        captures.append(rows[0].get("language_review", {}))
        # Master declaration is metadata only; no subtitle acceptance is claimed.
        subtitle = {"status": "NOT_ATTEMPTED_OCR_ONLY"}
        results.append({"url_sha256": identity, "publisher": publisher, "captures": captures, "subtitle": subtitle,
                        "acceptance": evaluate(captures, publisher, subtitle)})
    if playlist_integrity(ROOT) != integrity:
        raise ValueError("Playlist changed")
    report = {"source": {"repository": env["GITHUB_REPOSITORY"], "head_sha": head, "run_id": int(env["GITHUB_RUN_ID"]),
                         "event": "push", "run_attempt": 1}, "playlist_sha256": PLAYLIST_SHA, "results": results,
              "new_discovery": False, "physical_changes": False, "repeated_quality_acceptance_claimed": False}
    write_output(temp / "owner-trt-variant-ocr.json", report, ROOT, temp)
    print("OWNER_TRT_VARIANT_OCR_OBSERVED", len(results), flush=True)


if __name__ == "__main__":
    main()
