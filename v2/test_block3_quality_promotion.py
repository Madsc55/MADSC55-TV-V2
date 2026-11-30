import unittest
from unittest.mock import patch
from v2.block3_quality_promotion import promote
from v2.playlist_parts_manager import checksum

class QualityPromotionTests(unittest.TestCase):
    def test_swap_preserves_alternatives(self):
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="ULUSAL (1)",Low\nhttps://example.invalid/low\n#EXTINF:-1 group-title="YEDEKLER (1)",High\nhttps://example.invalid/high\n'
        rows=[{"url":"https://example.invalid/high"},{"url":"https://example.invalid/low"}]
        with patch("v2.block3_quality_promotion.quality_order",return_value=rows):
            result,_,m=promote(raw,rows,set(),checksum(raw))
            self.assertIn(b'group-title="ULUSAL (1)",High',result)
            self.assertIn(b'group-title="YEDEKLER (1)",Low',result)
            self.assertEqual(m["total_records"],2)
            with self.assertRaises(ValueError): promote(raw,rows,set(),"0"*64)
