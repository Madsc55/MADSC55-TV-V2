import tempfile
import unittest
from pathlib import Path
from v2.package_b_acceptance import metadata_proposal,prepare_metadata,independent_restore
from v2.test_block3_turkic_admission import candidate
from v2.secure_archive import encrypt
from v2.block4_archive_restore import SCHEMAS,verify_bundle
from playlist_parts_manager import checksum,split_records
import json

class PackageBAcceptanceTests(unittest.TestCase):
    def test_active_metadata_physical_output_and_scope(self):
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)" tvg-id="",TV\nhttps://example.invalid/new\n'
        row=candidate()
        p=dict(position=1,record_sha256=checksum(split_records(raw)[1][0]),url_sha256=row["url_sha256"],
               channel_id="TV.tr",publisher_page_sha256="a"*64,changes={"tvg_id":"TV.tr"},
               evidence=dict(identity_evidence_verified=True,observed_channel_id="TV.tr",
                             epg=dict(verified=True,channel_id="TV.tr",tvg_id="TV.tr",source_url="https://guide.example/epg.xml")))
        guide=b'<tv><channel id="TV.tr"/><programme channel="TV.tr" start="20261201000000 +0000" stop="20261202000000 +0000"/></tv>'
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"proposal"
            receipt=metadata_proposal(raw,[p],[row],set(),guide,out)
            self.assertIn(b'tvg-id="TV.tr"',(out/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes())
            self.assertEqual((out/"epg.xml").read_bytes(),guide)
            self.assertFalse(receipt["published"])
        missing_schedule = b'<tv><channel id="TV.tr"/></tv>'
        with self.assertRaisesRegex(ValueError, "no programme"):
            prepare_metadata(raw,[p],[row],set(),missing_schedule)
        hidden=raw.replace(b"HABER",b"YEDEKLER")
        q=dict(p,record_sha256=checksum(split_records(hidden)[1][0]))
        with self.assertRaises(ValueError):
            prepare_metadata(hidden,[q],[row],set(),guide)
        with self.assertRaises(ValueError):
            prepare_metadata(raw,[p],[row],{row["url_sha256"]},guide)
    def test_restore_hash_binding(self):
        key="fixture-only-secret-2026"
        keys={n:key for n in SCHEMAS}
        blobs={n:encrypt(json.dumps({f:s,c:{}}).encode(),key) for n,(f,s,c) in SCHEMAS.items()}
        bundle,_=verify_bundle(blobs,keys,key)
        hashes={n:checksum(v) for n,v in blobs.items()}
        self.assertEqual(independent_restore(hashes,bundle,keys,key),blobs)
        hashes[next(iter(hashes))]="0"*64
        with self.assertRaises(ValueError):
            independent_restore(hashes,bundle,keys,key)

    def test_final_chain_six_sources_and_authenticated_exclusions(self):
        from v2.final_integration import prepare
        from v2.block3_turkic_admission import PROVIDERS
        from v2.test_package_a_transaction import PackageATransactionTests
        from package_a_transaction import prepare_transaction
        fixture=PackageATransactionTests()
        fixture.setUp()
        raw,_,_,archives=fixture.owner(fixture.raw,fixture.spec(fixture.raw,"delete",positions=[1],reason="OWNER_DELETED"),fixture.archives)
        raw+= '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/foreign\n'.encode()
        good=candidate()
        blocked=candidate("https://example.invalid/1")
        foreign=dict(candidate("https://example.invalid/us"),origin="US")
        adapters={p:(lambda queries:[good,blocked,foreign]) for p in PROVIDERS}
        out,_,manifest,receipt=prepare(raw,checksum(raw),archives,fixture.secret,adapters,backup_raw=fixture.raw)
        self.assertEqual(receipt["added"],1)
        self.assertFalse(receipt["live_accepted"])
        self.assertFalse(receipt["published"])
        self.assertNotIn(b"https://example.invalid/1\n",out)
        self.assertNotIn(b"https://example.invalid/us\n",out)
        self.assertIn(b"https://example.invalid/foreign\n",out)
        self.assertEqual(manifest["source_sha256"],checksum(raw))
        again,_,_,r=prepare(out,checksum(out),archives,fixture.secret,adapters,backup_raw=fixture.raw)
        self.assertEqual(again,out)
        self.assertEqual(r["added"],0)
        def unavailable(queries):
            raise RuntimeError("fixture provider failure")
        adapters["codeberg"]=unavailable
        with self.assertRaises(ValueError):
            prepare(raw,checksum(raw),archives,fixture.secret,adapters,backup_raw=fixture.raw)

    def test_final_chain_missing_backup_stops_before_adapters(self):
        from unittest.mock import Mock
        from v2.final_integration import prepare
        from v2.block3_turkic_admission import PROVIDERS
        from v2.test_package_a_transaction import PackageATransactionTests
        fixture=PackageATransactionTests()
        fixture.setUp()
        reader=Mock()
        with self.assertRaisesRegex(ValueError,"YEDEKLER"):
            prepare(fixture.raw,checksum(fixture.raw),fixture.archives,fixture.secret,{p:reader for p in PROVIDERS})
        with self.assertRaisesRegex(ValueError, "Incomplete exclusion inventory"):
            prepare(fixture.raw, checksum(fixture.raw), fixture.archives, fixture.secret,
                    {p: reader for p in PROVIDERS},
                    backup_raw=fixture.raw + b"#EXTINF:-1,Missing address\n")
        reader.assert_not_called()

    def test_final_chain_rejects_stale_revision(self):
        from v2.final_integration import prepare
        with self.assertRaises(ValueError):
            prepare(b"#EXTM3U\n","0"*64,{},None,{})

    def test_permanent_clear_stream_policy(self):
        from v2.clear_stream_policy import manifest_status
        from v2.block3_turkic_admission import verified
        from v2.block3_turkic_admission import PROVIDERS
        from v2.final_integration import prepare
        from v2.test_package_a_transaction import PackageATransactionTests
        from package_a_transaction import authenticated_blocks
        self.assertEqual(manifest_status(b'#EXTM3U\n#EXT-X-SESSION-KEY:METHOD=AES-128,URI="key"\n'),"ENCRYPTED")
        self.assertEqual(manifest_status(b'<MPD><Period><ContentProtection/></Period></MPD>'),"ENCRYPTED")
        self.assertEqual(manifest_status(b'#EXTM3U\n#EXTINF:4,\na.ts\n'),"CLEAR")
        good=candidate()
        self.assertFalse(verified(dict(good,encryption_status="UNKNOWN"),set()))
        bad=dict(candidate("https://example.invalid/drm"),encrypted=True)
        self.assertFalse(verified(bad,set()))
        fixture=PackageATransactionTests()
        fixture.setUp()
        adapters={p:(lambda queries:[good,bad]) for p in PROVIDERS}
        out,_,_,report=prepare(fixture.raw,checksum(fixture.raw),fixture.archives,fixture.secret,adapters,backup_raw=fixture.raw)
        self.assertNotIn(b"https://example.invalid/drm",out)
        self.assertIn(bad["url_sha256"],authenticated_blocks(report["updated_deleted_archive"],fixture.archives["dedup"],fixture.secret))
        self.assertFalse(report["published"])
