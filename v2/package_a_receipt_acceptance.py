"""Read-only receipt completeness checks; not a publication gate."""
import json
from pathlib import Path
import os
from v2.package2_connectors import registry
from v2.official_youtube_links import PUBLISHERS
from v2.package3_common_engine import reviewed_provider_inventory
from v2.owner_country_scope import CANCELLED_STATUS, cancelled_catalogue

ROOT = Path(__file__).parent
def exact(rows, field, expected, predicate):
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        return False
    ids = [r.get(field) for r in rows]
    return (len(ids) == len(expected)
            and all(isinstance(value, str) and value for value in ids)
            and set(ids) == set(expected) and all(predicate(r) for r in rows))

def evaluate(receipt, inventory, sources):
    dispositions = inventory.get("readonly_catalogue_dispositions", {})
    catalogues = inventory["catalogues"]
    expected = {r["id"] for r in catalogues}
    providers = registry()
    provider_inventory = reviewed_provider_inventory(sources, {}, {})
    coverage = set(provider_inventory) == set(providers) and {i for p in provider_inventory.values() for i in p["catalogues"]} == (expected - {k for k, v in dispositions.items() if v == "PASSIVE_ALIAS"})
    cancelled = {r["id"] for r in catalogues if cancelled_catalogue(r)}
    def expected_status(row):
        key = row["id"]
        if key in cancelled:
            return CANCELLED_STATUS
        disposition = dispositions.get(key)
        return disposition if disposition in {"KALICI_404_PASIF", "PASSIVE_ALIAS"} else "CATALOGUE_DOCUMENT_OBSERVED"
    observed = exact(receipt.get("catalogues"), "id", expected,
                     lambda r: r.get("status") == expected_status(r))
    rows = receipt.get("catalogues", [])
    by_id = {r["id"]: r for r in rows} if observed else {}
    observed = observed and all(by_id.get(target, {}).get("status") == "CATALOGUE_DOCUMENT_OBSERVED" for target in inventory.get("catalogue_aliases", {}).values())
    # Cancelled dedicated scopes remain accounted for, never observed/accepted.
    kktc = False
    provider_receipts = exact(receipt.get("providers"), "provider", providers, lambda r: isinstance(r.get("status"), str) and bool(r["status"].strip()))
    links = exact(receipt.get("publishers"), "publisher", {r[0] for r in PUBLISHERS}, lambda r: r.get("publisher_domain_verified") is True)
    # No trusted independent rights evidence is supplied by these HTTP receipts.
    return {"item28": {"configured_routing_inventory_complete": coverage, "provider_receipts_complete": provider_receipts, "catalogue_access_complete": observed, "kktc_document_observed": kktc, "kktc_discovery_status": CANCELLED_STATUS, "owner_cancelled_catalogue_ids": sorted(cancelled), "accepted": False},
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


def reconcile_ab_receipts(raw, expected_playlist_sha256, audit_zip, audit_zip_sha256,
                          source_receipt_bytes, source_receipt_sha256, inventory, sources):
    """Join independently pinned A and B receipts without treating setup as access.

    A historical receipt is not silently rebound to the current playlist.
    Source connectivity evidence cannot certify AV or distribution rights.
    """
    import hashlib
    import re
    from v2.package_a_receipt_comparison import load_receipt, inventory as audit_inventory, recent_coverage
    from v2.playlist_parts_manager import split_records
    from v2.package3_common_engine import unique_checkpoint_keys
    from v2.source_live_readonly import setup_disposition
    if not isinstance(raw,bytes) or hashlib.sha256(raw).hexdigest()!=expected_playlist_sha256:
        raise ValueError("Current playlist digest mismatch")
    if (not isinstance(source_receipt_bytes,bytes) or not 0<len(source_receipt_bytes)<=64*1024*1024
            or hashlib.sha256(source_receipt_bytes).hexdigest()!=source_receipt_sha256):
        raise ValueError("Source receipt digest mismatch")
    receipt=json.loads(source_receipt_bytes,object_pairs_hook=unique_checkpoint_keys)
    if not isinstance(receipt, dict) or any(receipt.get(k) is not False for k in ("channel_discovery","playlist_modified","publication_authorized")):
        raise ValueError("Source receipt is outside read-only scope")
    audit=load_receipt(audit_zip,audit_zip_sha256)
    index=audit_inventory(audit)
    current=audit.get("playlist_sha256")==expected_playlist_sha256
    if current:
        rows=split_records(raw)[1]
        for position,(identity,_,_) in index.items():
            if position>len(rows) or hashlib.sha256(rows[position-1]).hexdigest()!=identity[0]:
                raise ValueError("Current audit record digest mismatch")
    provider_rows=receipt.get("providers")
    if not exact(provider_rows,"provider",registry(),lambda r:isinstance(r.get("status"),str) and bool(r["status"].strip())):
        raise ValueError("Incomplete provider receipt")
    pending=[]
    for row in provider_rows:
        if row["status"]=="RETIRED":
            continue
        if row["status"]!="ACCESS_VERIFIED":
            pending.append(dict(provider=row["provider"],status=setup_disposition(row["status"],row.get("diagnostic_status")),
                                full_api_accepted=False))
    result=evaluate(receipt,inventory,sources)
    return dict(playlist_sha256=expected_playlist_sha256,audit_zip_sha256=audit_zip_sha256,
                source_receipt_sha256=source_receipt_sha256,audit_revision_status="CURRENT" if current else "HISTORICAL_ONLY",
                audited_records=len(index),sample_coverage=recent_coverage(audit,index),
                provider_pending=sorted(pending,key=lambda r:r["provider"]),source_setup=result,
                production_accepted=False,publication_authorized=False,playlist_modified=False)
