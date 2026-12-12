"""Read-only length retry for the short-sample cohort of MAIN run 48957443497."""

import json
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

from shared_url_safe_probe import owner_iptv_scope, program_table
from v2.active_target_tv_audit import select
from v2.package2_sample_review import sample_review
from v2.playlist_parts_manager import ROOT, checksum
from v2.shared_url_identity import normalized_url
from v2.stage2_unified_runner import local_measurement
from v2.yedekler_quality_review import inspect

PLAYLIST_SHA = "f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf"
QUEUE_SHA = "0cfba13ae4528d6aec4cb2bb873ec90caf99bf36b9bae44022213eff611cbcc7"
QUEUE = ROOT / "v2/tasks/quality_retry_48957443497.json"


def targets(raw):
    queue = QUEUE.read_bytes()
    if checksum(raw) != PLAYLIST_SHA or checksum(queue) != QUEUE_SHA:
        raise ValueError("Short-sample retry snapshot mismatch")
    wanted = set(json.loads(queue))
    groups = defaultdict(list)
    for row in select(raw, owner_category_review=True)[0]:
        if row["position"] in wanted:
            if row["program_number"] is not None:
                raise ValueError("Program selector outside retry scope")
            groups[normalized_url(row["url"])].append(row)
    if {r["position"] for rows in groups.values() for r in rows} != wanted:
        raise ValueError("Incomplete retry inventory")
    return list(groups.values())


def capture(url, exe):
    def measure(data, fmt):
        if fmt != "mpegts" or len(program_table(data)) != 1:
            return {}
        return {"sample_sha256": checksum(data), "measurements": local_measurement(data, fmt)}

    with owner_iptv_scope(url, frozenset(), {url}, active_audit=True):
        results = inspect(url, exe, seconds=20, language_probe=measure)
    if len(results) != 1:
        return {"status": "INCOMPLETE_SEGMENT_CAPTURE", "video": False, "audio": False}
    quality = results[0].copy()
    sample = quality.pop("language_review", None)
    if not quality.get("contiguous_timestamps"):
        quality["full_sample"] = False
    if not sample:
        return {"status": quality["status"], "video": False, "audio": False}
    return {"status": quality["status"], "video": quality["video"], "audio": quality["audio"],
            "media_observation": {"status": "SAMPLE_OBSERVED",
                                  "sample": dict(sample, sample_quality=quality)}}


def review(groups, exe, *, probe=capture, pause=time.sleep):
    def observe(rows):
        return probe(rows[0]["url"], exe)

    with ThreadPoolExecutor(max_workers=4) as pool:
        first = list(pool.map(observe, groups))
        pause(21)
        second = list(pool.map(observe, groups))
    counts = Counter()
    results = []
    for rows, one, two in zip(groups, first, second, strict=True):
        attempts = [one, two]
        status, flags, score = sample_review(rows[0], attempts)
        counts[status] += len(rows)
        results.append({"url_sha256": checksum(normalized_url(rows[0]["url"]).encode()),
                        "positions": [r["position"] for r in rows], "attempts": attempts,
                        "decision": status, "defects": flags, "measured_score": score})
    return {"scope": "SHORT_QUALITY_SAMPLES_ONLY", "source_run": 48957443497,
            "playlist_sha256": PLAYLIST_SHA, "decision_counts": counts, "results": results,
            "continuous_playback_verified": False, "publication_authorized": False,
            "playlist_modified": False}
