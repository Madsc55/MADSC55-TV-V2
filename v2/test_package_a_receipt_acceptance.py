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
