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
        read=Mock()
        result=credential_receipt("gist",{"GIST_READ_API_TOKEN":"ghs_fixture"},read)
        self.assertEqual(result["status"],"INSTALLATION_TOKEN_GIST_UNSUPPORTED")
        read.assert_not_called()
