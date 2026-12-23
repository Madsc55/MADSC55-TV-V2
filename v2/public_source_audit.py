#!/usr/bin/env python3
"""Public, credential-free IPTV source audit. Never edits protected playlists.
Produces evidence of real HTTP source retrieval and candidate counts; not AV proof.
"""
import concurrent.futures
import json
import pathlib
import urllib.request
import urllib.error
from datetime import datetime, timezone
from real_ibo_scan import parse_m3u, tr_az, ROOT
from v2.discover import entries as policy_entries, excluded_claim

MAIN_IBO_READ_ONLY = "https://raw.githubusercontent.com/Madsc55/MADSC55-TV-V2/main/MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"

def inspect(source):
    sid, url = source["id"], source["url"]
    out = {"id": sid, "url": url, "status": "failed", "total": 0, "tr_az_candidates": 0, "candidate_urls": []}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MADSC55-TV-V2-public-audit/1"})
        with urllib.request.urlopen(req, timeout=20) as response:
            data = response.read(25_000_001)
        if len(data) > 25_000_000:
            raise ValueError("source exceeds 25MB")
        entries = list(policy_entries(data.decode("utf-8-sig")))
        selected = [x["url"] for x in entries if not excluded_claim(x)
                    and tr_az(x, source.get("scope", "candidate"))]
        out.update(status="ok", total=len(entries),
                   tr_az_candidates=len(selected), candidate_urls=selected)
    except (OSError, ValueError, UnicodeError, urllib.error.URLError) as exc:
        out["error"] = type(exc).__name__
    return out

def main(candidate_sink=None):
    sources = json.loads((ROOT / "v2/config/sources.json").read_text(encoding="utf-8"))["sources"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(inspect, sources))
    unique_urls = set().union(*(set(x["candidate_urls"]) for x in results))
    if candidate_sink is not None:
        candidate_sink(unique_urls)
    # Reference may be unavailable; keep valid discovery evidence but never claim
    # that candidates are absent from the protected IBO playlist.
    main_urls = None
    main_reference_error = None
    try:
        main_request = urllib.request.Request(MAIN_IBO_READ_ONLY, headers={"User-Agent": "MADSC55-TV-V2-public-audit/1"})
        with urllib.request.urlopen(main_request, timeout=30) as response:
            main_bytes = response.read(25_000_001)
        if len(main_bytes) > 25_000_000:
            raise ValueError("Protected main playlist exceeds size limit")
        parsed_urls = {x["url"] for x in parse_m3u(main_bytes)}
        if not parsed_urls:
            raise ValueError("Protected main playlist empty")
        main_urls = parsed_urls
    except (OSError, ValueError, UnicodeError, urllib.error.URLError) as exc:
        main_reference_error = type(exc).__name__ + (f": HTTP {exc.code}" if isinstance(exc, urllib.error.HTTPError) else "")
    # Keep individual stream URLs out of public reports; only aggregate counts are published.
    for item in results:
        item["unique_candidate_urls"] = len(set(item.pop("candidate_urls")))
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "kind": "REAL_NETWORK_SOURCE_AUDIT_NOT_AV_VERIFICATION",
        "sources_configured": len(sources),
        "sources_ok": sum(x["status"] == "ok" for x in results),
        "sources_failed": sum(x["status"] != "ok" for x in results),
        "candidate_occurrences_not_deduplicated": sum(x["tr_az_candidates"] for x in results),
        "unique_candidate_urls_across_sources": len(unique_urls),
        "real_main_ibo_reference": MAIN_IBO_READ_ONLY,
        "real_main_ibo_url_count": len(main_urls) if main_urls is not None else None,
        "candidate_urls_already_in_main": len(unique_urls & main_urls) if main_urls is not None else None,
        "new_candidate_urls_not_in_main_unverified": len(unique_urls - main_urls) if main_urls is not None else None,
        "main_reference_error": main_reference_error,
        "main_comparison_status": "OK" if main_urls is not None else "UNAVAILABLE_NO_NEW_CANDIDATE_CLAIM",
        "language_is_metadata_inference_not_audio_verified": True,
        "sources": results,
        "protected_playlist_modified": False,
        "ibo_packages_produced": False,
    }
    dest = ROOT / "v2/reports/public-source-audit.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["sources_ok"] == 0:
        raise SystemExit("All sources failed: no usable source audit")

# Previously observed failures remain visible even if a different catalogue works.
UNRESOLVED_CATALOGUES = frozenset({
    "iptv-org-gitlab-tur", "iptv-org-gitlab-tr", "onureroz-turk-index",
    "onureroz-turk-all", "onureroz-turk-karma", "onureroz-world-index",
})


def configured_coverage_plan(config):
    """Offline metadata coverage only, with no automatic fallback or network call."""
    from v2.source_metadata_checkpoint import AUDIT_SCOPES, select_sources
    from v2.package3_common_engine import configured_adapters
    sources = select_sources(config, [row["id"] for row in config["sources"]
                                     if row.get("kind") == "m3u" and row.get("scope") in AUDIT_SCOPES])
    adapters = configured_adapters(sources)
    direct = {row["scope"] for row in sources}
    ids = {row["id"] for row in sources}
    return {"configured_catalogues": len(sources),
            "common_adapter_ids": sorted(adapters),
            "unresolved_catalogues": sorted(UNRESOLVED_CATALOGUES & ids),
            "missing_historical_catalogues": sorted(UNRESOLVED_CATALOGUES - ids),
            "independent_cy_north_configured": any(
                row["scope"] == "CY-NORTH" and row.get("connector") != "iptv-org"
                for row in sources),
            "direct_target_scopes": sorted(direct),
            "diaspora_catalogues_configured": bool(direct & {"world", "SE"}),
            "live_access_verified": False, "publication_allowed": False,
            "channel_discovery": False}


if __name__ == "__main__":
    from v2.setup_scope_guard import require_setup_release
    require_setup_release("discovery")
    main()
