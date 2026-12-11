import unittest
from unittest.mock import patch
from v2.package_b_readonly_acceptance import decision_coverage, main
from v2.package_a_credentials import credential_receipt

class PackageBReadOnlyAcceptanceTests(unittest.TestCase):
    def test_decision_missing_fails_closed(self):
        with self.assertRaises(ValueError):
            decision_coverage({})
    def test_pr_cannot_read_private_inputs(self):
        with patch.dict("os.environ",{"GITHUB_EVENT_NAME":"pull_request","GITHUB_REF":"refs/heads/main"},clear=True):
            with self.assertRaises(SystemExit):
                main()
    def test_installation_token_does_not_certify_gist(self):
        from unittest.mock import Mock
        read=Mock(return_value=b'[{"id":"abc123","public":true}]')
        result=credential_receipt("gist",{"GIST_READ_API_TOKEN":"ghs_fixture"},read)
        self.assertEqual(result["status"],"PUBLIC_ENDPOINT_VERIFIED")
        read.assert_called_once_with("https://api.github.com/gists/public?per_page=1", {})
        self.assertNotIn("ghs_fixture",str(result))

    def test_gist_public_endpoint_denial_is_not_success(self):
        from unittest.mock import Mock
        from urllib.error import HTTPError
        read=Mock(side_effect=HTTPError("https://api.github.com/gists/public",403,"denied",{},None))
        result=credential_receipt("gist",{"GIST_READ_API_TOKEN":"ghs_fixture"},read)
        self.assertEqual(result["status"],"HTTP_403")
        read.assert_called_once_with("https://api.github.com/gists/public?per_page=1", {})

    def test_gist_missing_token_requires_public_evidence(self):
        from unittest.mock import Mock
        read=Mock(return_value=b'[]')
        result=credential_receipt("gist",{},read)
        self.assertEqual(result["status"],"UNVERIFIED_RESPONSE")
        read.assert_called_once_with("https://api.github.com/gists/public?per_page=1", {})
