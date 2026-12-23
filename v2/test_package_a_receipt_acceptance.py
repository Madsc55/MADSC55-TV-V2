import unittest
from v2.package_a_receipt_acceptance import exact
class PackageAReceiptTests(unittest.TestCase):
    def test_duplicates_and_missing_rejected(self):
        self.assertFalse(exact([{"id":"a"},{"id":"a"}],"id",{"a","b"},lambda r:True))
        self.assertFalse(exact([],"id",{"a"},lambda r:True))
    def test_failed_access_rejected(self):
        self.assertFalse(exact([{"id":"a","status":"HTTP_403"}],"id",{"a"},lambda r:r["status"]=="OK"))
    def test_exact_receipt(self):
        self.assertTrue(exact([{"id":"a"}],"id",{"a"},lambda r:True))

    def test_external_diagnostic_is_not_full_access(self):
        from v2.source_live_readonly import setup_disposition
        self.assertEqual(setup_disposition("APPROVED_INSTANCE_PENDING","PUBLIC_INSTANCE_DIRECTORY_OBSERVED"),"PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING")
        self.assertEqual(setup_disposition("HTTP_403",None),"EXTERNAL_ACCESS_PENDING")
        self.assertEqual(setup_disposition("ACCESS_VERIFIED",None),"READONLY_SETUP_OBSERVED")

    def test_private_input_presence_does_not_emit_values(self):
        from v2.package_b_readonly_acceptance import input_readiness
        self.assertEqual(input_readiness({"A":"private-value"},("A","B")),{"missing_inputs":["B"],"input_presence_only":True})

    def test_non_string_receipt_identity_rejected_without_exception(self):
        for value in (None, {}, [], 1, ""):
            with self.subTest(value=value):
                self.assertFalse(exact([{"id": value}], "id", {"a"}, lambda r: True))

    def test_cancelled_catalogues_are_not_missing_access_or_false_success(self):
        from unittest.mock import patch
        from v2.package_a_receipt_acceptance import evaluate

        inventory = {"catalogues": [
            {"id": "tr", "scope": "TR"},
            {"id": "kktc", "scope": "CY-NORTH"},
            {"id": "iptv-org-cy-turkish-filtered", "scope": "world"},
        ]}
        valid = [
            {"id": "tr", "status": "CATALOGUE_DOCUMENT_OBSERVED"},
            {"id": "kktc", "status": "OWNER_CANCELLED_SCOPE"},
            {"id": "iptv-org-cy-turkish-filtered", "status": "OWNER_CANCELLED_SCOPE"},
        ]
        providers = [{"provider": "p", "status": "SETUP_FIXTURE_OK"}]
        with patch("v2.package_a_receipt_acceptance.registry", return_value={"p": {}}), \
             patch("v2.package_a_receipt_acceptance.reviewed_provider_inventory",
                   return_value={"p": {"catalogues": ["tr", "kktc", "iptv-org-cy-turkish-filtered"]}}):
            good = evaluate({"catalogues": valid, "providers": providers}, inventory, [])["item28"]
            self.assertTrue(good["catalogue_access_complete"])
            self.assertFalse(good["kktc_document_observed"])
            self.assertEqual(good["kktc_discovery_status"], "OWNER_CANCELLED_SCOPE")
            self.assertEqual(good["owner_cancelled_catalogue_ids"], ["iptv-org-cy-turkish-filtered", "kktc"])
            self.assertFalse(good["accepted"])
            for rows in (None, {}, [None], [valid[0], valid[0]], valid[:2],
                         [{"id": []}], [{**valid[0], "status": "HTTP_403"}, *valid[1:]],
                         [valid[0], {**valid[1], "status": "CATALOGUE_DOCUMENT_OBSERVED"}, valid[2]],
                         [{**valid[0], "status": "OWNER_CANCELLED_SCOPE"}, *valid[1:]]):
                with self.subTest(rows=rows):
                    result = evaluate({"catalogues": rows, "providers": providers}, inventory, [])["item28"]
                    self.assertFalse(result["catalogue_access_complete"])
                    self.assertFalse(result["kktc_document_observed"])
            for status in ("", " ", None):
                result = evaluate({"catalogues": valid, "providers": [{"provider": "p", "status": status}]},
                                  inventory, [])["item28"]
                self.assertFalse(result["provider_receipts_complete"])
                self.assertTrue(result["catalogue_access_complete"])
                self.assertFalse(result["kktc_document_observed"])


class SevenProviderChecksTests(unittest.TestCase):
    def test_fixed_checks_preserve_external_instance_hold(self):
        from unittest.mock import patch
        from urllib.error import HTTPError
        from v2.seven_provider_checks import observe

        requested = []
        def read(url, **kwargs):
            requested.append(url)
            if url == "https://searx.space/data/instances.json":
                return "application/json", b'{"instances":{"https://example.invalid":{}}}'
            raise HTTPError(url, 403, "denied", {}, None)

        with patch.dict("os.environ", {"V2_SEARXNG_ORIGIN": "https://example.invalid"}):
            result = observe(read)
        rows = {row["provider"]: row for row in result["results"]}
        self.assertEqual(len(requested), 7)
        self.assertEqual(rows["sourcehut"]["status"], "HTTP_403")
        self.assertEqual(rows["searxng"]["status"], "PUBLIC_INSTANCE_DIRECTORY_OBSERVED")
        self.assertEqual(rows["searxng"]["configured_access"], "APPROVED_INSTANCE_PENDING")
        self.assertEqual(rows["forgejo"]["configured_access"], "APPROVED_INSTANCE_PENDING")
        self.assertNotIn("https://example.invalid", requested)
        self.assertFalse(result["channel_search_ran"])
        self.assertFalse(result["full_api_accepted"])

    def test_proxy_blocks_non_fixture_before_network(self):
        from unittest.mock import patch
        from v2.seven_provider_checks import fixed_proxy_read

        with patch("v2.seven_provider_checks.build_opener") as opener:
            with self.assertRaisesRegex(ValueError, "Unregistered fixed provider endpoint"):
                fixed_proxy_read("https://gitea.com/api/v1/repos/gitea/other")
            opener.assert_not_called()


class PublicDiagnosticEvidenceTests(unittest.TestCase):
    def test_failure_reasons_do_not_leak_exception_messages(self):
        import socket
        import ssl
        from http.client import IncompleteRead
        from unittest.mock import Mock
        from urllib.error import HTTPError
        from v2.shared_url_safe_probe import SafeFetchError
        from v2.source_live_readonly import public_diagnostic_evidence, setup_disposition

        errors = [(socket.gaierror("secret.example"), "DNS_UNVERIFIED"),
                  (SafeFetchError("PRIVATE_IP"), "NETWORK_POLICY_BLOCKED"),
                  (SafeFetchError("secret.example"), "SAFE_TRANSPORT_REJECTED"),
                  (ssl.SSLError("secret.example"), "TLS_FAILED"),
                  (TimeoutError("secret.example"), "TIMEOUT"),
                  (IncompleteRead(b"secret.example", 100), "INCOMPLETE_RESPONSE"),
                  (HTTPError("https://secret.example", 403, "denied", {}, None), "HTTP_RESPONSE")]
        for error, expected in errors:
            with self.subTest(error=type(error).__name__):
                reader = Mock(side_effect=error)
                sleeper = Mock()
                evidence = public_diagnostic_evidence("sourcehut", reader=reader, sleeper=sleeper)
                self.assertEqual(evidence[1], expected)
                self.assertNotIn("secret.example", str(evidence))
                self.assertEqual(setup_disposition("READ_ERROR", evidence[0]), "EXTERNAL_ACCESS_PENDING")
                if type(error) in (TimeoutError, IncompleteRead):
                    self.assertEqual(reader.call_count, 2)
                    sleeper.assert_called_once_with(1)
                else:
                    reader.assert_called_once()
                    sleeper.assert_not_called()

    def test_temporary_dns_retry_can_recover_without_promoting_full_access(self):
        import socket
        from unittest.mock import Mock
        from v2.source_live_readonly import public_diagnostic_evidence, setup_disposition

        reader = Mock(side_effect=[socket.gaierror(socket.EAI_AGAIN, "temporary"),
                                   ("text/html", b"<title>SourceHut</title>")])
        pause = Mock()
        status, reason = public_diagnostic_evidence("sourcehut", reader=reader, sleeper=pause)
        self.assertEqual((status, reason), ("PUBLIC_PAGE_OBSERVED", None))
        self.assertEqual(reader.call_args_list[0], reader.call_args_list[1])
        self.assertEqual(reader.call_count, 2)
        pause.assert_called_once_with(1)
        self.assertEqual(setup_disposition("READ_ERROR", status), "PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING")

    def test_public_diagnostic_distinguishes_invalid_and_valid_metadata(self):
        from unittest.mock import Mock
        from v2.source_live_readonly import public_diagnostic_evidence

        for payload in (b"", b"x" * 2_000_001, b"<html>not a title</html>"):
            with self.subTest(size=len(payload)):
                self.assertEqual(public_diagnostic_evidence("sourcehut", reader=Mock(
                    return_value=("text/html", payload))),
                    ("UNVERIFIED_ValueError", "RESPONSE_VALIDATION_FAILED"))
        self.assertEqual(public_diagnostic_evidence("sourcehut", reader=Mock(
            return_value=("text/html", b"<title>SourceHut</title>"))),
            ("PUBLIC_PAGE_OBSERVED", None))


class CombinedReceiptTests(unittest.TestCase):
    def test_bad_digests_stop_before_receipt_io(self):
        from v2.package_a_receipt_acceptance import reconcile_ab_receipts
        from hashlib import sha256
        from unittest.mock import patch
        raw=b"#EXTM3U\n"
        with patch("v2.package_a_receipt_comparison.load_receipt") as load:
            with self.assertRaisesRegex(ValueError,"playlist digest"):
                reconcile_ab_receipts(raw,"0"*64,None,"0"*64,b"{}","0"*64,{},[])
            with self.assertRaisesRegex(ValueError,"Source receipt digest"):
                reconcile_ab_receipts(raw,sha256(raw).hexdigest(),None,"0"*64,b"{}","0"*64,{},[])
            load.assert_not_called()

    def test_historical_receipt_not_rebound_and_public_diagnostic_not_access(self):
        import json
        from hashlib import sha256
        from unittest.mock import patch
        from v2.package_a_receipt_acceptance import reconcile_ab_receipts
        raw=b"#EXTM3U\n"
        receipt=json.dumps(dict(channel_discovery=False,playlist_modified=False,publication_authorized=False,
                                providers=[dict(provider="forgejo",status="APPROVED_INSTANCE_PENDING",diagnostic_status="PUBLIC_INSTANCE_DIRECTORY_OBSERVED")])).encode()
        with patch("v2.package_a_receipt_acceptance.registry",return_value={"forgejo":{}}), \
             patch("v2.package_a_receipt_acceptance.evaluate",return_value={}), \
             patch("v2.package_a_receipt_comparison.load_receipt",return_value={"playlist_sha256":"0"*64}), \
             patch("v2.package_a_receipt_comparison.inventory",return_value={}), \
             patch("v2.package_a_receipt_comparison.recent_coverage",return_value={}):
            result=reconcile_ab_receipts(raw,sha256(raw).hexdigest(),None,"1"*64,receipt,sha256(receipt).hexdigest(),{},[])
        self.assertEqual(result["audit_revision_status"],"HISTORICAL_ONLY")
        self.assertFalse(result["provider_pending"][0]["full_api_accepted"])
        self.assertFalse(result["production_accepted"])
