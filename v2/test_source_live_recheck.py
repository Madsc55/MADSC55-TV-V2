import unittest
from unittest.mock import patch
from v2.source_live_readonly import provider_check, catalogue_check

class SourceLiveRecheckTests(unittest.TestCase):
    def test_dpaste_uses_readable_public_page(self):
        with patch("v2.source_live_readonly.check_provider",return_value={"status":"SETUP_FIXTURE_OK"}) as check:
            result=provider_check("dpaste")
        check.assert_called_once_with("dpaste-connection")
        self.assertFalse(result["distribution_rights_verified"])

    def test_bitbucket_uses_reviewed_identity(self):
        with patch("v2.source_live_readonly.verify",return_value={"status":"METADATA_IDENTITY_OK"}) as verify:
            result=provider_check("bitbucket")
        verify.assert_called_once_with("bitbucket-python-diagnostic")
        self.assertFalse(result["credential_presence_verified"])

    def test_missing_instance_does_not_make_network_request(self):
        with patch.dict("os.environ",{},clear=True),patch("v2.source_live_readonly.api_read") as read,patch("v2.source_live_readonly.public_diagnostic",return_value="UNVERIFIED"):
            self.assertEqual(provider_check("searxng")["status"],"APPROVED_INSTANCE_PENDING")
            self.assertEqual(provider_check("forgejo")["status"],"APPROVED_INSTANCE_PENDING")
        read.assert_not_called()

    def test_catalogue_http_success_is_not_rights_or_freshness(self):
        row={"id":"example","connector":"github-raw","url":"https://raw.githubusercontent.com/example/example/main/list.m3u"}
        with patch("v2.source_live_readonly.read_fixture",return_value=("text/plain",b"#EXTM3U\n")):
            result=catalogue_check(row)
        self.assertEqual(result["status"],"CATALOGUE_DOCUMENT_OBSERVED")
        self.assertFalse(result["distribution_rights_verified"])
        self.assertFalse(result["content_freshness_verified"])

    def test_summary_does_not_infer_rights_from_http(self):
        from v2.source_live_readonly import acceptance_summary
        result=acceptance_summary([], [{"status":"CATALOGUE_DOCUMENT_OBSERVED"}], [{"publisher_domain_verified":True}])
        self.assertTrue(result["item28"]["document_access_complete"])
        self.assertFalse(result["item28"]["discovery_coverage_verified"])
        self.assertFalse(result["item29"]["distribution_rights_verified"])
        self.assertFalse(result["item30"]["full_publisher_acceptance"])
