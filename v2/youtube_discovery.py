#!/usr/bin/env python3
"""Find candidate live Turkish TV broadcasts on YouTube without changing the playlist.

Discovery is advisory: YouTube page URLs are not direct IBO-compatible stream URLs.
"""
import concurrent.futures
import datetime
import json
import pathlib
import re
import shutil
import subprocess

if __package__:
    from .owner_metadata_filter import excluded_metadata
else:
    from owner_metadata_filter import excluded_metadata

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "v2/reports/youtube-live-candidates.json"
QUERIES = [
    "Türkiye televizyon canlı yayın resmi",
    "Türk haber kanalı canlı yayın resmi",
    "yerel televizyon canlı yayın Türkiye",
    "TRT canlı yayın resmi",
    "Türk spor televizyonu canlı yayın",
    "Türk müzik televizyonu canlı yayın resmi",
    "Türk belgesel televizyonu canlı yayın resmi",
    "Türk dini televizyon kanalı canlı yayın resmi",
    "Türk çocuk televizyonu canlı yayın resmi",
    "Türkiye bölgesel yerel TV canlı yayın",
    "Türkçe Avrupa televizyonu canlı yayın resmi",
    "Azərbaycan televiziya canlı yayım rəsmi",
    "Azerbaycan TV canlı yayın resmi",
    "Azərbaycanca xəbər kanalı canlı yayım",
    "Azerbaycan diaspora televizyon canlı yayın",
    "Rec TV canlı yayın resmi",
    "Gopik TV canlı yayın resmi",
    "Güneş TV canlı yayın resmi",
    "KKTC televizyon canlı yayın resmi",
    "Türkmenistan türkmençe televizyon canlı yayın resmi",
    "Kazakistan қазақша телеарна тікелей эфир",
    "Özbekistan o‘zbekcha telekanal jonli efir",
    "Kırgızistan кыргызча телеканал түз эфир",
    "Almanya Türkçe televizyon canlı yayın resmi",
    "Hollanda Türkçe televizyon canlı yayın resmi",
    "Fransa Belçika Türkçe televizyon canlı yayın resmi",
    "Avusturya İsviçre Türkçe televizyon canlı yayın resmi",
    "İngiltere ABD Türkçe televizyon canlı yayın resmi",
    "Balkanlar Rusya Türkçe televizyon canlı yayın resmi",
    "EURO D EURO STAR SHOW TÜRK ATV AVRUPA canlı yayın resmi",
]
def query_region(query):
    value = str(query).casefold()
    for token, region in (("kktc", "CY-NORTH"), ("türkmenistan", "TM"), ("kazakistan", "KZ"),
                          ("özbekistan", "UZ"), ("kırgızistan", "KG")):
        if token in value:
            return region
    if any(place in value for place in ("avrupa", "almanya", "hollanda", "fransa", "avusturya",
                                        "ingiltere", "i̇ngiltere", "balkanlar", "diaspora")):
        return "WORLD"
    if any(token in value for token in ("azərbaycan", "azerbaycan", "azərbaycanca")):
        return "AZ"
    if any(token in value for token in ("türkiye", "türk", "turk", "trt")):
        return "TR"
    return "WORLD"


def search(query):
    command = ["yt-dlp", "--flat-playlist", "--dump-single-json", "--no-warnings",
               "--socket-timeout", "10", f"ytsearch15:{query}"]
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=45)
        if p.returncode != 0:
            return [], "SEARCH_FAILED"
        data = json.loads(p.stdout)
        found = []
        for item in data.get("entries") or []:
            if not isinstance(item, dict):
                continue
            if excluded_metadata(dict(item, name=item.get("title"),
                                      tvg_name=item.get("channel") or item.get("uploader"))):
                continue
            video_id = item.get("id") or ""
            if not isinstance(video_id, str) or len(video_id) != 11 or not all(c.isascii() and (c.isalnum() or c in "_-") for c in video_id):
                continue
            found.append({"video_id": video_id, "title": str(item.get("title") or "")[:200],
                          "channel": str(item.get("channel") or item.get("uploader") or "")[:120],
                          "url": f"https://www.youtube.com/watch?v={video_id}",
                          "region": query_region(query),
                          "status": "DISCOVERED_NOT_LIVE_VERIFIED"})
        return found, None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return [], "SEARCH_TIMEOUT_OR_ERROR"

def verify_detailed(item, runner=None):
    """Distinguish upstream metadata failures from truly non-live broadcasts.

    Never include raw yt-dlp stderr, stream URLs or tokens in public reports.
    A search result title saying "LIVE" is not proof of a live broadcast.
    """
    runner = subprocess.run if runner is None else runner
    url = item.get("url") if isinstance(item, dict) else None
    match = re.fullmatch(r"https://www\.youtube\.com/watch\?v=([A-Za-z0-9_-]{11})", url or "") if isinstance(url, str) else None
    if not match or ("video_id" in item and item["video_id"] != match[1]):
        return "UNVERIFIED", "INVALID_VIDEO_IDENTITY"
    try:
        p = runner(["yt-dlp", "--skip-download", "--dump-single-json", "--no-warnings",
                    "--socket-timeout", "8", item["url"]],
                   capture_output=True, text=True, timeout=24)
        if p.returncode != 0:
            error = str(getattr(p, "stderr", "") or "").casefold()
            if ("429" in error or "too many requests" in error
                    or "rate limit" in error):
                return "UNVERIFIED", "UPSTREAM_RATE_LIMITED"
            if "403" in error or "forbidden" in error:
                return "UNVERIFIED", "UPSTREAM_ACCESS_DENIED"
            if "sign in" in error or "login" in error or "cookies" in error:
                return "UNVERIFIED", "SIGN_IN_REQUIRED"
            if "unavailable" in error or "private video" in error:
                return "UNVERIFIED", "VIDEO_UNAVAILABLE"
            return "UNVERIFIED", "YTDLP_METADATA_FAILED"
        meta = json.loads(p.stdout)
        if not isinstance(meta, dict):
            return "UNVERIFIED", "INVALID_METADATA"
        if meta.get("id") is not None and meta["id"] != match[1]:
            return "UNVERIFIED", "VIDEO_IDENTITY_MISMATCH"
        live_status = meta.get("live_status")
        boolean_live = meta.get("is_live")
        known_not_live = live_status in ("not_live", "was_live", "post_live", "upcoming")
        if (boolean_live is True and known_not_live) or (boolean_live is False and live_status == "is_live"):
            return "UNVERIFIED", "CONFLICTING_LIVE_METADATA"
        if boolean_live is True or live_status == "is_live":
            return "LIVE_METADATA_VERIFIED", None
        if boolean_live is False or known_not_live:
            return "NOT_CURRENTLY_LIVE", None
        return "UNVERIFIED", "LIVE_STATUS_MISSING"
    except subprocess.TimeoutExpired:
        return "UNVERIFIED", "METADATA_TIMEOUT"
    except (OSError, ValueError, TypeError):
        return "UNVERIFIED", "METADATA_READ_ERROR"


def verify(item):
    """Compatibility wrapper for callers only needing the status."""
    return verify_detailed(item)[0]

def main():
    from v2.package7_manual_discovery import require_owner_context
    import os
    from pathlib import Path
    require_owner_context(os.environ, json.loads((Path(__file__).resolve().parent / "tasks/state.json").read_text(encoding="utf-8")))
    if not shutil.which("yt-dlp"):
        raise SystemExit("yt-dlp required")
    results, errors, seen = [], [], set()
    for query in QUERIES:
        items, error = search(query)
        if error:
            errors.append({"query": query, "reason": error})
        for item in items:
            if item["video_id"] in seen:
                continue
            seen.add(item["video_id"])
            results.append(item)
    # Keep network work bounded. Never promote YouTube URLs as direct IBO streams.
    # Verify the full deduplicated discovery set, not an arbitrary first-40 slice.
    # Bounded concurrency avoids serial per-video waits on slow upstream responses.
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        verification = list(pool.map(verify_detailed, results))
    verification_counts, failure_categories = {}, {}
    for item, (status, reason) in zip(results, verification):
        item["status"] = status
        verification_counts[status] = verification_counts.get(status, 0) + 1
        if reason is not None:
            failure_categories[reason] = failure_categories.get(reason, 0) + 1
    report = {"created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "policy": "ADVISORY_ONLY_NO_PLAYLIST_WRITES_NO_AUTOMATIC_IBO_IMPORT",
              "queries": QUERIES, "errors": errors, "results": results,
              "live_verified": verification_counts.get("LIVE_METADATA_VERIFIED", 0),
              "videos_checked": len(results),
              "verification_counts": verification_counts,
              "verification_failure_categories": failure_categories,
              "metadata_verification_complete": bool(results) and not errors and verification_counts.get("UNVERIFIED", 0) == 0,
              "publisher_identity_verified": False, "redistribution_authorization_verified": False,
              "device_playback_tested": False,
              "verified_live_pages": [x for x in results if x["status"] == "LIVE_METADATA_VERIFIED"]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("YouTube discovered:", len(results), "live metadata verified:", report["live_verified"], "query errors:", len(errors))
if __name__ == "__main__":
    main()
