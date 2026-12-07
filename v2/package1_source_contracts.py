"""Offline-only source preflight for Package 1 items 11–16."""
import hashlib
import json
import re
from collections import Counter
from urllib.parse import urlsplit

from v2 import discover
from v2.block3_turkic_admission import PROVIDERS
from v2.discovery_34 import TARGET_IPTV_QUERIES
from v2.official_youtube_links import PUBLISHERS, channel_url
from v2.paket4_sources import collect
from v2.source_platform_inventory import (
    CATALOGUE_RECEIPT, PUBLISHER_RECEIPT, REPORTS, verified_catalogue_sites, verified_publisher_links,
)
from v2.stage1_metadata_refresh import directory_index

BRAVE = "https://api.search.brave.com/res/v1/web/search"
YOUTUBE = "https://youtube.googleapis.com/youtube/v3/channels"
MAX_RESPONSE = 128 * 1024
MAX_SEARCH_RESULTS = 5
ROSTER = "historical-publisher-page-connection-recheck-20261207.json"
FOLLOWUP = "historical-publisher-followup-20261207.json"


def brave_plan(query):
    if query not in TARGET_IPTV_QUERIES:
        raise ValueError("Query is not on the exact Turkish setup list")
    return {"endpoint": BRAVE, "params": {"q": query, "count": MAX_SEARCH_RESULTS, "offset": 0}}


def parse_json(raw):
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_RESPONSE:
        raise ValueError("Invalid fixture size")
    value = json.loads(raw)
    if not isinstance(value, dict) or "error" in value or "errors" in value:
        raise ValueError("Invalid fixture response")
    return value


def brave_fixture(query, raw):
    brave_plan(query)
    doc = parse_json(raw)
    echoed, web = doc.get("query"), doc.get("web")
    rows = web.get("results") if isinstance(web, dict) else None
    if (doc.get("type") != "search" or not isinstance(echoed, dict) or echoed.get("original") != query
            or not isinstance(rows, list) or len(rows) > MAX_SEARCH_RESULTS
            or any(not isinstance(row, dict) or not isinstance(row.get("url"), str) for row in rows)):
        raise ValueError("Brave response does not match the fixed query")
    # Search hints never enter the candidate queue or become publisher evidence.
    return {"unverified_result_count": len(rows), "candidate_urls_emitted": 0}


def confirmed_channels(receipt):
    verified_publisher_links(receipt)
    return [row["channel"] for row in receipt["results"] if row["status"] == "PUBLISHER_LINK_CONFIRMED"]


def youtube_metadata_plan(receipt, name):
    linked = confirmed_channels(receipt)
    if name not in linked:
        raise ValueError("Publisher has no matching channel link receipt")
    link = next(channel_url(candidate) for label, _, candidate in PUBLISHERS if label == name)
    path = urlsplit(link).path
    if path.startswith("/channel/"):
        field, value = "id", path.removeprefix("/channel/")
    elif path.startswith("/@"):
        field, value = "forHandle", path[1:]
    else:
        # Legacy custom routes do not by themselves establish a handle or channel ID.
        return None
    return {"endpoint": YOUTUBE, "params": {"part": "snippet", field: value}}


def youtube_metadata_fixture(receipt, name, raw):
    plan = youtube_metadata_plan(receipt, name)
    if plan is None:
        raise ValueError("Legacy route needs independent channel ID evidence")
    doc = parse_json(raw)
    rows = doc.get("items")
    if (doc.get("kind") != "youtube#channelListResponse" or not isinstance(rows, list)
            or len(rows) != 1 or not isinstance(rows[0], dict) or "nextPageToken" in doc):
        raise ValueError("YouTube response is not a single channel")
    row = rows[0]
    cid, snippet = row.get("id"), row.get("snippet")
    if not isinstance(cid, str) or not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", cid) or not isinstance(snippet, dict):
        raise ValueError("Invalid YouTube channel identity")
    params = plan["params"]
    if "id" in params:
        expected = cid == params["id"]
    else:
        handle = snippet.get("customUrl")
        expected = isinstance(handle, str) and handle.casefold() == params["forHandle"].casefold()
    if not expected:
        raise ValueError("YouTube fixture did not match the publisher link")
    return {"matched_channel": True, "live_status_verified": False, "redistribution_verified": False}


def publisher_headers(roster_raw, followup_raw):
    historical, followup = json.loads(roster_raw), json.loads(followup_raw)
    for doc, scope in ((historical, "RECONSTRUCTED_HISTORICAL_PUBLISHER_PAGE_HEADERS_ONLY"),
                       (followup, "EXISTING_PUBLISHER_CONNECTION_FOLLOWUP")):
        if doc.get("scope") != scope or any(doc.get(k) is not False for k in (
                "page_bodies_read", "channel_search_ran", "stream_requested")):
            raise ValueError("Not a headers-only receipt")
        hashes = [row["page_sha256"] for row in doc["results"]]
        counts = Counter(row["status"] for row in doc["results"])
        if (len(set(hashes)) != len(hashes) or any(not re.fullmatch(r"[a-f0-9]{64}", s) for s in hashes)
                or dict(counts) != doc["counts"]):
            raise ValueError("Publisher receipt counts do not match its rows")
    prior = {row["page_sha256"]: row["host"] for row in historical["results"]}
    if (followup["prior_report_sha256"] != hashlib.sha256(roster_raw).hexdigest()
            or followup.get("cross_host_redirects_followed") != 0
            or any(prior.get(row["page_sha256"]) != row["host"] for row in followup["results"])):
        raise ValueError("Follow-up does not match the prior roster")
    final = historical["final_counts"]
    if any(type(n) is not int or n < 0 for n in final.values()) or sum(final.values()) != len(prior):
        raise ValueError("Final publisher count does not match the prior roster")
    return {"historical_roster": len(prior), "reachable_in_base_receipt": final.get("PUBLISHER_HTML_REACHABLE", 0),
            "followup_checks": len(followup["results"]), "full_source_acceptance": False}


def offline_pipeline():
    good = "https://example.invalid/fixture-approved"
    foreign = "https://example.invalid/fixture-foreign"
    forbidden = "https://example.invalid/fixture-private"
    inventory = ("#EXTM3U\n#EXTINF:-1,Türk synthetic fixture\n" + good + "\n"
                 "#EXTINF:-1,Foreign synthetic fixture\n" + foreign + "\n"
                 "#EXTINF:-1 drm=\"true\",Private fixture\n" + forbidden + "\n")
    _, parsed = discover.parse_inventory(inventory)
    if len(parsed) != 3:
        raise ValueError("Unexpected synthetic catalogue parse")
    try:
        discover.parse_inventory("#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXTINF:6,\nsegment.ts\n")
    except discover.NoChannelInventory:
        pass
    else:
        raise ValueError("Playback manifest was treated as a channel catalogue")
    index = directory_index(
        [{"id": "T.tr", "name": "Turkish synthetic", "country": "TR"},
         {"id": "F.us", "name": "Foreign synthetic", "country": "US"},
         {"id": "D.tr", "name": "Protected synthetic", "country": "TR", "drm": True}],
        [{"channel": "T.tr", "url": good}, {"channel": "F.us", "url": foreign},
         {"channel": "D.tr", "url": forbidden}], [])
    urls = tuple(row["url"] for row in parsed)
    adapters = {provider: (lambda: urls) for provider in PROVIDERS}

    def unavailable():
        raise ValueError("ASSET_HTTP_429")

    adapters["gist"] = unavailable
    observed, outcomes = collect(index, adapters)
    if observed != [(good, sorted(PROVIDERS - {"gist"}))] or outcomes["gist"]["status"] != "INCOMPLETE":
        raise ValueError("Common collector failed its offline contract")
    return {"synthetic_catalogue_rows": len(parsed), "synthetic_metadata_hints": len(observed),
            "source_failure_isolated": True, "admitted_or_written_rows": 0}


def preflight():
    receipt = json.loads(PUBLISHER_RECEIPT.read_bytes())
    linked = confirmed_channels(receipt)
    plans = [youtube_metadata_plan(receipt, name) for name in linked]
    contracts = []
    for query in TARGET_IPTV_QUERIES:
        fixture = json.dumps({"type": "search", "query": {"original": query},
                              "web": {"results": [{"url": "https://example.invalid/hint"}]}}).encode()
        contracts.append(brave_fixture(query, fixture))
    catalogues = verified_catalogue_sites(json.loads(CATALOGUE_RECEIPT.read_bytes()))
    return {"scope": "PACKAGE_1_ITEMS_11_TO_16_OFFLINE_SETUP_CONTRACTS",
            "items": {
                11: {"brave_synthetic_query_contracts": len(contracts),
                     "live_search": "NOT_RUN", "google_custom_search": "LEGACY_ONLY"},
                12: {"known_publisher_links": len(linked), "channel_metadata_plans": sum(p is not None for p in plans),
                     "legacy_links_needing_identity": sum(p is None for p in plans), "youtube_requested": False},
                13: publisher_headers((REPORTS / ROSTER).read_bytes(), (REPORTS / FOLLOWUP).read_bytes()),
                14: {"m3u_inventory_and_hls_distinguished_offline": True},
                15: {"replayed_catalogue_repository_identity_status": catalogues},
                16: offline_pipeline(),
            }, "channel_search_ran": False, "streams_requested": False, "playlist_modified": False,
            "task_closures": []}


if __name__ == "__main__":
    print(json.dumps(preflight(), indent=2))
