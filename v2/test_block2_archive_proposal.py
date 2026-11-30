import unittest
from v2.block2_archive_proposal import archive_selection, exclusion_index
from v2.playlist_parts_manager import checksum
from hashlib import sha256

class ArchiveProposalTests(unittest.TestCase):
    def test_owner_archive_roundtrip(self):
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (2)",One\nhttps://example.invalid/1\n#EXTINF:-1 group-title="A (2)",Two\nhttps://example.invalid/2\n#EXTINF:-1 group-title="B (1)",Three\nhttps://example.invalid/3\n'
        spec=dict(authority="OWNER_DIRECT_COMMAND",request="Archive One",expected_sha256=checksum(raw),positions=[1],reason="OWNER_DELETED")
        secret="test-only-secret-not-production"
        result,parts,manifest,ledger=archive_selection(raw,spec,secret)
        self.assertEqual(manifest["total_records"],2)
        self.assertNotIn(b"example.invalid/1",result)
        self.assertEqual(exclusion_index(ledger,secret),{sha256(b"https://example.invalid/1").hexdigest()})
        with self.assertRaises(Exception): exclusion_index(ledger,"wrong-secret")
        with self.assertRaises(ValueError): archive_selection(raw,dict(spec,expected_sha256="0"*64),secret)
