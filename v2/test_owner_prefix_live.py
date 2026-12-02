import unittest
from v2.owner_prefix_live import proposal, candidates
from v2.playlist_parts_manager import checksum

class TestOwnerPrefixLive(unittest.TestCase):
    def test_no_evidence_no_change(self):
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="YABANCI AR\xc5\x9e\xc4\xb0V\xc4\xb0",Other\nhttps://example.org/a.m3u8\n'
        result,auth,parts,manifest,receipt=proposal(raw,[],set())
        self.assertEqual(raw,result)
        self.assertEqual(receipt["selected"],0)
        self.assertFalse(receipt["physical_change"])
    def test_blocked_never_candidate(self):
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="YABANCI AR\xc5\x9e\xc4\xb0V\xc4\xb0",Other\nhttps://example.org/a.m3u8\n'
        self.assertEqual(list(candidates(raw,({}, {}, {}),{checksum(b"https://example.org/a.m3u8")})),[])

if __name__=="__main__":
    unittest.main()
