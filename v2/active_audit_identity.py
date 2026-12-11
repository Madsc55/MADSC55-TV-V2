"""Read-only directory and publisher checks for records in the current AV audit."""

import json
from http.client import HTTPException
from concurrent.futures import ThreadPoolExecutor

from v2.shared_url_safe_probe import SafeFetchError
from v2.playlist_parts_manager import checksum
from v2.stage1_metadata_refresh import (
    API, MAX_PUBLISHER_PAGES, PublisherPage, directory_index, directory_match, fetch, metadata_failure_reason,
    normalized_label, playlist_rows, target_directory_channel,
)


def review_identities(raw, report, *, read=fetch):
    if checksum(raw) != report["playlist_sha256"]:
        raise ValueError("AV report and playlist snapshots differ")
    directory = []
    sources = {}
    try:
        for name in ("channels", "streams", "logos"):
            payload = read(API + name + ".json", 25_000_000)
            values = json.loads(payload)
            if not isinstance(values, list):
                raise ValueError("Invalid directory")
            directory.append(values)
            sources[name] = checksum(payload)
        index = directory_index(*directory)
    except (ValueError, OSError, HTTPException, SafeFetchError) as error:
        return {"status": "DIRECTORY_UNAVAILABLE", "reason": metadata_failure_reason(error),
                "source_sha256": sources}

    inventory = {row["position"]: row for row in playlist_rows(raw)}
    findings = []
    matches = []
    for result in report["results"]:
        for record in result["records"]:
            row = inventory[record["position"]]
            if row["record_sha256"] != record["record_sha256"]:
                raise ValueError("AV record digest mismatch")
            finding = {"position": row["position"], "record_sha256": row["record_sha256"],
                       "status": "DIRECTORY_MATCH_UNVERIFIED"}
            findings.append(finding)
            if row.get("invalid") or record.get("program_number") is not None or any(
                    attempt.get("multiprogram") for attempt in result["attempts"]):
                continue
            match = directory_match(row, index)
            if match:
                channel_id, _ = next(iter(index[1][row["url"]]))
                if target_directory_channel(index[0][channel_id][0]):
                    matches.append((row, match, finding))

    def publisher(site):
        try:
            data = read(site, 2_000_000, 6)
            page = PublisherPage(site)
            page.feed(data.decode("utf-8"))
            return page, checksum(data), "PAGE_READ"
        except (ValueError, OSError, HTTPException, SafeFetchError) as error:
            return None, None, metadata_failure_reason(error)

    sites = sorted({match[1] for _, match, _ in matches})
    with ThreadPoolExecutor(max_workers=4) as pool:
        pages = dict(zip(sites, pool.map(publisher, sites[:MAX_PUBLISHER_PAGES])))
    for row, (expected, site, labels, logos), finding in matches:
        page, digest, status = pages.get(site, (None, None, "PAGE_BUDGET_REACHED"))
        finding.update(status="DIRECTORY_ONLY", channel_id=expected,
                       publisher_status=status, publisher_page_sha256=digest)
        names = {normalized_label(label) for label in labels}
        if page and row["url"] in page.streams and names.intersection(map(normalized_label, page.labels)):
            finding["status"] = "PUBLISHER_LABEL_AND_STREAM_MATCH"
            finding["published_logo_url_matches"] = bool(row["logo"] in logos and any(
                url == row["logo"] and normalized_label(alt) in names for url, alt in page.images))
    return {"status": "REVIEWED", "source_sha256": sources, "records": findings}
