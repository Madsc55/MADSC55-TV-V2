import unittest
from urllib.error import HTTPError
from v2.package2_connectors import registry, allowed_source, inspect_configured, approved_catalogue_hints
from v2.shared_url_identity import url_hashes


class PackageTwoConnectors(unittest.TestCase):
    def test_all_groups_and_retirement(self):
        self.assertEqual({row["item"] for row in registry().values()}, set(range(13, 28)))
        self.assertEqual(inspect_configured("pagure", "", reader=lambda *a: self.fail("network"), cooldowns={})["status"], "RETIRED_STATIC")

    def test_host_and_path_scope(self):
        self.assertTrue(allowed_source("github-pages", "https://example.github.io/catalogue.m3u"))
        self.assertTrue(allowed_source("free-tv", "https://github.com/Free-TV/IPTV"))
        for url in ("https://github.io.evil.invalid/a", "https://github.io/a", "https://user@example.github.io/a", "http://example.github.io/a"):
            self.assertFalse(allowed_source("github-pages", url))
        self.assertFalse(allowed_source("free-tv", "https://github.com/Free-TV/IPTV-other"))

    def test_all_static_catalogues_have_approved_connectors(self):
        import json
        from v2.discover import SOURCES, validate_sources
        sources = json.loads(SOURCES.read_text())["sources"]
        self.assertTrue(all(s.get("connector") and allowed_source(s["connector"], s["url"]) for s in sources))
        validate_sources(sources)

    def test_cooldown(self):
        from unittest.mock import patch
        cooldowns = {}
        def throttled(*args):
            raise HTTPError("https://codeberg.org/", 429, "rate", {"Retry-After": "120"}, None)
        with patch("v2.package2_connectors.retry_not_before", return_value=200):
            result = inspect_configured("codeberg", "https://codeberg.org/", reader=throttled, cooldowns=cooldowns, clock=lambda: 100)
        self.assertEqual(result["status"], "RATE_LIMITED")
        result = inspect_configured("codeberg", "https://codeberg.org/", reader=lambda *a: self.fail("network"), cooldowns=cooldowns, clock=lambda: 101)
        self.assertEqual(result["status"], "COOLDOWN_ACTIVE")

    def test_maintenance_and_safe_transport_are_provider_local(self):
        from v2.shared_url_safe_probe import SafeFetchError
        cooldowns={}
        def unavailable(*args):
            raise HTTPError("https://codeberg.org/",503,"maintenance",{"Retry-After":"180"},None)
        report=inspect_configured("codeberg","https://codeberg.org/",reader=unavailable,cooldowns=cooldowns,clock=lambda:100)
        self.assertEqual(report["status"],"HTTP_503")
        self.assertEqual(cooldowns,{"codeberg":280})
        def blocked(*args):
            raise SafeFetchError("DNS_UNVERIFIED")
        report=inspect_configured("github","https://github.com/",reader=blocked,cooldowns=cooldowns,clock=lambda:101)
        self.assertEqual(report["status"],"INCOMPLETE")
        self.assertEqual(cooldowns,{"codeberg":280})

    def test_pinned_catalogue_contract_and_common_config(self):
        from v2.package2_connectors import read_catalogue
        from v2.discover import validate_sources
        url = "https://example.github.io/catalogue.m3u"
        data = b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/a\n"
        _, rows = read_catalogue("github-pages", url, cooldowns={}, reader=lambda *a: data)
        self.assertEqual(len(rows), 1)
        validate_sources([{"id": "fixture", "url": url, "connector": "github-pages"}])
        with self.assertRaises(ValueError):
            validate_sources([{"id": "fixture", "url": url, "connector": "pagure"}])

    def test_archive_and_scope_filter(self):
        source = "https://example.github.io/catalogue.m3u"
        text = '#EXTM3U\n#EXTINF:-1 tvg-country="TR",Türk TV\nhttps://example.invalid/a\n'
        with self.assertRaises(ValueError):
            approved_catalogue_hints("github-pages", source, text, "#EXTM3U\n", "TR", None)
        with self.assertRaises(ValueError):
            approved_catalogue_hints("github-pages", source, text, "#EXTM3U\n", "TR", set(), backup_text=text)
        live = "#EXTM3U\n#EXTINF:-1,Existing TV\nhttps://example.invalid/b\n"
        self.assertEqual(approved_catalogue_hints("github-pages", source, text, live, "TR", url_hashes("https://example.invalid/a"), backup_text=text), [])
        self.assertEqual(approved_catalogue_hints("github-pages", source, text, live, "TR", set(), backup_text=text), [])
        with self.assertRaisesRegex(ValueError, "YEDEKLER"):
            approved_catalogue_hints("github-pages", source, text, live, "TR", set())


if __name__ == "__main__":
    unittest.main()
