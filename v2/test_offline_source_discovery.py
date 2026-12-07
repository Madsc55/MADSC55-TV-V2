"""Exercise the common discovery entry point with two local catalogue sources."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from v2 import discover


class OfflineSourceDiscoveryTests(unittest.TestCase):
    def test_pool_and_source_loss_from_existing_snapshots(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            live = root / "main.m3u8"
            live.write_text("#EXTM3U\n")
            first = root / "first.m3u"
            second = root / "second.m3u"
            sample = ('#EXTM3U\n#EXTINF:-1 tvg-id="Test.tr",TEST CHANNEL\n'
                      'https://example.invalid/test.m3u8\n')
            for path in (first, second):
                path.write_text(sample)
            reports = (root / "baseline.json", root / "degraded.json")
            args = ["discover", "--offline",
                    "--offline-source", f"iptv-org-tr={first}",
                    "--offline-source", f"iptv-org-az={second}"]
            with (patch.object(discover, "LIVE", live),
                  patch.object(discover, "read_source", side_effect=AssertionError("network requested")),
                  patch("sys.argv", [*args, "--offline-report", str(reports[0])])):
                discover.main()
            baseline = json.loads(reports[0].read_text())
            self.assertEqual(baseline["mode"], "offline-source-snapshots")
            self.assertEqual(baseline["source_count"], 2)
            self.assertEqual(baseline["total_unique_candidates"], 1)
            self.assertEqual(set(baseline["candidates"][0]["source_ids"]), {"iptv-org-tr", "iptv-org-az"})
            self.assertNotIn("https://example.invalid/test.m3u8", reports[0].read_text())
            self.assertFalse(baseline["production_accepted"])

            second.write_text("#EXTM3U\n#EXT-X-TARGETDURATION:6\n")
            with (patch.object(discover, "LIVE", live),
                  patch.object(discover, "read_source", side_effect=AssertionError("network requested")),
                  patch("sys.argv", [*args, "--offline-report", str(reports[1]),
                                     "--previous-report", str(reports[0])])):
                with self.assertRaisesRegex(SystemExit, "Source-loss regression"):
                    discover.main()
            degraded = json.loads(reports[1].read_text())
            self.assertEqual(degraded["source_loss_audit"]["findings"][0]["source"], "iptv-org-az")
            self.assertEqual(degraded["errors"][0]["error"], "NoChannelInventory")
            self.assertEqual(live.read_text(), "#EXTM3U\n")


class FixedProviderIdentityTests(unittest.TestCase):
    def test_gitlab_and_bitbucket_public_identity_checks(self):
        from v2.source_metadata_adapters import verify
        from v2.source_provider_setup import FIXTURES
        cases = (
            ("gitlab-api", {"path_with_namespace": "gitlab-org/gitlab",
                            "visibility": "public", "archived": False, "id": 123},
             "visibility", "private"),
            ("bitbucket", {"full_name": "tutorials/tutorials.bitbucket.org",
                           "is_private": False, "type": "repository", "uuid": "{fixture}"},
             "is_private", True),
        )
        for provider, doc, field, invalid in cases:
            with self.subTest(provider=provider):
                def read(url):
                    self.assertEqual(url, FIXTURES[provider][0])
                    return "application/json", json.dumps(doc).encode()
                self.assertEqual(verify(provider, read)["status"], "METADATA_IDENTITY_OK")
                doc[field] = invalid
                self.assertEqual(verify(provider, read)["status"], "UNEXPECTED_METADATA")


    def test_fixed_github_forge_and_model_identity_checks(self):
        from v2.source_metadata_adapters import verify
        from v2.source_provider_setup import FIXTURES
        cases = (
            ("github-api", {"full_name": "github/gitignore", "private": False,
                            "visibility": "public", "archived": False, "disabled": False, "id": 123}),
            ("codeberg-repository", {"full_name": "forgejo/forgejo", "private": False,
                                     "archived": False, "id": 123}),
            ("gitea-repository", {"full_name": "gitea/helm-chart", "private": False,
                                  "archived": False, "id": 123}),
            ("hugging-face-api", {"id": "openai-community/gpt2", "private": False, "gated": False}),
        )
        for provider, doc in cases:
            with self.subTest(provider=provider):
                def read(url):
                    self.assertEqual(url, FIXTURES[provider][0])
                    return "application/json", json.dumps(doc).encode()
                self.assertEqual(verify(provider, read)["status"], "METADATA_IDENTITY_OK")
                doc["private"] = True
                self.assertEqual(verify(provider, read)["status"], "UNEXPECTED_METADATA")


    def test_launchpad_fixed_distribution_and_mixed_scope(self):
        from v2.source_metadata_adapters import verify, main
        from io import StringIO
        doc = {"self_link": "https://api.launchpad.net/1.0/ubuntu",
               "name": "ubuntu", "resource_type_link": "https://api.launchpad.net/1.0/#distribution"}
        def read(url):
            self.assertEqual(url, doc["self_link"])
            return "application/json", json.dumps(doc).encode()
        self.assertEqual(verify("launchpad-ubuntu-identity", read)["status"], "METADATA_IDENTITY_OK")
        doc["name"] = "other"
        self.assertEqual(verify("launchpad-ubuntu-identity", read)["status"], "UNEXPECTED_METADATA")
        with patch("sys.argv", ["verify", "--provider", "iptv-org", "--provider", "launchpad-ubuntu-identity"]), patch(
                "v2.source_metadata_adapters.verify", return_value={"status": "METADATA_IDENTITY_OK"}), patch(
                "sys.stdout", new_callable=StringIO) as output:
            self.assertEqual(main(), 0)
            self.assertEqual(json.loads(output.getvalue())["scope"], "MIXED_FIXED_METADATA_IDENTITIES_ONLY")
