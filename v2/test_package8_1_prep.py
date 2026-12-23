"""OWNER package 8.1: synthetic, read-only preparation; no live discovery."""
import hashlib
import unittest
from unittest.mock import patch
from v2.discover import candidate_pool
from v2.package3_common_engine import independent_source_review
from v2.package2_provider_routing import capability_plan
from v2.shared_url_identity import normalized_url, url_hashes

HEADER = "#EXTM3U\n"

def row(name, url, country="TR", language="tur", extra=""):
    return f'#EXTINF:-1 tvg-country="{country}" tvg-language="{language}" {extra},{name}\n{url}\n'

def pool(text, main=HEADER, backup=HEADER, blocked=frozenset(), source="fixture"):
    return candidate_pool([(source, HEADER + text)], main, {source: "candidate"},
                          blocked=blocked, backup_text=backup)[0]

class Package81Preparation(unittest.TestCase):
    def setUp(self):
        for target in ("socket.socket.connect", "socket.getaddrinfo"):
            guard = patch(target, side_effect=AssertionError("network forbidden"))
            guard.start()
            self.addCleanup(guard.stop)

    def test_country_and_world_diaspora_matrix(self):
        targets = {"TR":"tur", "CY-NORTH":"tur", "AZ":"aze", "TM":"tuk",
                   "KZ":"kaz", "UZ":"uzb", "KG":"kir"}
        diaspora = ("DE", "NL", "FR", "BE", "AT", "CH", "GB", "US",
                    "BG", "GR", "MK", "XK", "RU", "AU", "CA")
        expected = set(targets) | set(diaspora)
        text = "".join(row(code, f"https://example.invalid/{code}", code, lang)
                       for code, lang in targets.items())
        text += "".join(row(code, f"https://example.invalid/{code}", code)
                        for code in diaspora)
        text += row("Foreign", "https://example.invalid/foreign", "DE", "deu")
        text += row("Foreign target", "https://example.invalid/foreign-target", "TR", "eng")
        text += row("Non-Turkish diaspora", "https://example.invalid/az-de", "DE", "aze")
        self.assertEqual({r["name"] for r in pool(text)}, expected)

    def test_filtered_cyprus_requires_turkish_identity(self):
        text = row("BRTK", "https://example.invalid/north", "CY", "tur")
        text += row("Greek TV", "https://example.invalid/south", "CY", "ell")
        self.assertEqual([r["name"] for r in pool(text, source="iptv-org-cy-turkish-filtered")], ["BRTK"])

    def test_turkish_regional_language_tags(self):
        text = row("Turkey", "https://example.invalid/tr", "TR", "tr-TR")
        text += row("Cyprus", "https://example.invalid/cy", "CY", "tr-CY")
        text += row("Foreign", "https://example.invalid/en", "TR", "en-TR")
        text += row("Mixed", "https://example.invalid/mixed", "CY", "tr-CY,ell")
        self.assertEqual({r["url"] for r in pool(text)},
                         {"https://example.invalid/tr", "https://example.invalid/cy"})

    def test_cyprus_explicit_identity_without_language_remains_review_only(self):
        text = row("BRTK", "https://example.invalid/north", "CY", "")
        text += row("Unknown TV", "https://example.invalid/unknown", "CY", "")
        text += row("BRTK", "https://example.invalid/foreign", "CY", "ell")
        text += row("BRTK", "https://example.invalid/mixed", "CY", "tur,ell")
        self.assertEqual([r["url"] for r in pool(text, source="iptv-org-cy-turkish-filtered")],
                         ["https://example.invalid/north"])
        from v2.discover import discover
        report = discover([("iptv-org-cy-turkish-filtered", HEADER + text)], HEADER,
                          {"iptv-org-cy-turkish-filtered": "candidate"})
        self.assertEqual(len(report), 1)
        self.assertFalse(report[0]["language_verified"])

    def test_cyprus_claim_cannot_borrow_other_catalogue_scope(self):
        url = "https://example.invalid/claim"
        turkish = HEADER + row("Fixture TV", url, "TR", "tur")
        insufficient = HEADER + row("Fixture TV", url, "TR", "")
        scopes = {"fixture": "TR", "iptv-org-cy-turkish-filtered": "world"}
        sources = [("fixture", turkish), ("iptv-org-cy-turkish-filtered", insufficient)]
        for claims in (sources, list(reversed(sources))):
            candidates, _ = candidate_pool(claims, HEADER, scopes, backup_text=HEADER)
            self.assertEqual(candidates, [])

    def test_four_inventory_exclusions_and_single_candidate(self):
        main = HEADER + row("Main", "https://example.invalid/main")
        backup = HEADER + row("Backup", "https://example.invalid/backup")
        blocked = url_hashes("https://example.invalid/deleted") | url_hashes("https://example.invalid/dedup")
        text = "".join(row(name, "https://EXAMPLE.INVALID:443/" + name)
                       for name in ("main", "backup", "deleted", "dedup", "fresh"))
        text += row("fresh", "https://example.invalid/fresh")
        text += row("fresh", "https://example.invalid/fresh?variant=2")
        text += row("Radio", "https://example.invalid/radio")
        text += row("Protected", "https://example.invalid/drm", extra='drm="true"')
        result = pool(text, main, backup, blocked)
        self.assertEqual({normalized_url(r["url"]) for r in result},
                         {"https://example.invalid/fresh", "https://example.invalid/fresh?variant=2"})
        self.assertEqual(len(result), 2)
        with self.assertRaises(ValueError):
            pool(text, main, backup, None)

    def test_publisher_rights_are_independent_and_current(self):
        candidate = {"url":"https://stream.example.com/live", "distribution_rights_verified":True,"name":"Fixture TV","source_ids":["fixture"]}
        key = hashlib.sha256(candidate["url"].encode()).hexdigest()
        grant = dict(url_sha256=key, publisher_page="https://publisher.example.com/tv",
                     authorization_reference="synthetic", expires_at=200, distribution_rights_verified=True)
        proof = dict(url_sha256=key, source_page="https://catalogue.example.org/list",
                     publisher_page=grant["publisher_page"], authorization_reference="synthetic",
                     checked_at=90, publisher_identity_verified=True, source_origin_verified=True,
                     distribution_rights_verified=True,source_id="fixture",catalogue_sha256="a"*64,
                     observed_channel_name="Fixture TV")
        audit=[dict(source="fixture",status="PARSED_NOT_PLAYBACK_VERIFIED",
                    source_url_sha256=hashlib.sha256(proof["source_page"].encode()).hexdigest(),
                    catalogue_sha256="a"*64,checked_at=80)]
        self.assertTrue(independent_source_review(candidate, {key:grant}, {key:proof}, now=100, source_audit=audit))
        self.assertFalse(independent_source_review(candidate, {}, {}, now=100, source_audit=audit))
        for change in ({"publisher_identity_verified":False}, {"source_origin_verified":False},
                       {"distribution_rights_verified":False}, {"authorization_reference":"wrong"},
                       {"url_sha256":"0"*64}, {"checked_at":101}):
            with self.subTest(change=change):
                self.assertFalse(independent_source_review(candidate, {key:grant}, {key:dict(proof, **change)}, now=100, source_audit=audit))
        self.assertFalse(independent_source_review(candidate, {key:grant}, {key:proof}, now=200, source_audit=audit))

    def test_package8_config_requires_real_grants(self):
        from v2.package8_workflow import configured_rights
        with self.assertRaises(ValueError):
            configured_rights({})
        with self.assertRaises(ValueError):
            configured_rights({"OWNER_APPROVED_DISCOVERY_RIGHTS_JSON": "[]"})

    def test_package8_one_shot_scope_and_context(self):
        from v2.package8_live_discovery import scope, require_context
        self.assertEqual(scope(dict(country="TR", languages=["tur"])), "8.1")
        for country in ("CY", "CY-NORTH", "AZ", "TM", "KZ", "UZ", "KG", "az", "AZ;TR"):
            with self.subTest(country=country):
                self.assertIsNone(scope(dict(country=country, languages=["tur"])))
                self.assertIsNone(scope(dict(country=country)))
        self.assertIsNone(scope(dict(country="TR", languages=["aze"])))
        self.assertIsNone(scope(dict(country="TR", languages=["tur"], tvg_id="Example.az")))
        self.assertEqual(scope(dict(country="DE", languages=["tur"])), "8.4")
        # A foreign-named channel may have no country metadata. Only explicit
        # Turkish language permits worldwide review; not playback or rights.
        self.assertEqual(scope(dict(name="World News", languages=["tur"])), "8.4")
        self.assertEqual(scope(dict(country="", language="tr")), "8.4")
        self.assertIsNone(scope(dict(name="World News")))
        self.assertIsNone(scope(dict(name="World News", languages=["aze"])))
        self.assertIsNone(scope(dict(name="World News", languages=["tur", "eng"])))
        self.assertIsNone(scope(dict(name="World News", languages=["tur"], drm=True)))
        self.assertIsNone(scope(dict(name="Radio", languages=["tur"])))
        self.assertIsNone(scope(dict(country="DE", languages=["deu"])))
        self.assertIsNone(scope(dict(country="TR", name="Radio")))
        self.assertIsNone(scope(dict(country="TR", drm=True)))
        with self.assertRaises((ValueError, KeyError)):
            require_context({}, {"owner_system_first_plan_20261208":{}})

    def test_external_configuration_is_not_live_acceptance(self):
        plan = capability_plan()
        for provider in ("gitlab-snippets", "brave-search", "youtube"):
            with self.subTest(provider=provider):
                self.assertTrue(plan[provider]["required_keys"])
                self.assertEqual(plan[provider]["access"], "PRIVATE_CONFIGURATION_REQUIRED")
        self.assertFalse(plan["forgejo"]["instance_required"])
        self.assertFalse(plan["forgejo"]["required_keys"])
        self.assertFalse(plan["searxng"]["instance_required"])
        self.assertEqual(plan["searxng"]["access"], "REVIEWED_PUBLIC_INSTANCE_CONFIGURED")
        self.assertTrue(all(not r["live_verified"] for r in plan.values()))

if __name__ == "__main__":
    unittest.main()


class OneShotHoldIsolationTests(unittest.TestCase):
    def test_failed_preflight_reports_only_the_input_stage(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from v2 import package8_live_discovery as discovery
        report = {}
        with TemporaryDirectory() as temp, patch.object(discovery, "require_context"), \
                patch("v2.package8_repository_inputs.DIRECTORY", Path(temp) / "missing"):
            with self.assertRaises(KeyError):
                discovery.run(Path(__file__).resolve().parents[1], {"RUNNER_TEMP": temp}, report)
        self.assertEqual(report["stage"], "ARCHIVE_AUTHENTICATION")
        self.assertEqual(report["authenticated_inputs"], {})
        self.assertEqual(len(report["missing_inputs"]), 6)

    def test_package8_source_summary_binds_exact_catalogue_without_leaking_details(self):
        import hashlib
        from v2.package8_live_discovery import source_acceptance_summary
        page = "https://example.invalid/fixture"
        source = {"id": "fixture", "url": page}
        good = {"source": "fixture", "status": "PARSED_NOT_PLAYBACK_VERIFIED",
                "source_url_sha256": hashlib.sha256(page.encode()).hexdigest()}
        self.assertEqual(source_acceptance_summary([source], [good]),
                         {"configured": 1, "parsed": 1, "fetch_failed": 0,
                          "cooldown": 0, "missing": 0})
        self.assertEqual(source_acceptance_summary([source], [])["missing"], 1)
        for status, key in (("FETCH_FAILED", "fetch_failed"), ("COOLDOWN_PENDING", "cooldown")):
            summary = source_acceptance_summary([source], [dict(good, status=status)])
            self.assertEqual(summary[key], 1)
            self.assertEqual(summary["parsed"], 0)
            self.assertNotIn("fixture", repr(summary))
        for rows in ([good, good], [dict(good, source="unconfigured")],
                     [dict(good, source_url_sha256="0" * 64)]):
            with self.assertRaises(ValueError):
                source_acceptance_summary([source], rows)

    def test_manual_review_requires_fresh_authorization_and_holds(self):
        from v2.package8_live_discovery import require_context
        workflow = ".github/workflows/package8-live-discovery.yml"
        env = {
            "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF": "refs/heads/main",
            "V2_PACKAGE8_OWNER_APPROVED": "true",
            "GITHUB_REPOSITORY": "Madsc55/MADSC55-TV-V2", "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_ACTOR": "Madsc55", "GITHUB_TRIGGERING_ACTOR": "Madsc55",
            "GITHUB_WORKFLOW_REF": f"Madsc55/MADSC55-TV-V2/{workflow}@refs/heads/main",
        }
        plan = {"owner_authorized_package": 8, "owner_section2_authorized": True,
                "scheduler_enabled": False, "channel_transfer_enabled": False,
                "channel_search_enabled": False, "section2_enabled": False,
                "epg_cancelled": True}
        receipt = {"workflow": workflow, "authorized": True,
                   "scheduler_enabled": False, "publication_allowed": False}
        state = {"owner_system_first_plan_20261208": plan, "package8_manual_review_20261222": receipt}
        require_context(env, state)
        with self.assertRaisesRegex(ValueError,"setup-first"):
            require_context(env,dict(state,owner_scope_20261222={"channel_testing_on_hold":True}))
        for flag in ("channel_search_enabled", "section2_enabled",
                     "channel_transfer_enabled", "scheduler_enabled"):
            with self.subTest(flag=flag), self.assertRaisesRegex(ValueError, "authorization"):
                require_context(env, dict(state, owner_system_first_plan_20261208=dict(plan, **{flag: True})))
        for key in ("GITHUB_WORKFLOW_REF", "GITHUB_ACTOR", "GITHUB_TRIGGERING_ACTOR",
                    "GITHUB_EVENT_NAME", "GITHUB_RUN_ATTEMPT", "V2_PACKAGE8_OWNER_APPROVED"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "authorization"):
                require_context(dict(env, **{key: "different fixture value"}), state)
        with self.assertRaisesRegex(ValueError, "authorization"):
            require_context(env, dict(state, package8_manual_review_20261222={}))
        with self.assertRaisesRegex(ValueError, "authorization"):
            require_context(env, {"owner_system_first_plan_20261208": plan, "package8_one_shot_20261212": receipt})

    def test_review_batches_have_no_total_cap_and_require_pinned_pool(self):
        from v2.package8_live_discovery import review_batch
        rows = [{"url": f"https://example.invalid/{n:02d}"} for n in range(21)]
        first, a = review_batch(rows, {"source": "fixture"}, offset_text="0")
        second, b = review_batch(list(reversed(rows)), {"source": "fixture"}, offset_text="8", expected_digest=a["pool_sha256"])
        third, c = review_batch(rows, {"source": "fixture"}, offset_text="16", expected_digest=a["pool_sha256"])
        self.assertEqual(first + second + third, rows)
        self.assertEqual((a["next_offset"], b["next_offset"], c["next_offset"]), (8, 16, None))
        self.assertEqual(review_batch(rows, {"source": "fixture"}, offset_text="8", expected_digest=a["pool_sha256"])[0], second)
        for offset, digest in (("8", ""), ("1", a["pool_sha256"]), ("24", a["pool_sha256"]), ("8", "0"*64)):
            with self.assertRaises(ValueError):
                review_batch(rows, {"source": "fixture"}, offset_text=offset, expected_digest=digest)
        with self.assertRaisesRegex(ValueError, "pool changed"):
            review_batch(rows, {"source": "different"}, offset_text="8", expected_digest=a["pool_sha256"])


class SafeBootstrapTests(unittest.TestCase):
    def setUp(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        self.root = Path(__file__).resolve().parents[1]
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        absent = patch("v2.package8_repository_inputs.DIRECTORY", self.temp / "missing")
        absent.start()
        self.addCleanup(absent.stop)
        self.env = {"RUNNER_TEMP": temp.name, "V2_PACKAGE8_BATCH_OFFSET": "0",
                    "V2_ARCHIVE_PASSPHRASE": "offline-only-synthetic-test-key"}

    def test_partial_or_malformed_input_never_downgrades(self):
        from v2 import package8_live_discovery as live
        from v2.package8_repository_inputs import NAMES
        keys = [name + suffix for name in NAMES for suffix in ("_B64", "_SHA256")]
        with patch.object(live, "require_context"), patch.object(live, "_bootstrap_catalogues") as fallback:
            for key in keys:
                with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Partial"):
                    live.run(self.root, dict(self.env, **{key: "corrupt"}), {})
            with self.assertRaises(ValueError):
                live.run(self.root, dict(self.env, **dict.fromkeys(keys, "AAAA")), {})
            fallback.assert_not_called()

    def test_no_bootstrap_without_owner_or_on_continuation(self):
        from v2 import package8_live_discovery as live
        with patch.object(live, "run_catalogues") as fetch:
            with self.assertRaisesRegex(ValueError, "authorization"):
                live.run(self.root, self.env, {})
            with patch.object(live, "require_context"):
                for change in ({"V2_PACKAGE8_BATCH_OFFSET": "8"}, {"V2_PACKAGE8_POOL_SHA256": "a"*64},
                               {"V2_ARCHIVE_PASSPHRASE": ""}, {"V2_ARCHIVE_INPUT_MODE": "unknown"}):
                    with self.subTest(change=change), self.assertRaises(ValueError):
                        live.run(self.root, dict(self.env, **change), {})
            fetch.assert_not_called()

    def test_missing_six_uses_pinned_snapshots_and_returns_counts_only(self):
        import json
        from v2 import package8_live_discovery as live
        from v2.package_a_transaction import authenticated_blocks
        from v2.package8_repository_inputs import NAMES
        digest = "a"*64
        report = {}

        def offline(sources, adapters, raw, **kwargs):
            self.assertTrue(raw and kwargs["backup_raw"])
            self.assertEqual(kwargs["decisions"], {digest: "REJECT"})
            self.assertTrue(authenticated_blocks(kwargs["deleted"], kwargs["dedup"], kwargs["secret"]))
            self.assertEqual(kwargs["checkpoint"].parent.parent, self.temp.resolve())
            self.checkpoint = kwargs["checkpoint"]
            self.checkpoint.write_bytes(b"synthetic")
            audit = [dict(source=row["id"], status="PARSED_NOT_PLAYBACK_VERIFIED",
                          source_url_sha256=hashlib.sha256(row["url"].encode()).hexdigest())
                     for row in sources]
            return dict(status="METADATA_COMPLETE", source_audit=audit,
                        candidates=[{"url": "https://example.invalid/never-export"}])

        with patch.object(live, "require_context"), patch.object(live, "historical_blocks", return_value={digest}), \
                patch.object(live, "run_catalogues", side_effect=offline), \
                patch.object(live, "review_stream") as media, patch.object(live, "review_batch") as batch:
            live.run(self.root, self.env, report)
            media.assert_not_called()
            batch.assert_not_called()
        self.assertEqual(report["stage"], "BOOTSTRAP_METADATA_ONLY")
        self.assertEqual(report["snapshot_records"], {NAMES[0]: 257, NAMES[1]: 23})
        self.assertEqual(report["provisional_count"], 1)
        self.assertEqual(report["authorized_candidates"], 0)
        self.assertEqual(report["authenticated_inputs"], {})
        self.assertFalse(report["decision_memory_verified"] or report["publication_authorized"])
        self.assertFalse(self.checkpoint.parent.exists())
        for private in ("example.invalid", digest, self.env["V2_ARCHIVE_PASSPHRASE"], "pool_sha256"):
            self.assertNotIn(private, json.dumps(report))

    def test_pinned_input_failure_stops_before_catalogues(self):
        from v2 import package8_live_discovery as live
        with patch.object(live, "require_context"), patch.object(live, "run_catalogues") as fetch, \
                patch("v2.stream_health_job.snapshot_documents", side_effect=ValueError("snapshot")):
            with self.assertRaisesRegex(ValueError, "snapshot"):
                live.run(self.root, self.env, {})
            fetch.assert_not_called()

    def test_health_summary_is_not_a_durable_observation(self):
        import json
        path = self.root / "v2/reports/stream-health-history/2026-12-22-manual-summary.json"
        summary = json.loads(path.read_text())
        self.assertEqual(sum(summary["reported_results"].values()), summary["scanned"])
        self.assertEqual(summary["scanned"] + len(summary["excluded"]), summary["targeted"])
        self.assertFalse(summary["eligible_for_streaks"] or summary["durable_day"])
        self.assertIsNone(summary["per_record_results"])
        self.assertEqual(len({r["position"] for r in summary["excluded"]}), 9)



class SealedProductionInputTests(unittest.TestCase):
    def test_bundle_rejects_mixed_inputs_or_changed_bytes(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from v2.package8_repository_inputs import NAMES, DIRECTORY, repository_inputs
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            folder = root / DIRECTORY
            folder.mkdir(parents=True)
            with self.assertRaises(ValueError):
                repository_inputs(root, {})
            pins = {}
            for name in NAMES:
                blob = name.encode()
                pins[name] = hashlib.sha256(blob).hexdigest()
                (folder / (name + ".enc")).write_bytes(blob)
            (folder / "manifest.json").write_text(json.dumps({"schema": 1, "sha256": pins}))
            self.assertEqual(len(repository_inputs(root, {})), 6)
            with self.assertRaises(ValueError):
                repository_inputs(root, {NAMES[0] + "_B64": "unexpected"})
            (folder / (NAMES[2] + ".enc")).write_bytes(b"other")
            with self.assertRaises(ValueError):
                repository_inputs(root, {})

    def test_recovery_receipt_binds_all_three_ciphertexts(self):
        from pathlib import Path
        import json
        from v2.package8_repository_inputs import NAMES, repository_inputs
        root = Path(__file__).resolve().parents[1]
        receipt = json.loads((root / "v2/reports/package8-recovery-1526.json").read_bytes())
        resolved = repository_inputs(root, {})
        self.assertEqual(receipt["historical_rows"], 28844)
        self.assertEqual(receipt["archive_records"], [257, 23])
        self.assertEqual({name: resolved[name + "_SHA256"] for name in NAMES},
                         receipt["sealed_sha256"])

    def test_exact_active_catalogue_set(self):
        import json
        from pathlib import Path
        from v2.package8_live_discovery import active_sources, CANCELLED_COUNTRIES, CANCELLED_SOURCE_IDS
        root = Path(__file__).resolve().parents[1]
        prior = json.loads((root / "v2/reports/package8-catalogue-review-20261222.json").read_bytes())
        all_sources = json.loads((root / "v2/config/sources.json").read_bytes())["sources"]
        cancelled = {s["id"] for s in all_sources if s["scope"].upper() in CANCELLED_COUNTRIES or s["id"] in CANCELLED_SOURCE_IDS}
        self.assertEqual(len(cancelled), 8)
        allowed = {s["id"] for s in active_sources(root)}
        self.assertEqual(allowed, set(prior["catalogue_sha256"]) - cancelled)
        self.assertFalse(allowed & cancelled)
        self.assertIn("iptv-org-tr", allowed)
        self.assertIn("iptv-org", allowed)

    def test_cancelled_claim_cannot_borrow_another_source(self):
        from v2.discover import candidate_pool
        from v2.package8_live_discovery import allowed_claim
        url = "https://example.invalid/shared"
        a = HEADER + row("Shared", url, "TR", "tur")
        b = HEADER + row("Shared", url, "AZ", "tur")
        c = HEADER + row("Allowed diaspora", "https://example.invalid/diaspora", "DE", "tur")
        pool, _ = candidate_pool([("tr", a), ("world", b+c[len(HEADER):])], HEADER, {"tr":"TR","world":"world"}, backup_text=HEADER, claim_filter=allowed_claim)
        self.assertEqual([r["name"] for r in pool], ["Allowed diaspora"])
        self.assertFalse(allowed_claim("iptv-org-cy-turkish-filtered", {"country":"TR"}))
        self.assertFalse(allowed_claim("world", {"country":"TR","tvg_id":"Shared.az"}))


class PersonalMetadataIsolationTests(unittest.TestCase):
    def test_only_known_official_https_clear_hls_metadata_is_reviewed(self):
        from v2 import package8_live_discovery as live
        rows=[{"url":"https://stream.example.invalid/good.m3u8"},
              {"url":"https://stream.example.invalid/wrong.m3u8"},
              {"url":"https://stream.example.invalid/radio.m3u8"},
              {"url":"https://stream.example.invalid/protected.m3u8"},
              {"url":"https://stream.example.invalid/blocked.m3u8"},
              {"url":"https://stream.example.invalid/dash.mpd"}]
        def channel(index,url):
            return {"country":"TR","languages":["tur"],"name":("Radio" if "radio" in url else "ATV"),
                    "drm":"protected" in url}
        def match(row,index):
            return ("fixture","https://unverified.example.invalid/" if "wrong" in row["url"] else "https://www.atv.com.tr/",["ATV"],None)
        with patch.object(live,"eligible_catalogue_channel",side_effect=channel), \
             patch.object(live,"directory_match",side_effect=match), \
             patch.object(live,"catalogue_identity",return_value=("fixture",["ATV"])):
            result=live.personal_metadata_candidates(rows,{},url_hashes(rows[4]["url"]))
        self.assertEqual(result,[rows[0]])


    def test_exact_historical_publisher_page_extends_personal_review_not_publication(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import json
        from v2 import package8_live_discovery as live
        site = "https://publisher.example.invalid/live"
        digest = hashlib.sha256(site.encode()).hexdigest()
        denied = "https://publisher.example.invalid/other"
        wrong_hash = hashlib.sha256(denied.encode()).hexdigest()
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "v2/reports/historical-publisher-page-connection-recheck-20261207.json"
            path.parent.mkdir(parents=True)
            data = {"scope":"RECONSTRUCTED_HISTORICAL_PUBLISHER_PAGE_HEADERS_ONLY",
                    "page_bodies_read":False,"stream_requested":False,
                    "results":[{"page_sha256":digest,"status":"PUBLISHER_HTML_REACHABLE"},
                               {"page_sha256":wrong_hash,"status":"HTTP_403"}]}
            path.write_text(json.dumps(data))
            receipts = live.personal_page_receipts(root)
            self.assertIn(digest, receipts)
            self.assertNotIn(wrong_hash, receipts)
            rows = [{"url":"https://stream.example.invalid/one.m3u8"},
                    {"url":"https://stream.example.invalid/two.m3u8"}]
            def match(row, index):
                return ("fixture",site if "one" in row["url"] else denied,["Fixture"],None)
            reasons = {}
            with patch.object(live,"eligible_catalogue_channel",return_value={"country":"TR","languages":["tur"],"name":"Fixture"}), \
                 patch.object(live,"directory_match",side_effect=match), \
                 patch.object(live,"catalogue_identity",return_value=("fixture",["Fixture"])):
                selected = live.personal_metadata_candidates(rows,{},set(),page_receipts=receipts,reasons=reasons)
            self.assertEqual(selected, rows[:1])
            self.assertEqual(reasons, {"ELIGIBLE_FOR_FRESH_PUBLISHER_CHECK":1,
                                       "PUBLISHER_PAGE_NOT_IN_REVIEW_ROSTER":1})
            data["stream_requested"] = True
            path.write_text(json.dumps(data))
            self.assertNotIn(digest, live.personal_page_receipts(root))
