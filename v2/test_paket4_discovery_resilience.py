import unittest
from unittest.mock import patch

from v2.paket4_discovery_resilience import diagnostic_pool, OPTIONAL, historical_index
from v2.shared_url_identity import url_hashes

def inventory(*rows):
    return "#EXTM3U\n" + "".join(
        f'#EXTINF:-1 tvg-id="{name}" group-title="TR",{name}\n{url}\n'
        for name, url in rows)

class DiscoveryResilienceTests(unittest.TestCase):
    def test_partial_pool_with_history_and_duplicates(self):
        live = inventory(("Existing", "https://example.invalid/existing")).encode()
        backup = inventory(("Backup", "https://example.invalid/backup")).encode()
        old = "https://example.invalid/old"
        fresh = "https://example.invalid/fresh"
        rejected = "https://example.invalid/rejected"
        archived = "https://example.invalid/archived"
        content = inventory(("Old", old), ("Fresh", fresh), ("Fresh", fresh),
                            ("Rejected", rejected), ("Archived", archived),
                            ("Existing", "https://example.invalid/existing"),
                            ("Backup", "https://example.invalid/backup"))
        sources = [dict(id="good", url="https://example.invalid/catalogue", scope="TR"),
                   dict(id="failure", url="https://example.invalid/failure", scope="TR")]
        sources += [dict(id=p, connector=p, url=f"https://example.invalid/{p}", scope="TR")
                    for p in sorted(OPTIONAL)]
        def fail(_):
            raise OSError("private detail")
        def never(_):
            self.fail("Blocked adapter invoked")
        adapters = {p: never for p in OPTIONAL}
        adapters.update(good=lambda _: content, failure=fail)
        with patch("v2.paket4_discovery_resilience.validate_sources", return_value=sources), \
             patch("v2.paket4_discovery_resilience.authenticated_blocks", return_value=set(url_hashes(archived))), \
             patch("v2.paket4_discovery_resilience.historical_index",
                   return_value=(set(url_hashes(old)), set(url_hashes(rejected)), {"historical_rows":28844})):
            result = diagnostic_pool(sources, adapters, dict.fromkeys(OPTIONAL, "BLOCKED"),
                                     live, backup, deleted=b"", dedup=b"", secret="fixture",
                                     checkpoint=b"", decisions=b"", observations=b"",
                                     receipt={}, decision_sha256="")
        self.assertEqual([r["url"] for r in result["candidates"]], [fresh])
        self.assertEqual(len(result["previously_seen_url_sha256"]), 1)
        self.assertEqual(sum(r["status"]=="SKIPPED_PROVIDER_BLOCKED" for r in result["source_audit"]),7)
        self.assertEqual(sum(r["status"]=="FETCH_FAILED" for r in result["source_audit"]),1)
        self.assertEqual(result["historical_rows"],28844)
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["production_accepted"])

    def test_history_missing_fails_closed(self):
        with self.assertRaises(ValueError):
            historical_index(b"", b"", b"", "fixture", receipt={"restored_rows":28843},
                             decision_sha256="")

if __name__ == "__main__":
    unittest.main()
