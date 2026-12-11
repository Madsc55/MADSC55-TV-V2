"""Read-only acceptance aggregation; never grants production authorization."""
from v2.package_b_readonly_acceptance import archive_coverage
from v2.discovery_archive_readiness import verify_url_coverage
from v2.package_c_isolated_acceptance import logo_receipt, publisher_logo_link_receipt, sha

def archive_receipt(deleted, dedup, env, blocked_urls, distinct_urls):
    try:
        coverage = archive_coverage(deleted, dedup, env)
        witnesses = verify_url_coverage(
            deleted, dedup, deleted_sha256=env["DELETED_BROKEN_ARCHIVE_SHA256"],
            dedup_sha256=env["DEDUP_ARCHIVE_SHA256"],
            secret=env["V2_ARCHIVE_PASSPHRASE"],
            expected_urls=blocked_urls, distinct_urls=distinct_urls)
        return {"status": "AUTHENTICATED_WITNESSES_VERIFIED",
                "coverage": coverage, "witnesses": witnesses,
                "full_legacy_coverage_verified": False}
    except Exception:
        return {"status": "MISSING_OR_UNVERIFIED_INPUT",
                "full_legacy_coverage_verified": False}

def logo_acceptance(entries, *, asset_check=logo_receipt, publisher_check=publisher_logo_link_receipt):
    # Only existing approved registry entries may be supplied by the caller.
    rows = []
    seen = set()
    for entry in entries:
        key = (entry["publisher_page"], entry["logo_url"], entry["logo_sha256"])
        if key in seen:
            continue
        seen.add(key)
        asset = asset_check(entry)
        publisher = publisher_check(entry)
        rows.append({"asset_url_sha256": sha(key[1].encode()),
                     "publisher_page_sha256": sha(key[0].encode()),
                     "registered_sha256": key[2],
                     "status": asset["status"],
                     "digest_verified": asset.get("observed_sha256") == key[2],
                     "publisher_link_observed": publisher.get("publisher_logo_link_observed") is True,
                     "independent_identity_verified": False})
    return {"rows": rows, "independent_identity_verified": False,
            "publication_authorized": False, "playlist_modified": False}
