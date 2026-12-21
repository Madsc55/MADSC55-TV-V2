import unittest
from unittest.mock import patch
from v2.block3_live_connections import collect,merge_eligible
from v2.block3_turkic_admission import QUERIES

class LiveConnectionsTests(unittest.TestCase):
    def test_scoped_federation(self):
        with patch("v2.block3_live_connections.github_evidence",return_value={}),patch("v2.block3_live_connections.youtube_live",return_value={}),patch("v2.block3_live_connections.fetch",return_value=b"[]"),patch("v2.block3_live_connections.discover_provider",return_value={}) as provider:
            collect("test")
            self.assertEqual([x.args[0] for x in provider.call_args_list],["gitlab","codeberg"])
            self.assertTrue(all(x.kwargs["queries"]==QUERIES for x in provider.call_args_list))
    def test_merge_requires_all_three_exact_revision_gates(self):
        pr=dict(head_sha="abc",state="open",draft=False,mergeable=True)
        runs=[dict(name=n,head_sha="abc",status="completed",conclusion="success")
              for n in ("Offline CI","V2 Main Production Security Gate","Package A source setup receipts")]
        self.assertTrue(merge_eligible(pr,runs,"abc"))
        for missing in runs:
            self.assertFalse(merge_eligible(pr,[r for r in runs if r is not missing],"abc"))
        self.assertFalse(merge_eligible(pr,[runs[0],runs[1],dict(runs[2],head_sha="old")],"abc"))
        self.assertFalse(merge_eligible(pr,[runs[0],runs[1],dict(runs[2],conclusion="failure")],"abc"))
        self.assertFalse(merge_eligible(pr,[runs[0],runs[1],dict(runs[2],status="in_progress")],"abc"))
        self.assertFalse(merge_eligible(pr,runs+[runs[2]],"abc"))
