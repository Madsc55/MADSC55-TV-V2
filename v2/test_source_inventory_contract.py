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
                from v2.owner_country_scope import CANCELLED_COUNTRIES, cancelled_catalogue
                if source["scope"] in CANCELLED_COUNTRIES:
                    self.assertTrue(cancelled_catalogue(source))
                else:
                    self.assertIn(source["scope"], ("TR", "SE", "world", "candidate"))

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
        self.assertEqual(rows["statically"]["connection_fixture_status"], "SETUP_FIXTURE_OK")
        self.assertEqual(rows["bitbucket"]["setup_fixture_status"], "HTTP_404")
        self.assertEqual(rows["bitbucket"]["connection_fixture_status"], "SETUP_FIXTURE_OK")
        self.assertEqual(rows["free-tv"]["catalogue_site_status"], "METADATA_IDENTITY_OK")
        self.assertEqual(rows["sphinxroot-iptv"]["catalogue_site_status"], "HTTP_403")
        publisher = rows["official-broadcasters"]["publisher_link_evidence"]
        self.assertEqual(publisher, rows["youtube"]["publisher_link_evidence"])
        self.assertEqual(publisher["confirmed_first_party_links"], 8)
        self.assertFalse(publisher["publisher_roster_complete"])
        self.assertFalse(publisher["youtube_pages_requested"])
        self.assertEqual(rows["codeberg"]["adapter_status"], "EXISTING_UNVERIFIED")
        self.assertEqual(rows["gitlab-pages"]["setup_fixture_status"], "SETUP_FIXTURE_OK")
        self.assertEqual(rows["github-pages"]["pages_deployment_status"], "PAGES_DEPLOYMENT_OK")
        self.assertEqual(rows["github-pages"]["setup_limit"], "PRODUCT_PAGE_FIXTURE_ONLY")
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


class SourceMetadataAdapterContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import sys
        sys.path.insert(0, str(ROOT.parent))
        from v2 import source_metadata_adapters
        cls.adapter = source_metadata_adapters

    def test_exact_gitee_identity_only(self):
        def read(endpoint):
            self.assertEqual(endpoint, "https://gitee.com/api/v5/repos/openharmony/docs")
            return "application/json", b'{"full_name":"openharmony/docs","private":false,"public":true,"id":1,"private_payload":"ignore"}'
        report = self.adapter.verify("gitee", read=read)
        self.assertEqual(report["metadata"], {"kind":"public_repository","identifier":"openharmony/docs","repository_id":1})

    def test_rejects_private_or_substituted_gitee_repository(self):
        for identity, private in (("openharmony/docs", True), ("other/docs", False)):
            doc = {"full_name":identity, "private":private, "public":True, "id":1}
            report = self.adapter.verify("gitee", read=lambda _: ("application/json", json.dumps(doc).encode()))
            self.assertEqual(report["status"], "UNEXPECTED_METADATA")

    def test_archive_adapter_rejects_file_items_and_restrictions(self):
        doc = {"metadata":{"identifier":"opensource", "mediatype":"collection"},
               "files":[{"name":"never-consumed"}]}
        def read(endpoint):
            self.assertEqual(endpoint, "https://archive.org/metadata/opensource")
            return "application/json", json.dumps(doc).encode()
        report = self.adapter.verify("internet-archive", read=read)
        self.assertEqual(report["metadata"], {"kind":"collection","identifier":"opensource"})
        doc["metadata"]["access-restricted-item"] = "true"
        self.assertEqual(self.adapter.verify("internet-archive", read=read)["status"], "UNEXPECTED_METADATA")
        del doc["metadata"]["access-restricted-item"]
        doc["metadata"]["mediatype"] = "movies"
        self.assertEqual(self.adapter.verify("internet-archive", read=read)["status"], "UNEXPECTED_METADATA")


class PagesSetupContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import sys
        sys.path.insert(0, str(ROOT.parent))
        from v2 import source_pages_setup
        cls.pages = source_pages_setup

    def test_exact_head_title_only_and_no_nested_requests(self):
        requests = []
        def read(endpoint):
            requests.append(endpoint)
            return "text/html", b"<head><title>Cloudflare Pages | Form Demo</title></head><body><img src='https://example.invalid/x'></body>"
        self.assertEqual(self.pages.check("cloudflare-pages", read)["status"], "PAGES_DEPLOYMENT_OK")
        self.assertEqual(requests, ["https://submit.pages.dev/"])

    def test_rejects_brand_in_error_title_comment_and_oversize(self):
        for body in (b"<head><title>Error | Cloudflare Pages</title></head>",
                     b"<head><!-- <title>Cloudflare Pages | Form Demo</title> --></head>",
                     b"<body><title>Cloudflare Pages | Form Demo</title></body>"):
            self.assertEqual(self.pages.check("cloudflare-pages", lambda _: ("text/html", body))["status"], "UNEXPECTED_PAGE")
        self.assertEqual(self.pages.check("cloudflare-pages", lambda _: ("text/html", b"x" * (self.pages.MAX_PAGE_BYTES + 1)))["status"], "SIZE_LIMIT")

    def test_malformed_or_template_head_cannot_confirm_deployment(self):
        title=b"<title>Cloudflare Pages | Form Demo</title>"
        for body in (b"<head>"+title, b"<head><template>"+title+b"</template></head>",
                     b"<head>"+title+b"</head><head></head>",
                     b"<body><head>"+title+b"</head></body>"):
            self.assertEqual(self.pages.check("cloudflare-pages",lambda _: ("text/html",body))["status"],
                             "UNEXPECTED_PAGE")
        from v2.shared_url_safe_probe import SafeFetchError
        def fail(_):
            raise SafeFetchError("DNS_UNVERIFIED")
        self.assertEqual(self.pages.check("cloudflare-pages",fail)["status"],"READ_OR_DECODE_ERROR")

    def test_rejects_receipt_bound_to_other_deployment(self):
        from v2.source_platform_inventory import verified_pages, read, PAGES_RECEIPT
        receipt = read(PAGES_RECEIPT)
        receipt["results"][0]["endpoint"] = "https://pages.github.com/"
        with self.assertRaisesRegex(ValueError, "fixed deployment"):
            verified_pages(receipt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
