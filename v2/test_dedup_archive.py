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

    def test_single_category_favorites_and_archives_are_never_auto_proposed(self):
        for group in ("⭐ FAVORİLER (2)", "FAVORİLER 1 (2)", "FAVORİLER 2 (2)",
                      "⚠️ ÇALIŞMAYANLAR (2)", "ANA ARŞİV (2)", "TÜRK ARŞİVİ (2)"):
            with self.subTest(group=group):
                url="https://example.invalid/safe"
                row=('#EXTINF:-1 group-title="'+group+'",Fixture TV\n'+url+'\n').encode()
                raw=b"#EXTM3U\n"+row+row
                report=analyze(raw,[proof(raw,url)])
                self.assertEqual(report["archive_proposals"],[])
                self.assertEqual(report["yedekler_proposals"],[])
                unique=b"#EXTM3U\n"+row
                dead=dict(playlist_sha256=sha(unique),url_sha256=sha(url.encode()),
                    classification="CONFIRMED_UNAVAILABLE",red_eligible=True,historical_playable=False,
                    rounds=[{"started":i*180,"finished":i*180+60,
                             "evidence":[{"status":"ORIGINAL_HTTP_410","video":False,"audio":False}]} for i in range(3)])
                self.assertEqual(analyze(unique,[dead])["archive_proposals"],[])

    def test_same_url_different_metadata_requires_manual_review(self):
        raw=fixture()
        first,second,third=raw.split(b"#EXTINF:")[1:]
        second=second.replace(b"TRT.tr",b"regional").replace(b",TRT",b",Other")
        raw=b"#EXTM3U\n"+b"".join(b"#EXTINF:"+r for r in (first,second,third))
        report=analyze(raw,[proof(raw,"https://example.com/a"),proof(raw,"https://example.com/b")])
        self.assertEqual(report["archive_proposals"],[])
        self.assertEqual(report["yedekler_proposals"],[])

    def test_owner_registry_normalized_url_and_comma_title(self):
        from v2.owner_cleanup_guard import protected_positions
        canonical="https://example.invalid/channel"
        one=b'#EXTINF:-1 group-title="Test",Name, Extra\nhttps://EXAMPLE.invalid:443/channel#hint\n'
        two=b'#EXTINF:-1 group-title="Test",Name, Extra\nhttps://example.invalid/channel\n'
        self.assertEqual(protected_positions([one,one],dict(version=1,names=[],
            url_sha256=[sha(canonical.encode())])),{1,2})
        self.assertEqual(protected_positions([two,two],dict(version=1,names=["Name, Extra"],
            url_sha256=[])),{1,2})
        self.assertEqual(protected_positions([one,two],dict(version=1,names=[],url_sha256=[])),{1,2})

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
