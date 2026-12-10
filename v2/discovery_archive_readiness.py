"""Check the two production exclusion inputs offline without revealing records."""
import argparse
import json
import os
from pathlib import Path
import re

from v2.package_a_transaction import authenticated_blocks
from v2.playlist_parts_manager import checksum
from v2.secure_archive import _read_regular_bounded

MAX_ARCHIVE_BYTES = 64 * 1024 * 1024


def verify_archives(deleted, dedup, *, deleted_sha256, dedup_sha256, secret):
    for payload, expected in ((deleted, deleted_sha256), (dedup, dedup_sha256)):
        if (not isinstance(payload, bytes) or not payload or len(payload) > MAX_ARCHIVE_BYTES
                or not isinstance(expected, str) or re.fullmatch(r"[a-f0-9]{64}", expected) is None
                or checksum(payload) != expected):
            raise ValueError("Archive bytes do not match the reviewed SHA-256")
    blocked = authenticated_blocks(deleted, dedup, secret)
    return {
        "status": "ARCHIVE_INPUTS_AUTHENTICATED",
        "deleted_sha256": deleted_sha256,
        "dedup_sha256": dedup_sha256,
        "blocked_digest_count": len(blocked),
        "storage_provenance_verified": False,
        "playlist_modified": False,
        "network_used": False,
    }



def verify_url_coverage(deleted, dedup, *, deleted_sha256, dedup_sha256, secret, expected_urls, distinct_urls):
    """Read-only acceptance against authenticated archive bytes and reviewed URL pairs.

    Callers must supply independently reviewed positive and negative witnesses.
    No URL, archive plaintext or secret is included in the receipt.
    Legacy hash-only policy indexes remain fail-closed in authenticated_blocks.
    """
    from v2.shared_url_identity import url_hashes
    receipt = verify_archives(deleted, dedup, deleted_sha256=deleted_sha256,
                              dedup_sha256=dedup_sha256, secret=secret)
    blocked = authenticated_blocks(deleted, dedup, secret)
    if not isinstance(expected_urls, (list, tuple)) or not expected_urls:
        raise ValueError("Reviewed blocked URL witnesses required")
    if not isinstance(distinct_urls, (list, tuple)) or not distinct_urls:
        raise ValueError("Reviewed distinct URL witnesses required")
    for urls, expected in ((expected_urls, True), (distinct_urls, False)):
        for url in urls:
            hashes = url_hashes(url)
            if not hashes or bool(hashes & blocked) != expected:
                raise ValueError("Archive URL coverage witness mismatch")
    return dict(receipt, blocked_witness_count=len(expected_urls),
                distinct_witness_count=len(distinct_urls),
                url_coverage_witnesses_verified=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("deleted", "dedup"):
        parser.add_argument("--" + name, type=Path, required=True)
        parser.add_argument("--" + name + "-sha256", required=True)
    args = parser.parse_args()
    secret = os.environ.get("V2_ARCHIVE_PASSPHRASE")
    report = verify_archives(
        _read_regular_bounded(args.deleted, MAX_ARCHIVE_BYTES),
        _read_regular_bounded(args.dedup, MAX_ARCHIVE_BYTES),
        deleted_sha256=args.deleted_sha256, dedup_sha256=args.dedup_sha256, secret=secret,
    )
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
