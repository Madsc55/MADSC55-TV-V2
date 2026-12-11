import unittest
from unittest.mock import patch
from v2.package_d_ibo_acceptance import inventory,package_receipts,main
class PackageDTests(unittest.TestCase):
    def test_inventory_collision_and_short_packages(self):
        raw=b'#EXTM3U\n#EXTINF:-1 tvg-id="same" group-title="A (2)",ONE\nhttps://example.invalid/1\n#EXTINF:-1 tvg-id="same" group-title="A (2)",TWO\nhttps://example.invalid/2\n'
        r=inventory(raw)
        self.assertEqual(r["item52"]["physical_records"],2)
        self.assertEqual(r["item53"]["distinct_url_id_collision_groups"],1)
        group, = r["item53"]["collision_review"]
        self.assertEqual(group["distinct_normalized_urls"], 2)
        self.assertEqual([row["ordinal"] for row in group["records"]], [1, 2])
        self.assertEqual(len({row["record_sha256"] for row in group["records"]}), 2)
        self.assertNotIn("example.invalid", str(group))
        self.assertFalse(r["item54"]["1000"]["exact_target"])
        self.assertFalse(r["production_accepted"])
    def test_missing_package_rejected(self):
        with self.assertRaises(ValueError):
            package_receipts("",{},lambda ref:b"")
    def test_no_pr_private_readback(self):
        with patch.dict("os.environ",{"GITHUB_EVENT_NAME":"pull_request","GITHUB_REF":"refs/heads/main"},clear=True):
            with self.assertRaises(SystemExit):
                main()
