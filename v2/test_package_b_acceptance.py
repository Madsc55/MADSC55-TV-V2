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
