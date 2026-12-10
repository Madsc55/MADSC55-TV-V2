import unittest
from unittest.mock import Mock,patch
from v2.package_c_isolated_acceptance import logo_receipt,attempt,main,restore_decisions,restore_vault
class PackageCIsolatedTests(unittest.TestCase):
    def test_bad_image_never_accepted(self):
        self.assertEqual(logo_receipt({"logo_url":"https://example.invalid/logo.png","logo_sha256":"a"*64},Mock(return_value=b"not an image"))["status"],"UNVERIFIED_IMAGE")
    def test_error_redaction(self):
        def fail():
            raise ValueError("private secret")
        self.assertEqual(attempt(fail),{"status":"MISSING_OR_UNVERIFIED_EVIDENCE"})
    def test_pr_cannot_read_private_inputs(self):
        with patch.dict("os.environ",{"GITHUB_EVENT_NAME":"pull_request","GITHUB_REF":"refs/heads/main"},clear=True):
            with self.assertRaises(SystemExit):
                main()
    def test_missing_restore_inputs_fail_closed(self):
        from pathlib import Path
        with self.assertRaises(ValueError):
            restore_decisions({},Path("/unused"))
        with self.assertRaises(ValueError):
            restore_vault({},Path("/unused"))
