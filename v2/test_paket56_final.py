import unittest
from unittest.mock import patch
from datetime import datetime, timezone
from v2.paket56_final import eligible,hourly_queue,ibo_reconcile,verify_parts,prepare
from v2.playlist_parts_manager import checksum,split_records
from v2.channel_command_engine import parts_for
from v2.test_block3_turkic_admission import candidate

class FinalTests(unittest.TestCase):
    def test_scope_and_device_identity(self):
        raw=('#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",A\nhttps://example.invalid/a\n'
             '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",B\nhttps://example.invalid/b\n').encode()
        rows=split_records(raw)[1]
        now=datetime(2026,12,2,17,tzinfo=timezone.utc)
        evidence=[dict(candidate("https://example.invalid/"+u),record_sha256=checksum(r),playlist_sha256=checksum(raw),observed_utc=now.isoformat()) for u,r in zip("ab",rows)]
        self.assertEqual(len(hourly_queue(raw,evidence,set(),now)),1)
        self.assertFalse(eligible(raw,evidence,{evidence[0]["url_sha256"]},now))
        with patch("v2.paket56_final.mandatory_category_blocks",return_value=set()):
            result,parts,manifest,report=prepare(raw,checksum(raw),b"fixture",evidence,now=now)
            self.assertEqual(result,raw)
            self.assertTrue(verify_parts(result,parts,manifest))
            self.assertFalse(report["published"])
        receipt=dict(playlist_sha256=checksum(raw),reload_confirmed=True,filters_disabled=True,visible_records=[dict(category="HABER",record_sha256=checksum(rows[0]))])
        report=ibo_reconcile(raw,receipt)
        self.assertFalse(report["visibility_verified"])
        self.assertEqual(len(report["missing"]),1)
        receipt["visible_records"].append(dict(category="YABANCI ARŞİVİ",record_sha256=checksum(rows[1])))
        self.assertTrue(ibo_reconcile(raw,receipt)["visibility_verified"])
        with self.assertRaises(ValueError):
            ibo_reconcile(raw,dict(receipt,playlist_sha256="0"*64))
