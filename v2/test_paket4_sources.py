import unittest
from v2.paket4_sources import collect
from v2.stage1_metadata_refresh import directory_index
from v2.block3_turkic_admission import PROVIDERS

class SixSourceTests(unittest.TestCase):
    def test_six_sources_exact_target_only_and_failure(self):
        good="https://example.invalid/clear.m3u8"
        foreign="https://example.invalid/foreign.m3u8"
        index=directory_index([dict(id="A.tr",country="TR",name="A"),dict(id="B.us",country="US",name="B")],[dict(channel="A.tr",url=good),dict(channel="B.us",url=foreign)],[])
        adapters={p:lambda:{good,foreign,"https://www.youtube.com/watch?v=abcdefghijk"} for p in PROVIDERS}
        rows,status=collect(index,adapters)
        self.assertEqual(rows,[(good,sorted(PROVIDERS))])
        self.assertTrue(all(v["status"]=="OBSERVED" for v in status.values()))
        def fail():
            raise ValueError("unavailable")
        adapters["gist"]=fail
        rows,status=collect(index,adapters)
        self.assertEqual(status["gist"]["status"],"INCOMPLETE")
        self.assertNotIn("gist",rows[0][1])
