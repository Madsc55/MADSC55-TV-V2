import tempfile
import unittest
from pathlib import Path
from v2.block3_publication import discover,prepare_publication
from v2.block3_turkic_admission import PROVIDERS,QUERIES
from v2.test_block3_turkic_admission import candidate
from v2.playlist_parts_manager import checksum

class PublicationTests(unittest.TestCase):
    def test_six_adapters(self):
        calls=[]
        def adapter(q):
            calls.append(q)
            return [candidate(),dict(candidate("https://example.invalid/foreign"),origin="US")]
        rows,status=discover({p:adapter for p in PROVIDERS},set())
        self.assertEqual(calls,[QUERIES]*6)
        self.assertEqual(len(rows),1)
        self.assertEqual(set(status),PROVIDERS)
    def test_provider_conflicting_metadata_not_first_source_wins(self):
        rows = {p: (lambda q: [candidate()]) for p in PROVIDERS}
        rows["official_tv"] = lambda q: [dict(candidate(), name="Different TV")]
        result, _ = discover(rows, set())
        self.assertEqual(result, [])
        rows["official_tv"] = lambda q: [dict(candidate(), drm=True)]
        result, _ = discover(rows, set())
        self.assertEqual(result, [])

    def test_physical_isolated_output(self):
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n#EXTINF:-1 group-title="YEDEKLER (1)",Two\nhttps://example.invalid/b\n'
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"proposal"
            with self.assertRaisesRegex(ValueError,"YEDEKLER"):
                prepare_publication(raw,[candidate()],set(),checksum(raw),out)
            self.assertFalse(out.exists())
            report=prepare_publication(raw,[candidate()],set(),checksum(raw),out,backup_raw=raw)
            self.assertEqual(report["added"],1)
            self.assertTrue((out/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes().endswith(b"https://example.invalid/new\n"))
            self.assertTrue((out/"v2/playlists/parts/manifest.json").is_file())
