import unittest
from encrypted_archive_materialize import compose,TARGET
from playlist_parts_manager import checksum,split_records,category
from nonforeign_fresh_full import inventory

class EncryptedArchiveTest(unittest.TestCase):
    def fixture(self):
        raw=b"#EXTM3U\n"+b"".join(
            ('#EXTINF:-1 group-title="YABANCI ARŞİVİ (3)",'+n+'\nhttps://example.invalid/'+n+'\n').encode()
            for n in ("A","B","C"))
        rows=inventory(raw,"foreign")
        docs=[dict(playlist_sha256=checksum(raw),shard=i,total=3,results=[]) for i in range(32)]
        docs[0]["results"]=[{k:r[k] for k in ("position","record_sha256","url_sha256")} | {"status":s} for r,s in zip(rows,("HLS_ENCRYPTION_DECLARED","UNDETERMINED","NO_HLS_ENCRYPTION_DECLARED"))]
        return raw,docs
    def test_lossless(self):
        raw,docs=self.fixture()
        proposal,receipt=compose(raw,docs)
        self.assertEqual(receipt["moved"],1)
        self.assertEqual(receipt["deleted"],0)
        self.assertEqual([category(r) for r in split_records(proposal[0])[1]],["YABANCI ARŞİVİ (2)"]*2+[TARGET+" (1)"])
    def test_reject_stale(self):
        raw,docs=self.fixture()
        docs[0]["playlist_sha256"]="0"*64
        with self.assertRaises(ValueError): compose(raw,docs)
    def test_reject_missing(self):
        raw,docs=self.fixture()
        docs[0]["results"].pop()
        with self.assertRaises(ValueError): compose(raw,docs)
