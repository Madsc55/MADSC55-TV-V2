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


class ConsolidatedProviderScopeTests(unittest.TestCase):
    def test_explicit_private_and_archived_projects_are_not_read(self):
        from v2.federated_m3u_source_discovery import discover_provider
        for provider, payload in (
                ("gitlab", [{"id": 1, "path_with_namespace": "a/b", "visibility": "private"},
                            {"id": 2, "path_with_namespace": "a/c", "archived": True}]),
                ("codeberg", {"data": [{"full_name": "a/b", "private": True},
                                       {"full_name": "a/c", "archived": True}]})):
            with self.subTest(provider=provider):
                calls = []
                def api(url):
                    calls.append(url)
                    return payload
                result = discover_provider(provider, fetch_json_fn=api,
                                           queries=("turkish tv",),
                                           fetch_text_fn=lambda *a: self.fail("unexpected file fetch"))
                self.assertEqual(len(calls), 1)
                self.assertEqual(result["projects_discovered"], 0)

    def test_federated_additions_do_not_use_generic_search_terms(self):
        from v2.federated_m3u_source_discovery import FEDERATED_QUERIES
        from v2.discovery_34 import QUERIES
        additions = set(FEDERATED_QUERIES) - set(QUERIES)
        self.assertFalse(additions.intersection({"iptv", "m3u", "m3u8", "playlist", "live tv", "television"}))


class PinnedSourceSetupTests(unittest.TestCase):
    def test_exact_pinned_bytes_for_all_mirrors(self):
        import hashlib
        from v2 import source_setup_pinned_file as pinned
        fixture = b"neutral file for offline validation"
        with patch.object(pinned, "SHA256", hashlib.sha256(fixture).hexdigest()):
            with patch.object(pinned, "read_fixture", side_effect=AssertionError("network requested")):
                calls = []
                def read(url, *, max_bytes):
                    calls.append(url)
                    self.assertEqual(max_bytes, pinned.MAX_BYTES)
                    return "text/plain", fixture
                report = pinned.observe(read)
            self.assertEqual(calls, list(pinned.ENDPOINTS.values()))
            self.assertEqual(pinned.validated_statuses(report), dict.fromkeys(pinned.ENDPOINTS, "PINNED_BYTES_OK"))
            report["results"][0]["sha256"] = "0" * 64
            with self.assertRaises(ValueError):
                pinned.validated_statuses(report)

    def test_failed_or_wrong_responses_do_not_stop_the_batch(self):
        from urllib.error import HTTPError
        from v2 import source_setup_pinned_file as pinned
        replies = iter((HTTPError(next(iter(pinned.ENDPOINTS.values())), 429, "rate limited", {}, None),
                        ("text/html", b"<html>not a file</html>"), ("text/plain", b"wrong bytes")))
        def read(url, *, max_bytes):
            reply = next(replies)
            if isinstance(reply, HTTPError):
                raise reply
            return reply
        report = pinned.observe(read)
        self.assertEqual(list(pinned.validated_statuses(report).values()),
                         ["HTTP_BLOCKED", "UNEXPECTED_RESPONSE", "CONTENT_MISMATCH"])
        self.assertFalse(report["channel_search_ran"])
        report["results"].pop()
        with self.assertRaises(ValueError):
            pinned.validated_statuses(report)

    def test_published_receipt_is_visible_only_on_pinned_mirrors(self):
        from v2.source_platform_inventory import inventory
        rows = [row for row in inventory()["platforms"] if "pinned_file_status" in row]
        self.assertEqual({row["id"] for row in rows}, {"github-raw", "jsdelivr", "statically"})
        self.assertFalse(any(row["channel_search_verified"] for row in rows))


class OwnerScopedSetupTests(unittest.TestCase):
    def test_scoped_search_checks_repo_and_owner_identity(self):
        from v2 import source_setup_metadata_search as setup
        for key, (owner_id, repo_id) in setup.OWNER_SEARCH.items():
            with self.subTest(key=key):
                _, endpoint, identity = setup.FIXTURES[key]
                row = {"full_name": identity, "id": repo_id, "private": False, "archived": False,
                       "owner": {"id": owner_id, "login": identity.split("/")[0]},
                       "html_url": "https://example.invalid/never-follow"}
                def read(url, *, max_bytes):
                    self.assertEqual(url, endpoint)
                    return "application/json", json.dumps({"ok": True, "data": [row]}).encode()
                self.assertEqual(setup.observe((key,), reader=read)["results"][0]["status"], "FIXED_SEARCH_OK")
                row["owner"]["id"] = owner_id + 1
                self.assertEqual(setup.observe((key,), reader=read)["results"][0]["status"],
                                 "EXPECTED_IDENTITY_NOT_OBSERVED")
                row["owner"]["id"] = owner_id
                row["archived"] = True
                self.assertFalse(setup.exact_metadata(key, {"ok": True, "data": [row]}, identity))

    def test_cooldown_shared_by_both_gitea_fixtures(self):
        from v2 import source_setup_metadata_search as setup
        def forbidden(*args, **kwargs):
            self.fail("provider must not be contacted during cooldown")
        for one, other in (("gitea-owned", "gitea"), ("gitea", "gitea-owned")):
            row = setup.observe((one,), cooldowns={other: 150}, reader=forbidden, clock=lambda: 100)["results"][0]
            self.assertEqual((row["status"], row["requests"]), ("COOLDOWN_ACTIVE", 0))
        with self.assertRaises(ValueError):
            setup.observe(("gitea", "gitea-owned"), reader=forbidden)

    def test_fixed_framagit_identity_and_no_search_overstatement(self):
        from v2 import source_setup_metadata_search as setup
        from v2.source_platform_inventory import inventory, verified_metadata_operations
        doc = {"id": 74147, "path_with_namespace": "framasoft/framaforms", "visibility": "public"}
        def read(url, *, max_bytes):
            return "application/json", json.dumps(doc).encode()
        receipt = setup.observe(("framagit-project",), reader=read)
        outcome = verified_metadata_operations(receipt)["framagit-project"]
        self.assertEqual((outcome["operation"], outcome["status"]),
                         ("PROJECT_IDENTITY", "FIXED_PROJECT_IDENTITY_OK"))
        receipt["results"][0]["status"] = "FIXED_SEARCH_OK"
        with self.assertRaises(ValueError):
            verified_metadata_operations(receipt)
        doc["visibility"] = "private"
        self.assertEqual(setup.observe(("framagit-project",), reader=read)["results"][0]["status"],
                         "EXPECTED_IDENTITY_NOT_OBSERVED")
        rows = [r for r in inventory()["platforms"] if "repository_setup_operation" in r]
        self.assertEqual({row["id"] for row in rows}, {"gitea", "disroot", "framagit"})
        self.assertFalse(any(row["channel_search_verified"] for row in rows))


class GroupedPackageOneSetupTests(unittest.TestCase):
    def test_ten_related_setup_groups_read_without_network(self):
        from v2 import package1_setup_acceptance as setup
        with patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("network requested")):
            report = setup.acceptance()
        self.assertEqual([x["item"] for x in report["items"]], list(range(1, 11)))
        self.assertEqual(report["task_closures"], [])
        self.assertFalse(report["channel_search_ran"])
        self.assertFalse(report["playlist_modified"])
        self.assertEqual(report["items"][1]["remaining"], "AUTHORIZED_GLOBAL_SNIPPET_ACCEPTANCE_DEFERRED")
        self.assertEqual(report["items"][4]["providers"]["sourcehut"]["fixed_git_advertisement_status"],
                         "GIT_HEAD_ADVERTISED")

    def test_sourcehut_reads_only_one_service_advertisement(self):
        from v2 import package1_setup_acceptance as setup
        head = b"1" * 40 + b" HEAD\x00symref=HEAD:refs/heads/main\n"
        packet = f"{len(head) + 4:04x}".encode() + head
        prefix = b"001e# service=git-upload-pack\n0000"
        kind = "application/x-git-upload-pack-advertisement"
        calls = []
        def read(url, *, max_bytes):
            calls.append(url)
            self.assertEqual(max_bytes, 16384)
            return kind, prefix + packet
        result = setup.sourcehut_head(read)
        self.assertEqual(calls, [setup.SOURCEHUT_ENDPOINT])
        self.assertEqual(result["status"], "GIT_HEAD_ADVERTISED")
        self.assertFalse(result["full_provider_coverage_verified"])
        for bad in (b"<html>", prefix + packet[:-1], prefix + b"00+4" + head,
                    prefix + packet.replace(b"1" * 40, b"0" * 40)):
            self.assertEqual(setup.sourcehut_head(lambda *a, **k: (kind, bad))["status"], "UNVERIFIED_ADVERTISEMENT")

    def test_receipt_must_not_overstate_fixed_gitlab_snippet_scope(self):
        from v2 import package1_setup_acceptance as setup
        original = setup._receipt
        def read(path):
            report, digest = original(path)
            if path.name.startswith("non-tv-gitlab-public-project-snippet"):
                report["global_snippet_listing_verified"] = True
            return report, digest
        with patch.object(setup, "_receipt", side_effect=read):
            with self.assertRaisesRegex(ValueError, "cannot prove global"):
                setup.acceptance()


class PackageOneFinalSourceContractTests(unittest.TestCase):
    def test_scoped_web_search_rejects_generic_queries_and_drops_urls(self):
        from v2 import package1_source_contracts as setup
        for query in ("IPTV", "M3U8", "Türk IPTV site:example.invalid"):
            with self.assertRaises(ValueError):
                setup.brave_plan(query)
        query = "TR IPTV"
        self.assertEqual(setup.brave_plan(query)["params"]["offset"], 0)
        doc = {"type": "search", "query": {"original": query},
               "web": {"results": [{"url": "https://example.invalid/synthetic"}]}}
        result = setup.brave_fixture(query, json.dumps(doc).encode())
        self.assertEqual(result, {"unverified_result_count": 1, "candidate_urls_emitted": 0})
        doc["query"]["original"] = "IPTV"
        with self.assertRaises(ValueError):
            setup.brave_fixture(query, json.dumps(doc).encode())

    def test_youtube_official_handle_or_id_and_no_playback_claim(self):
        from v2 import package1_source_contracts as setup
        receipt = json.loads(setup.PUBLISHER_RECEIPT.read_bytes())
        name = "TRT Haber"
        self.assertEqual(setup.youtube_metadata_plan(receipt, name)["params"], {"part": "snippet", "forHandle": "@trthaber"})
        self.assertIsNone(setup.youtube_metadata_plan(receipt, "A Haber"))
        doc = {"kind": "youtube#channelListResponse",
               "items": [{"id": "UC" + "A" * 22, "snippet": {"customUrl": "@trthaber"}}]}
        self.assertFalse(setup.youtube_metadata_fixture(receipt, name, json.dumps(doc).encode())["live_status_verified"])
        doc["items"][0]["snippet"]["customUrl"] = "@not-the-broadcaster"
        with self.assertRaises(ValueError):
            setup.youtube_metadata_fixture(receipt, name, json.dumps(doc).encode())

    def test_empty_adapter_mapping_never_enables_default_network_adapters(self):
        from v2.paket4_sources import collect
        with (patch("v2.paket4_sources.github", side_effect=AssertionError("network requested")),
              self.assertRaisesRegex(ValueError, "Required metadata providers missing")):
            collect(({}, {}, {}), {})

    def test_integrated_preflight_is_reproducible_without_network_or_writes(self):
        from v2 import package1_source_contracts as setup
        with patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("network requested")):
            report = setup.preflight()
        self.assertEqual(sorted(report["items"]), list(range(11, 17)))
        self.assertEqual(report["items"][16]["synthetic_metadata_hints"], 1)
        self.assertEqual(report["items"][13]["historical_roster"], 193)
        self.assertEqual(report["items"][15]["replayed_catalogue_repository_identity_status"]["sphinxroot-iptv"], "HTTP_403")
        self.assertEqual(report["task_closures"], [])
        self.assertFalse(report["channel_search_ran"])
        self.assertFalse(report["playlist_modified"])
        expected = json.loads((setup.REPORTS / "non-tv-package1-source-contracts-20261207.json").read_bytes())
        self.assertEqual(json.loads(json.dumps(report)), expected)

    def test_publisher_followup_cannot_be_applied_to_another_roster(self):
        from v2 import package1_source_contracts as setup
        raw = (setup.REPORTS / setup.ROSTER).read_bytes()
        followup = (setup.REPORTS / setup.FOLLOWUP).read_bytes()
        with self.assertRaisesRegex(ValueError, "prior roster"):
            setup.publisher_headers(raw + b"\n", followup)


class RepositoryAccessRecheckTests(unittest.TestCase):
    def test_bitbucket_fixed_public_identity_and_wrong_uuid(self):
        from v2 import source_setup_metadata_search as setup
        key = "bitbucket-project"
        _, endpoint, expected = setup.FIXTURES[key]
        payload = {"full_name": expected, "uuid": "{fcd3fec5-1530-49d5-a0fc-df847e4c18b6}",
                   "is_private": False, "type": "repository", "scm": "git"}
        def reader(url, *, max_bytes):
            self.assertEqual(url, endpoint)
            return "application/json", json.dumps(payload).encode()
        self.assertEqual(setup.observe((key,), reader=reader)["results"][0]["status"], "FIXED_PROJECT_IDENTITY_OK")
        payload["uuid"] = "{bad}"
        self.assertEqual(setup.observe((key,), reader=reader)["results"][0]["status"],
                         "EXPECTED_IDENTITY_NOT_OBSERVED")

    def test_retired_pagure_and_current_codeberg_cooldown_never_request(self):
        from v2 import source_setup_metadata_search as setup
        def reader(*args, **kwargs):
            self.fail("unexpected provider request")
        deadlines = setup.combined_cooldowns([setup.RECHECK_RECEIPT])
        self.assertGreater(deadlines["codeberg"], 0)
        receipt = setup.observe(("pagure", "codeberg"), reader=reader, cooldowns=deadlines,
                                clock=lambda: deadlines["codeberg"] - 1)
        self.assertEqual([(r["status"], r["requests"]) for r in receipt["results"]],
                         [("RETIRED_STATIC", 0), ("COOLDOWN_ACTIVE", 0)])

    def test_historical_and_latest_access_are_kept_separate(self):
        from v2.source_platform_inventory import inventory
        rows = {r["id"]: r for r in inventory()["platforms"]}
        self.assertEqual(rows["bitbucket"]["setup_fixture_status"], "HTTP_404")
        self.assertEqual(rows["bitbucket"]["fixed_access_recheck"]["status"], "FIXED_PROJECT_IDENTITY_OK")
        self.assertEqual(rows["pagure"]["fixed_access_recheck"]["status"], "RETIRED_STATIC")
        self.assertFalse(rows["bitbucket"]["channel_search_verified"])
