"""Offline inventory of sources already named in the V2 plan.

Run with python -m v2.source_platform_inventory. Inventory is not authorization,
provider search coverage, or a switch for enabling any discovery path.
"""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from .official_youtube_links import PUBLISHERS
from .source_provider_setup import FIXTURES
from .source_metadata_adapters import CATALOGUE_REPOSITORIES
from .source_pages_setup import FIXTURES as PAGES_FIXTURES
from .source_setup_metadata_search import (
    FIXTURES as METADATA_FIXTURES, SCOPE as METADATA_SCOPE, REPOSITORY_SETUP_PROVIDERS,
    operation_for, outcome_for, ACCESS_RECHECK_PROVIDERS, RECHECK_RECEIPT, PAGURE_ARCHIVE,
)
from .source_setup_pinned_file import validated_statuses as verified_pinned_file

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "v2" / "config"
REPORTS = ROOT / "v2" / "reports"
RECEIPTS = (REPORTS / "non-tv-provider-setup-20261206.json",
            REPORTS / "non-tv-provider-setup-expansion-20261206.json",
            REPORTS / "non-tv-provider-site-connections-20261207.json",
            REPORTS / "non-tv-provider-public-pages-20261207.json",
            REPORTS / "non-tv-provider-connection-evidence-20261207.json")
CATALOGUE_RECEIPT = REPORTS / "public-catalogue-site-identities-20261207.json"
PUBLISHER_RECEIPT = REPORTS / "official-youtube-publisher-links-20261207.json"
PAGES_RECEIPT = REPORTS / "non-tv-pages-deployments-20261206.json"
METADATA_OPERATIONS_RECEIPT = REPORTS / "non-tv-package1-metadata-20261207.json"
REPOSITORY_SETUP_RECEIPT = REPORTS / "non-tv-repository-source-checks-20261207.json"
PINNED_FILE_RECEIPT = REPORTS / "non-tv-pinned-file-mirrors-20261207.json"
PHASES = ("source_inventory", "source_adapter_setup_and_verification",
          "channel_discovery_after_system_completion")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verified_pages(receipt):
    if (receipt.get("scope") != "NON_TV_PAGES_DEPLOYMENT_ONLY"
            or receipt.get("channel_search_ran") is not False
            or receipt.get("stream_requested") is not False
            or receipt.get("search_adapter_acceptance_complete") is not False):
        raise ValueError("Receipt is not a Pages setup check")
    import re
    rows = receipt.get("results")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Pages receipt does not match fixed deployment")
    results = {}
    for row in rows:
        provider = row.get("provider")
        status = row.get("status")
        if not isinstance(provider, str) or not isinstance(status, str):
            raise ValueError("Pages receipt does not match fixed deployment")
        fixture = PAGES_FIXTURES.get(provider)
        if (provider in results or fixture is None or row.get("endpoint") != fixture[1]
                or row.get("host") != urlsplit(fixture[1]).hostname
                or (status not in {"PAGES_DEPLOYMENT_OK", "SIZE_LIMIT", "UNEXPECTED_TYPE", "UNEXPECTED_PAGE", "READ_OR_DECODE_ERROR"}
                    and not re.fullmatch(r"HTTP_[1-5][0-9]{2}", status))
                or (status == "PAGES_DEPLOYMENT_OK" and row.get("title") != fixture[2])
                or ("body_sha256" in row and (not isinstance(row["body_sha256"], str)
                     or not re.fullmatch(r"[a-f0-9]{64}", row["body_sha256"])))):
            raise ValueError("Pages receipt does not match fixed deployment")
        results[provider] = row["status"]
    return results


def verified_catalogue_sites(receipt):
    if (receipt.get("scope") != "FIXED_PUBLIC_SOURCE_METADATA_IDENTITIES_ONLY"
            or any(receipt.get(flag) is not False for flag in (
                "channel_search_ran", "stream_requested", "search_adapter_acceptance_complete"))):
        raise ValueError("Receipt is not a fixed catalogue site identity check")
    results = {}
    for row in receipt["results"]:
        provider = row["provider"]
        expected = CATALOGUE_REPOSITORIES.get(provider)
        status = row["status"]
        if provider in results or expected is None:
            raise ValueError("Unknown or duplicate catalogue site")
        if status == "METADATA_IDENTITY_OK":
            metadata = row.get("metadata")
            if (not isinstance(metadata, dict) or metadata.get("identifier") != expected
                    or metadata.get("kind") != "public_repository"
                    or type(metadata.get("repository_id")) is not int or metadata["repository_id"] <= 0):
                raise ValueError("Catalogue site identity does not match the fixed repository")
        results[provider] = status
    return results


def verified_publisher_links(receipt):
    if (receipt.get("scope") != "FIRST_PARTY_CHANNEL_LINK_METADATA_ONLY"
            or any(receipt.get(flag) is not False for flag in (
                "youtube_pages_requested", "live_status_verified", "device_playback_tested",
                "redistribution_authorization_verified"))):
        raise ValueError("Receipt is not a first-party publisher link check")
    expected = {name: (page, youtube) for name, page, youtube in PUBLISHERS}
    observed = {}
    for row in receipt["results"]:
        name = row["channel"]
        pair = row["publisher_page"], row["youtube_channel_page"]
        if name in observed or expected.get(name) != pair:
            raise ValueError("Publisher link receipt does not match the fixed site and channel")
        observed[name] = row["status"]
    return {
        "configured_publisher_pages": len(expected),
        "checked_publisher_pages": len(observed),
        "confirmed_first_party_links": sum(status == "PUBLISHER_LINK_CONFIRMED" for status in observed.values()),
        "publisher_roster_complete": False,
        "youtube_pages_requested": False,
    }


def verified_metadata_operations(receipt):
    flags = ("channel_search_ran", "media_requested", "playlist_modified", "full_provider_coverage_verified")
    if receipt.get("scope") != METADATA_SCOPE or any(receipt.get(f) is not False for f in flags):
        raise ValueError("Receipt is not a bounded source setup check")
    outcomes = {}
    for row in receipt["results"]:
        provider = row["provider"]
        expected = METADATA_FIXTURES.get(provider)
        identity = row["item"], row["endpoint"], row["expected_identity"]
        operation = operation_for(provider)
        if provider in outcomes or expected != identity or row["operation"] != operation:
            raise ValueError("Receipt does not match configured source operation")
        if (row["status"] in {"FIXED_PROJECT_IDENTITY_OK", "FIXED_SEARCH_OK"}
                and (row["status"] != outcome_for(provider)
                     or not re.fullmatch(r"[a-f0-9]{64}", str(row.get("sha256"))))):
            raise ValueError("Successful source receipt must match its operation and digest")
        if row["status"] in {"RATE_LIMITED", "COOLDOWN_ACTIVE", "SERVICE_COOLDOWN"}:
            deadline = row.get("retry_not_before")
            if type(deadline) is not int or deadline <= 0:
                raise ValueError("Invalid source cooldown receipt")
        if row["status"] == "RETIRED_STATIC" and (
                provider != "pagure" or row.get("requests") != 0 or row.get("archive_reference") != PAGURE_ARCHIVE):
            raise ValueError("Invalid retired provider receipt")
        outcomes[provider] = {
            "operation": operation, "status": row["status"],
            **({"http_status": row["http_status"]} if "http_status" in row else {}),
            **({"retry_not_before": row["retry_not_before"]} if "retry_not_before" in row else {}),
        }
    return outcomes


def inventory(platforms=None, catalogues=None, receipts=None):
    if platforms is None:
        platforms = read(CONFIG / "source_platforms.json")["platforms"]
    if catalogues is None:
        catalogues = read(CONFIG / "sources.json")["sources"]
    if receipts is None:
        receipts = [read(path) for path in RECEIPTS]
    facts = {}
    for receipt in receipts:
        if (receipt.get("scope") != "NON_TV_PROVIDER_SETUP_ONLY"
                or receipt.get("channel_search_ran") is not False
                or receipt.get("stream_requested") is not False):
            raise ValueError("Receipt is not a neutral provider setup check")
        for result in receipt["results"]:
            provider = result["provider"]
            if provider in facts:
                raise ValueError("Duplicate fixture receipt")
            fixture = FIXTURES.get(provider)
            if fixture is None or (result["endpoint"], result["check"]) != fixture[:2]:
                raise ValueError("Receipt does not match the fixed endpoint and check")
            facts[provider] = result["status"]
    pages = verified_pages(read(PAGES_RECEIPT))
    publisher_links = verified_publisher_links(read(PUBLISHER_RECEIPT))
    catalogue_sites = verified_catalogue_sites(read(CATALOGUE_RECEIPT))
    metadata_operations = verified_metadata_operations(read(METADATA_OPERATIONS_RECEIPT))
    repository_setup = verified_metadata_operations(read(REPOSITORY_SETUP_RECEIPT))
    if repository_setup.keys() != REPOSITORY_SETUP_PROVIDERS.keys():
        raise ValueError("Wrong bounded repository setup fixtures")
    repository_setup = {REPOSITORY_SETUP_PROVIDERS[key]: value for key, value in repository_setup.items()}
    recheck = verified_metadata_operations(read(RECHECK_RECEIPT))
    if recheck.keys() != ACCESS_RECHECK_PROVIDERS.keys():
        raise ValueError("Wrong bounded provider access recheck fixtures")
    recheck = {ACCESS_RECHECK_PROVIDERS[key]: value for key, value in recheck.items()}
    pinned_file = verified_pinned_file(read(PINNED_FILE_RECEIPT))
    ids, fixtures, rows = set(), set(), []
    for row in platforms:
        key = row["id"]
        fixture = row.get("fixture_id")
        connection = row.get("connection_fixture_id")
        bindings = [value for value in (fixture, connection) if value]
        if key in ids or len(set(bindings)) != len(bindings) or fixtures.intersection(bindings):
            raise ValueError("Duplicate platform or fixture binding")
        ids.add(key)
        fixtures.update(bindings)
        rows.append({
            **row,
            "adapter_status": "EXISTING_UNVERIFIED" if row.get("existing_adapter_file") else "NO_ADAPTER_LISTED",
            "identity_adapter_status": ("EXISTING_UNVERIFIED"
                                        if row.get("metadata_identity_adapter_file")
                                        else "NO_ADAPTER_LISTED"),
            "setup_fixture_status": facts.get(fixture, "NOT_CHECKED"),
            **({"pages_deployment_status": pages.get(key, "NOT_CHECKED")} if row["family"] == "pages" else {}),
            **({"connection_fixture_status": facts.get(connection, "NOT_CHECKED")} if connection else {}),
            **({"catalogue_site_status": catalogue_sites[key]} if key in catalogue_sites else {}),
            **({"publisher_link_evidence": publisher_links} if key in {"official-broadcasters", "youtube"} else {}),
            **({"fixed_metadata_operation": metadata_operations[key]} if key in metadata_operations else {}),
            **({"repository_setup_operation": repository_setup[key]} if key in repository_setup else {}),
            **({"fixed_access_recheck": recheck[key]} if key in recheck else {}),
            **({"pinned_file_status": pinned_file[key]} if key in pinned_file else {}),
            "channel_search_verified": False,
        })
    if set(pages) - {row["id"] for row in rows if row["family"] == "pages"}:
        raise ValueError("Pages receipt contains an unlisted deployment")
    if set(facts) - fixtures:
        raise ValueError("Setup receipt contains an unlisted platform fixture")
    # Keep configured catalogue IDs/hosts visible without reading any actual catalogue
    # or exposing URL paths from this report.
    metadata = [{"id": row["id"], "scope": row["scope"], "host": urlsplit(row["url"]).hostname}
                for row in catalogues]
    return {"schema": 1, "phase": PHASES[0], "phases": list(PHASES),
            "platforms": rows, "configured_catalogues": metadata,
            "channel_search_ran": False, "stream_requested": False}


if __name__ == "__main__":
    print(json.dumps(inventory(), indent=2, ensure_ascii=False))
