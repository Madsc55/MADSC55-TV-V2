import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from v2 import source_setup_metadata_search as m


class SetupMetadataTests(unittest.TestCase):
    def test_exact_expected_repository_identity_and_no_followup(self):
        calls = []
        def read(url, *, max_bytes):
            calls.append(url)
            return "application/json", json.dumps({"ok": True, "data": [
                {"full_name": "gitea/helm-chart", "private": False,
                 "html_url": "https://example.invalid/do-not-follow"}]}).encode()
        report = m.observe(("gitea",), reader=read)
        self.assertEqual(report["results"][0]["status"], "FIXED_SEARCH_OK")
        self.assertEqual(calls, [m.FIXTURES["gitea"][1]])
        self.assertFalse(report["channel_search_ran"])

    def test_quota_receipt_waits_without_blocking_an_independent_provider(self):
        calls = []
        def read(url, *, max_bytes):
            calls.append(url)
            if "codeberg.org" in url:
                raise HTTPError(url, 429, "Too Many Requests", {"Retry-After": "120"}, None)
            return "application/json", b'{"ok":true,"data":[{"full_name":"gitea/helm-chart","private":false}]}'
        with patch("v2.discovery_provider_requests.time.time", return_value=1000):
            report = m.observe(("codeberg", "gitea"), reader=read, clock=lambda: 1000)
        self.assertEqual([x["status"] for x in report["results"]], ["RATE_LIMITED", "FIXED_SEARCH_OK"])
        self.assertEqual(len(calls), 2)
        with TemporaryDirectory() as d:
            receipt = Path(d) / "prior.json"
            receipt.write_text(json.dumps(report))
            deadlines = m.read_cooldowns(receipt)
            self.assertEqual(deadlines, {"codeberg": 1120})
            calls.clear()
            row = m.observe(("codeberg",), cooldowns=deadlines, reader=read, clock=lambda: 1100)["results"][0]
            self.assertEqual(row["status"], "COOLDOWN_ACTIVE")
            self.assertEqual(calls, [])

    def test_503_receipt_persists_without_blocking_next_provider(self):
        def read(url, **kwargs):
            if "codeberg.org" in url:
                raise HTTPError(url,503,"maintenance",{"Retry-After":"180"},None)
            return "application/json", b'{"ok":true,"data":[{"full_name":"gitea/helm-chart","private":false}]}'
        report=m.observe(("codeberg","gitea"),reader=read,clock=lambda:100)
        self.assertEqual([r["status"] for r in report["results"]],["SERVICE_COOLDOWN","FIXED_SEARCH_OK"])
        with TemporaryDirectory() as d:
            receipt=Path(d)/"prior.json"
            receipt.write_text(json.dumps(report))
            self.assertEqual(m.read_cooldowns(receipt),{"codeberg":280})

    def test_html_or_malformed_envelopes_do_not_count(self):
        for kind, body in (("text/html", b"<title>Log In</title>"),
                           ("application/json", b'{"ok":true,"data":null}')):
            row = m.observe(("gitea",), reader=lambda *_a, **_kw: (kind, body))["results"][0]
            self.assertEqual(row["status"], "RESPONSE_NOT_VERIFIED")

    def test_private_repository_mismatch_and_duplicate_rejected(self):
        for row in ({"full_name": "gitea/helm-chart", "private": True},
                    {"full_name": "other/helm-chart", "private": False}):
            self.assertFalse(m.exact_metadata("gitea", {"data": [row]}, "gitea/helm-chart"))
        entry = {"full_name": "gitea/helm-chart", "private": False}
        self.assertFalse(m.exact_metadata("gitea", {"data": [entry, entry]}, "gitea/helm-chart"))

    def test_200_throttle_envelope_not_mistaken_for_empty_success(self):
        with patch("v2.discovery_provider_requests.time.time", return_value=1000):
            report = m.observe(("codeberg",),
                               reader=lambda *a, **k: ("application/json", b'{"error":"Too many requests"}'))
        self.assertEqual(report["results"][0]["status"], "RATE_LIMITED")
        self.assertEqual(report["results"][0]["retry_not_before"], 1060)
        self.assertNotIn("Too many requests", json.dumps(report))

    def test_gitee_search_requires_pinned_public_repository_identity(self):
        row={"full_name":"openharmony/docs","private":False,"public":True,"id":10919030}
        self.assertTrue(m.exact_metadata("gitee",[row],"openharmony/docs"))
        self.assertFalse(m.exact_metadata("gitee",[dict(row,id=1)],"openharmony/docs"))
        self.assertFalse(m.exact_metadata("gitee",[row,row],"openharmony/docs"))
        with self.assertRaises(ValueError):
            m.exact_metadata("gitee",[dict(row,public=False)],"openharmony/docs")

    def test_archive_fixture_requires_expected_collection(self):
        self.assertTrue(m.exact_metadata("internet-archive",
                                         {"response": {"docs": [{"identifier": "opensource"}]}}, "opensource"))
        self.assertFalse(m.exact_metadata("internet-archive",
                                          {"response": {"docs": [{"identifier": "other"}]}}, "opensource"))

    def test_access_denial_does_not_retry_and_next_provider_continues(self):
        calls = []
        def read(url, **kwargs):
            calls.append(url)
            raise HTTPError(url, 403, "Forbidden", {}, None)
        report = m.observe(("codeberg", "gitee"), reader=read)
        self.assertEqual([x["http_status"] for x in report["results"]], [403, 403])
        self.assertEqual([x["status"] for x in report["results"]], ["HTTP_BLOCKED", "HTTP_BLOCKED"])
        self.assertEqual(calls, [m.FIXTURES[p][1] for p in ("codeberg", "gitee")])

    def test_fixed_project_rejects_ambiguous_identity_and_error_envelope(self):
        for body in (b'{"shortname":"wrong","shortname":"sevenzip","name":"7-Zip"}',
                     b'{"shortname":"sevenzip","name":"7-Zip","error":"access denied"}'):
            row=m.observe(("sourceforge",),reader=lambda *a,**k: ("application/json",body))["results"][0]
            self.assertEqual(row["status"],"RESPONSE_NOT_VERIFIED")

    def test_project_identity_is_not_mislabeled_as_search_acceptance(self):
        row = m.observe(("sourceforge",), reader=lambda *_a, **_kw: (
            "application/json", b'{"shortname":"sevenzip","name":"7-Zip"}'))["results"][0]
        self.assertEqual(row["operation"], "PROJECT_IDENTITY")
        self.assertEqual(row["status"], "FIXED_PROJECT_IDENTITY_OK")

    def test_inventory_preserves_scope_and_cooldown_without_accepting_fake_endpoints(self):
        from v2.source_platform_inventory import verified_metadata_operations, inventory
        row = next(x for x in inventory()["platforms"] if x["id"] == "codeberg")
        self.assertEqual(row["fixed_metadata_operation"]["status"], "RATE_LIMITED")
        self.assertFalse(row["channel_search_verified"])
        with patch("v2.discovery_provider_requests.time.time", return_value=1000):
            report = m.observe(("codeberg",), reader=lambda *_a, **_kw: (
                "application/json", b'{"error":"Too many requests"}'))
        report["results"][0]["endpoint"] = "https://example.invalid"
        with self.assertRaises(ValueError):
            verified_metadata_operations(report)
