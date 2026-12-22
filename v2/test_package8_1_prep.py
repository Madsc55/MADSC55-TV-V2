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
        self.assertEqual(scope(dict(country="AZ", languages=["aze"])), "8.2")
        self.assertEqual(scope(dict(country="KZ", languages=["kaz"])), "8.3")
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
        for provider in ("gitlab-snippets", "forgejo", "brave-search", "youtube"):
            with self.subTest(provider=provider):
                self.assertTrue(plan[provider]["required_keys"])
                self.assertEqual(plan[provider]["access"], "PRIVATE_CONFIGURATION_REQUIRED")
        self.assertTrue(plan["forgejo"]["instance_required"])
        self.assertTrue(plan["searxng"]["instance_required"])
        self.assertEqual(plan["searxng"]["access"], "REVIEWED_INSTANCE_REQUIRED")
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
        with TemporaryDirectory() as temp, patch.object(discovery, "require_context"):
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
