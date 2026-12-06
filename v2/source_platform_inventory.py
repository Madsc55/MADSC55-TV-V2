"""Offline inventory of sources already named in the V2 plan.

Run with python -m v2.source_platform_inventory. Inventory is not authorization,
provider search coverage, or a switch for enabling any discovery path.
"""
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "v2" / "config"
RECEIPT = ROOT / "v2" / "reports" / "non-tv-provider-setup-20261206.json"
PHASES = ("source_inventory", "source_adapter_setup_and_verification",
          "channel_discovery_after_system_completion")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inventory(platforms=None, catalogues=None, receipt=None):
    if platforms is None:
        platforms = read(CONFIG / "source_platforms.json")["platforms"]
    if catalogues is None:
        catalogues = read(CONFIG / "sources.json")["sources"]
    if receipt is None:
        receipt = read(RECEIPT)
    facts = {}
    if (receipt.get("scope") == "NON_TV_PROVIDER_SETUP_ONLY"
            and receipt.get("channel_search_ran") is False
            and receipt.get("stream_requested") is False):
        for result in receipt["results"]:
            if result["provider"] in facts:
                raise ValueError("Duplicate fixture receipt")
            facts[result["provider"]] = result["status"]
    ids, fixtures, rows = set(), set(), []
    for row in platforms:
        key = row["id"]
        fixture = row.get("fixture_id")
        if key in ids or (fixture and fixture in fixtures):
            raise ValueError("Duplicate platform or fixture binding")
        ids.add(key)
        if fixture:
            fixtures.add(fixture)
        rows.append({
            **row,
            "adapter_status": "EXISTING_UNVERIFIED" if row.get("existing_adapter_file") else "NO_ADAPTER_LISTED",
            "setup_fixture_status": facts.get(fixture, "NOT_CHECKED"),
            "channel_search_verified": False,
        })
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
