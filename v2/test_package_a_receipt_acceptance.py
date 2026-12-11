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
