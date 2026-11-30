import tempfile
import unittest
from pathlib import Path
from v2.dedup_archive import analyze, prepare_archive, archived_hashes, sha
from v2.discovery_metadata_queue import queue_candidates

def fixture():
    return b'#EXTM3U\n'+b''.join(
        ('#EXTINF:-1 group-title="Test" tvg-id="TRT.tr",TRT\n'+url+'\n').encode()
        for url in ('https://example.com/a','https://example.com/a','https://example.com/b'))

def proof(raw,url,region="TR",height=720):
    rounds=[{"started":i*180,"finished":i*180+60,"healthy_60s":True,
             "evidence":[{"full_sample":True,"video":True,"audio":True}]} for i in range(3)]
    return dict(playlist_sha256=sha(raw),url_sha256=sha(url.encode()),identity_evidence_verified=True,
                content_identity="TRT",region_identity=region,height=height,width=height*2,
                video_bitrate=1000000,startup_seconds=2,classification="AV_60S_VERIFIED",rounds=rounds)

class DedupTests(unittest.TestCase):
    def test_metadata_only_never_removes(self):
        report=analyze(fixture())
        self.assertEqual(report["total_records"],3)
        self.assertEqual(len(report["archive_proposals"]),0)
        self.assertTrue(any(g["kind"]=="EXACT_URL" for g in report["groups"]))
        self.assertTrue(any(g["kind"]=="TVG_ID_COLLISION" for g in report["groups"]))

    def test_regional_identity_protected(self):
        raw=fixture()
        report=analyze(raw,[proof(raw,"https://example.com/a"),proof(raw,"https://example.com/b","AZ")])
        self.assertNotIn(3,[p["position"] for p in report["archive_proposals"]])

    def test_quality_and_archive_roundtrip(self):
        raw=fixture()
        ev=[proof(raw,"https://example.com/a",height=1080),proof(raw,"https://example.com/b")]
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"system_dedup_archive.enc"
            secret="fixture-only-long-passphrase"
            report=prepare_archive(raw,ev,path,secret)
            self.assertEqual({p["position"] for p in report["archive_proposals"]},{2})
            self.assertEqual({p["position"] for p in report["yedekler_proposals"]},{3})
            self.assertFalse(report["playlist_modified"])
            self.assertNotIn(b"example.com",path.read_bytes())
            hashes=archived_hashes(path,secret)
            self.assertEqual(hashes,set())
            self.assertEqual(len(queue_candidates(["https://example.com/b"],[],{}, {},archived=hashes)),1)
            with self.assertRaises(FileExistsError):
                prepare_archive(raw,ev,path,secret)

    def test_stale_evidence_rejected(self):
        with self.assertRaises(ValueError):
            analyze(fixture(),[proof(b"other","https://example.com/a")])

    def test_dead_only_with_three_hard_failures(self):
        raw=fixture()
        url="https://example.com/b"
        dead=dict(playlist_sha256=sha(raw),url_sha256=sha(url.encode()),
                  classification="CONFIRMED_UNAVAILABLE",red_eligible=True,historical_playable=False,
                  rounds=[{"started":i*180,"finished":i*180+60,
                           "evidence":[{"status":"ORIGINAL_HTTP_410","video":False,"audio":False}]} for i in range(3)])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"system_dedup_archive.enc"
            secret="fixture-only-long-passphrase"
            report=prepare_archive(raw,[dead],path,secret)
            self.assertEqual([p["position"] for p in report["archive_proposals"]],[3])
            self.assertEqual(queue_candidates([url],[],{}, {},archived=archived_hashes(path,secret)),[])
        self.assertEqual(analyze(raw,[dict(dead,historical_playable=True)])["archive_proposals"],[])
        self.assertEqual(analyze(raw,[dict(dead,rounds=dead["rounds"][:2])])["archive_proposals"],[])
