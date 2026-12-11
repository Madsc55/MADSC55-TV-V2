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
