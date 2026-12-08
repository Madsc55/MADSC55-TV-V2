#!/usr/bin/env python3
"""Read-only official Turkish broadcaster directory; no scraping of protected streams."""
import argparse
from collections import Counter, defaultdict
import datetime
import json
import pathlib
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "v2/reports/official-tv-sites.json"
URL = "https://iptv-org.github.io/api/channels.json"
FEEDS_URL = "https://iptv-org.github.io/api/feeds.json"
MAX_BYTES = 30_000_000

if __package__:
    from .owner_metadata_filter import excluded_metadata, target_channel
else:
    from owner_metadata_filter import excluded_metadata, target_channel


def select_official_sites(catalog, worldwide=False):
    sites = []
    seen = set()
    for item in catalog:
        if not isinstance(item, dict) or item.get("is_nsfw") or item.get("closed"):
            continue
        country = str(item.get("country") or "").upper()
        if not worldwide and country not in ("TR", "AZ"):
            continue
        url = item.get("website") or ""
        if not isinstance(url, str):
            continue
        try:
            parsed = urllib.parse.urlsplit(url)
            parsed.port
        except ValueError:
            continue
        if (parsed.scheme != "https" or not parsed.hostname
                or parsed.username or parsed.password):
            continue
        host = parsed.hostname.lower().rstrip(".")
        if host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
            continue
        key = (item.get("id"), parsed.hostname.lower())
        if key in seen:
            continue
        seen.add(key)
        sites.append({
            "channel_id": str(item.get("id") or ""),
            "name": str(item.get("name") or ""),
            "official_site": url,
            "domain": parsed.hostname.lower(),
            "country": country,
            "status": "DIRECTORY_REFERENCE_ONLY_NOT_STREAM_VERIFIED",
        })
    return sites


def target_sites(channels, feeds):
    """Select station websites only. A matching feed does not qualify sibling streams."""
    if not isinstance(channels, list) or not isinstance(feeds, list):
        raise ValueError("Invalid official directory")
    channel_counts = Counter(c["id"] for c in channels if isinstance(c, dict)
                             and isinstance(c.get("id"), str))
    by_station = defaultdict(dict)
    for feed in feeds:
        if not isinstance(feed, dict):
            continue
        cid, fid = feed.get("channel"), feed.get("id")
        if not isinstance(cid, str) or not isinstance(fid, str) or not fid:
            continue
        station = by_station[cid]
        station[fid] = None if fid in station else feed

    selected = []
    for channel in channels:
        if not isinstance(channel, dict):
            continue
        cid = channel.get("id")
        if not isinstance(cid, str) or not cid or channel_counts[cid] != 1 or excluded_metadata(channel):
            continue
        country = str(channel.get("country") or "").upper()
        station = dict(channel, country=country)
        variants = by_station.get(cid)
        if variants:
            eligible = any(feed is not None and not excluded_metadata(feed) and
                           target_channel(dict(station, languages=feed.get("languages") or
                                               feed.get("language") or station.get("languages")))
                           for feed in variants.values())
        else:
            eligible = target_channel(station)
        if eligible:
            selected.append(station)
    return select_official_sites(selected, worldwide=True)


def read_directory(url, limit):
    req = urllib.request.Request(url, headers={"User-Agent": "MADSC55-V2-Official-Sites/1.0"})
    with urllib.request.urlopen(req, timeout=35) as res:
        raw = res.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Official directory exceeds size limit")
    return raw


def discover_target_sites(read=read_directory):
    channels = json.loads(read(URL, MAX_BYTES))
    feeds = json.loads(read(FEEDS_URL, MAX_BYTES))
    return target_sites(channels, feeds)


def main():
    from v2.package7_manual_discovery import require_owner_context
    import os
    from pathlib import Path
    require_owner_context(os.environ, json.loads((Path(__file__).resolve().parent / "tasks/state.json").read_text(encoding="utf-8")))
    parser = argparse.ArgumentParser()
    parser.add_argument("--worldwide", action="store_true",
                        help="Include Turkish-language diaspora stations (already enabled)")
    parser.parse_args()
    sites = discover_target_sites()
    report = {"created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "source": URL, "feed_source": FEEDS_URL, "scope": "TURKIC_AND_TURKISH_DIASPORA",
              "policy": "READ_ONLY_NO_PLAYLIST_CHANGES_NO_DRM_BYPASS",
              "count": len(sites), "channels": sites}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Official TV sites discovered:", len(sites), "scope:", report["scope"])


if __name__ == "__main__":
    main()
