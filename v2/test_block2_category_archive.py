import unittest
from v2.block2_category_archive import transform
from v2.playlist_parts_manager import checksum, split_records
from collections import Counter

class CategoryArchiveTests(unittest.TestCase):
    def test_roundtrip(self):
        raw=b"#EXTM3U\n"+b"".join(f'#EXTINF:-1 group-title="{g} (1)",{g}\nhttps://example.invalid/{i}\n'.encode() for i,g in enumerate(["A","B","C"]))
        spec=dict(authority="OWNER_DIRECT_COMMAND",request="Hide category B",expected_sha256=checksum(raw),category="B",action="hide_category")
        hidden,_,m,cipher=transform(raw,spec,"test-only-fixture-key")
        self.assertEqual(m["total_records"],2)
        restore=dict(spec,expected_sha256=checksum(hidden),action="restore_category")
        restored,_,m,_=transform(hidden,restore,"test-only-fixture-key",cipher)
        self.assertEqual(Counter(split_records(raw)[1]),Counter(split_records(restored)[1]))
        self.assertEqual(m["total_records"],3)
        with self.assertRaises(Exception): transform(hidden,restore,"wrong",cipher)
