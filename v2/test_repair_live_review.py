import unittest
from v2.repair_live_review import review_existing
from v2.playlist_parts_manager import checksum

class LiveReviewTests(unittest.TestCase):
    def test_terminal_and_mpts(self):
        u="https://example.invalid/a"
        ev=dict(origin="TR",url_sha256=checksum(u.encode()),multiprogram=False)
        def run(row):
            return review_existing(u,set(),evidence=ev,authenticate=lambda x:True,probe=lambda *a:row)
        self.assertEqual(run(dict(status="HTTP_401"))["classification"],"UNAUTHORIZED_STOP")
        self.assertEqual(run(dict(status="MULTIPROGRAM_REQUIRES_SELECTION"))["classification"],"PROTECTED_MPTS")
        self.assertEqual(run(dict(status="VIDEO_AND_AUDIO_DECODED",decoded_video=True,decoded_audio=True,mpegts_program_count=1))["classification"],"WORKING")
        with self.assertRaises(ValueError):
            review_existing(u,set(),evidence=ev,authenticate=lambda x:False,probe=lambda *a:self.fail("network"))
