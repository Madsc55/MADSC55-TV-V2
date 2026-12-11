"""Read-only receipt completeness checks; not a publication gate."""
import json
from pathlib import Path
import os
from v2.package2_connectors import registry
from v2.official_youtube_links import PUBLISHERS
from v2.package3_common_engine import reviewed_provider_inventory

ROOT = Path(__file__).parent
def exact(rows, field, expected, predicate):
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        return False
    ids = [r.get(field) for r in rows]
    return len(ids) == len(expected) and set(ids) == set(expected) and all(predicate(r) for r in rows)

def evaluate(receipt, inventory, sources):
    dispositions = inventory.get("readonly_catalogue_dispositions", {})
    catalogues = inventory["catalogues"]
    expected = {r["id"] for r in catalogues}
    providers = registry()
    provider_inventory = reviewed_provider_inventory(sources, {}, {})
    coverage = set(provider_inventory) == set(providers) and {i for p in provider_inventory.values() for i in p["catalogues"]} == (expected - {k for k, v in dispositions.items() if v == "PASSIVE_ALIAS"})
    observed = exact(receipt.get("catalogues"), "id", expected, lambda r: r.get("status") == (dispositions[r["id"]] if dispositions.get(r["id"]) in {"KALICI_404_PASIF", "PASSIVE_ALIAS"} else "CATALOGUE_DOCUMENT_OBSERVED"))
    rows = receipt.get("catalogues", [])
    by_id = {r["id"]: r for r in rows}
    observed = observed and all(by_id.get(target, {}).get("status") == "CATALOGUE_DOCUMENT_OBSERVED" for target in inventory.get("catalogue_aliases", {}).values())
    kktc = any(r.get("scope") == "CY-NORTH" and dispositions.get(r["id"]) != "KALICI_404_PASIF" and any(o.get("id") == r["id"] and o.get("status") == "CATALOGUE_DOCUMENT_OBSERVED" for o in rows) for r in catalogues)
    provider_receipts = exact(receipt.get("providers"), "provider", providers, lambda r: True)
    links = exact(receipt.get("publishers"), "publisher", {r[0] for r in PUBLISHERS}, lambda r: r.get("publisher_domain_verified") is True)
    # No trusted independent rights evidence is supplied by these HTTP receipts.
    return {"item28": {"configured_routing_inventory_complete": coverage, "provider_receipts_complete": provider_receipts, "catalogue_access_complete": observed, "kktc_document_observed": kktc, "accepted": False},
            "item29": {"accepted": False, "reason": "INDEPENDENT_RIGHTS_AND_CONTENT_FRESHNESS_PENDING"},
            "item30": {"registered_first_party_links_verified": links, "accepted": False},
            "publication_authorized": False, "channel_discovery": False}

def main():
    temp = Path(os.environ["RUNNER_TEMP"])
    receipt = json.loads((temp/"source-live-receipt.json").read_text())
    inventory = json.loads((ROOT/"config/catalogue_access_inventory.json").read_text())
    sources = json.loads((ROOT/"config/sources.json").read_text())["sources"]
    result = evaluate(receipt, inventory, sources)
    (temp/"package-a-acceptance.json").write_text(json.dumps(result, indent=2))
if __name__ == "__main__":
    main()
