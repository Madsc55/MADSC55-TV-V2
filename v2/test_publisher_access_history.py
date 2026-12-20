import json
import unittest
from pathlib import Path
from v2.publisher_access_history import reconcile

ROOT=Path(__file__).parent/"reports"


class PublisherAccessHistoryTests(unittest.TestCase):
    def test_reconstructed_historical_receipts_are_preserved_and_joined(self):
        prior=(ROOT/"historical-publisher-page-connection-recheck-20261207.json").read_bytes()
        followup=(ROOT/"historical-publisher-followup-20261207.json").read_bytes()
        report=reconcile(prior,followup,reconciled_on="2026-12-20")
        saved=json.loads((ROOT/"publisher-access-reconciliation-20261220.json").read_text())
        self.assertEqual(report,saved)
        self.assertEqual((report["checked_page_records"],report["reachable_page_records"],report["unresolved_page_records"]),(193,162,31))
        self.assertEqual(report["unresolved_hosts"],30)
        self.assertFalse(report["historical_snapshot_exact_match"])
        self.assertFalse(report["production_acceptance"])
        for altered in (prior+b" ",prior.replace(b"HTTP_503",b"HTTP_200",1)):
            with self.assertRaises(ValueError):
                reconcile(altered,followup,reconciled_on="2026-12-20")
        other=json.loads(followup)
        other["results"][0]["host"]="unrelated.invalid"
        with self.assertRaises(ValueError):
            reconcile(prior,json.dumps(other).encode(),reconciled_on="2026-12-20")
