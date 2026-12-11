import unittest
from unittest.mock import Mock, patch
from v2.priority34_readonly_acceptance import archive_receipt, logo_acceptance

class Priority34Tests(unittest.TestCase):
    def test_missing_archive_inputs_fail_closed(self):
        self.assertEqual(archive_receipt(None, None, {}, [], [])["status"],
                         "MISSING_OR_UNVERIFIED_INPUT")

    @patch("v2.priority34_readonly_acceptance.verify_url_coverage", side_effect=ValueError("private"))
    @patch("v2.priority34_readonly_acceptance.archive_coverage", return_value={})
    def test_witness_failure_is_not_acceptance(self, coverage, witnesses):
        result = archive_receipt(b"a", b"b", {"DELETED_BROKEN_ARCHIVE_SHA256":"a",
            "DEDUP_ARCHIVE_SHA256":"b", "V2_ARCHIVE_PASSPHRASE":"test"}, ["a"], ["b"])
        self.assertEqual(result["status"], "MISSING_OR_UNVERIFIED_INPUT")
        self.assertNotIn("private", str(result))

    def test_logo_link_and_digest_do_not_prove_independent_identity(self):
        entry = {"publisher_page":"https://example.invalid", "logo_url":"https://example.invalid/logo",
                 "logo_sha256":"a"*64}
        asset = Mock(return_value={"status":"CURRENT_IMAGE_DIGEST_MATCH","observed_sha256":"a"*64})
        publisher = Mock(return_value={"publisher_logo_link_observed":True})
        result = logo_acceptance([entry, entry], asset_check=asset, publisher_check=publisher)
        self.assertEqual(len(result["rows"]), 1)
        self.assertTrue(result["rows"][0]["digest_verified"])
        self.assertFalse(result["rows"][0]["independent_identity_verified"])
        self.assertFalse(result["publication_authorized"])
        asset.assert_called_once()

    def test_unverified_logo_is_not_digest_match(self):
        entry = {"publisher_page":"https://example.invalid", "logo_url":"https://example.invalid/logo",
                 "logo_sha256":"a"*64}
        result = logo_acceptance([entry], asset_check=Mock(return_value={"status":"UNVERIFIED_IMAGE"}),
                                 publisher_check=Mock(return_value={}))
        self.assertFalse(result["rows"][0]["digest_verified"])
