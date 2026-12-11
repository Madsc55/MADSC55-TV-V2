"""Offline Package E source access regressions; no network or publication."""
import json
import unittest
from unittest.mock import patch, Mock
from pathlib import Path
from v2.source_provider_setup import provider_access_plan, reviewed_metadata_pages
from v2.public_source_audit import configured_coverage_plan, UNRESOLVED_CATALOGUES
from v2.source_loss_audit import compare


class PackageESourceAccessTests(unittest.TestCase):
    def test_api_access_is_not_public_fixture_acceptance(self):
        plan = provider_access_plan()
        self.assertEqual(plan["brave-search"]["access"], "EXTERNAL_API_AUTH_REQUIRED")
        self.assertEqual(plan["gitverse"]["access"], "EXTERNAL_API_AUTH_REQUIRED")
        self.assertEqual(plan["google-custom-search"]["access"], "LEGACY_API_ACCESS_REQUIRED")
        self.assertEqual(plan["searxng"]["access"], "REVIEWED_ENDPOINT_REQUIRED")
        self.assertFalse(any(row["live_verified"] for row in plan.values()))

    def test_common_pagination_route_does_not_bypass_owner(self):
        read = Mock()
        clock = Mock()
        with patch("v2.package3_common_engine.reviewed_metadata", return_value={"pagination_complete": False}) as route:
            result = reviewed_metadata_pages("github", "fixture", {}, {}, cooldowns={}, read=read, clock=clock)
            route.assert_called_once_with("github", "fixture", {}, {}, cooldowns={}, read=read, clock=clock, complete_pages=True)
            self.assertFalse(result["pagination_complete"])
        read.assert_not_called()

    def test_configured_coverage_does_not_claim_missing_catalogue(self):
        config = json.loads((Path(__file__).parent / "config/sources.json").read_text())
        result = configured_coverage_plan(config)
        self.assertEqual(set(result["unresolved_catalogues"]) | set(result["missing_historical_catalogues"]), UNRESOLVED_CATALOGUES)
        self.assertEqual(len(result["common_adapter_ids"]), result["configured_catalogues"])
        self.assertTrue({"TR", "AZ", "TM", "KZ", "UZ", "KG"} <= set(result["direct_target_scopes"]))
        self.assertTrue(result["diaspora_catalogues_configured"])
        self.assertFalse(result["live_access_verified"])
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["channel_discovery"])

    def test_access_failures_are_not_empty_successes(self):
        prior = {"source_audit": [{"source": "fixture", "entries": 3}]}
        for status in ("HTTP_403", "TIMEOUT", "DNS_ERROR", "METADATA_PAGES_PARTIAL", "EXTERNAL_API_AUTH_REQUIRED"):
            with self.subTest(status=status):
                report = compare(prior, {"source_audit": [{"source": "fixture", "status": status}]})
                self.assertEqual(report["status"], "REVIEW_REQUIRED")
                self.assertEqual(report["findings"][0]["reason"], status)
                self.assertIsNone(report["findings"][0]["current"])


if __name__ == "__main__":
    unittest.main()
