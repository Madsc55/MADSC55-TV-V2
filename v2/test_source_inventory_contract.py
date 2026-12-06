#!/usr/bin/env python3
"""Offline source inventory contract. No network, playlist edits, or playback."""
import json
import pathlib
import unittest
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parent
CONFIG = ROOT / "config" / "sources.json"
REQUIRED = {
    "iptv-org", "iptv-org-tr", "iptv-org-az",
    "iptv-org-tur-language", "iptv-org-aze-language",
    "free-tv-independent", "dearbulut-tr", "dearbulut-online",
    "dearbulut-all-candidates", "dearbulut-best-ranked",
    "turktv-itasli-archive", "onureroz-turk-index",
    "onureroz-turk-all", "onureroz-turk-karma",
    "onureroz-world-index",
}
class SourceInventoryContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(CONFIG.read_text(encoding="utf-8"))
        cls.sources = cls.config["sources"]

    def test_discovery_only(self):
        self.assertEqual(self.config["policy"], "discovery-only; never modify live playlist")

    def test_unique_identifiers_and_urls(self):
        ids = [s["id"] for s in self.sources]
        urls = [s["url"] for s in self.sources]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(urls), len(set(urls)))

    def test_https_public_source_urls(self):
        for source in self.sources:
            with self.subTest(source=source["id"]):
                parsed = urlsplit(source["url"])
                self.assertEqual(parsed.scheme, "https")
                self.assertTrue(parsed.hostname)
                self.assertIsNone(parsed.username)
                self.assertIsNone(parsed.password)
                self.assertFalse(parsed.fragment)
                self.assertIn(source["scope"], ("TR", "AZ", "SE", "world", "candidate"))

    def test_core_source_families_not_dropped(self):
        self.assertFalse(REQUIRED - {s["id"] for s in self.sources},
                         "Core discovery source disappeared from inventory")

    def test_country_is_not_language_proof(self):
        from discover import turkish_candidate
        sample = {"name": "Unidentified Channel", "group": "", "tvg_id": ""}
        self.assertTrue(turkish_candidate(sample, "TR"))
        self.assertFalse(turkish_candidate(sample, "world"))

class SourcePlatformInventoryContract(unittest.TestCase):
    def test_inventory_runs_offline_and_never_promotes_previous_fixtures(self):
        import subprocess
        import sys
        result = subprocess.run([sys.executable, "-m", "v2.source_platform_inventory"],
                                cwd=ROOT.parent, check=True, capture_output=True, text=True)
        data = json.loads(result.stdout)
        rows = {r["id"]: r for r in data["platforms"]}
        self.assertEqual(len(rows), len(data["platforms"]))
        self.assertFalse(data["channel_search_ran"])
        self.assertFalse(data["stream_requested"])
        self.assertEqual(rows["gitea"]["setup_fixture_status"], "SETUP_FIXTURE_OK")
        self.assertEqual(rows["gitea"]["adapter_status"], "NO_ADAPTER_LISTED")
        self.assertEqual(rows["statically"]["setup_fixture_status"], "HTTP_301")
        self.assertEqual(rows["codeberg"]["adapter_status"], "EXISTING_UNVERIFIED")
        self.assertEqual(rows["gitlab-pages"]["setup_fixture_status"], "SETUP_FIXTURE_OK")
        self.assertEqual(rows["pastebin"]["fixture_scope"], "API_DOCUMENTATION_ONLY")
        self.assertEqual(rows["pastebin"]["adapter_status"], "NO_ADAPTER_LISTED")
        self.assertTrue(all(not r["channel_search_verified"] for r in rows.values()))
        self.assertEqual({r["id"] for r in data["configured_catalogues"]},
                         {r["id"] for r in json.loads(CONFIG.read_text())["sources"]})
        self.assertTrue(all("url" not in r for r in data["configured_catalogues"]))
        for row in rows.values():
            if row.get("existing_adapter_file"):
                self.assertTrue((ROOT.parent / row["existing_adapter_file"]).is_file())

    def test_setup_receipts_reject_mismatched_endpoint_and_scope(self):
        import sys
        sys.path.insert(0, str(ROOT.parent))
        from v2.source_platform_inventory import inventory, read, RECEIPTS
        original = read(RECEIPTS[0])
        with self.assertRaisesRegex(ValueError, "neutral provider"):
            inventory(receipts=[dict(original, channel_search_ran=True)])
        original["results"][0]["endpoint"] = "https://example.invalid/"
        with self.assertRaisesRegex(ValueError, "fixed endpoint"):
            inventory(receipts=[original])

    def test_neutral_archive_fixture_requires_exact_nested_identity(self):
        import sys
        sys.path.insert(0, str(ROOT.parent))
        from v2.source_provider_setup import response_matches
        match = lambda body: response_matches("archive-item", "identifier", "opensource",
                                              "application/json", body)
        self.assertTrue(match(b'{"metadata":{"identifier":"opensource"}}'))
        self.assertFalse(match(b'{"identifier":"opensource"}'))
        self.assertFalse(match(b'{"metadata":{"identifier":"other"}}'))


if __name__ == "__main__":
    unittest.main(verbosity=2)
