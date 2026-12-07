import unittest
from unittest.mock import patch
from v2.paket3_scoped_checkpoint import prepare
from v2.playlist_parts_manager import checksum,split_records
from v2.channel_command_engine import record_url
from v2.test_block3_turkic_admission import candidate

class Paket3Tests(unittest.TestCase):
    def test_scoped_queue_and_lossless_physical_prefix(self):
        def rec(name,group,url):
            return f'#EXTINF:-1 group-title="{group}",{name}\n{url}\n'.encode()
        raw=b"#EXTM3U\n"+rec("Active","HABER (1)","https://example.invalid/a")+b"".join(
            rec(str(i),"YABANCI ARŞİVİ (384)",f"https://example.invalid/{i}") for i in range(384))
        records=split_records(raw)[1]
        queue=[dict(position=i,record_sha256=checksum(r),url_sha256=checksum(record_url(r).encode()))
               for i,r in enumerate(records,1) if i>1]
        def evidence(i,**kw):
            return dict(candidate(record_url(records[i-1])),position=i,record_sha256=checksum(records[i-1]),**kw)
        good=evidence(4)
        foreign=evidence(5)
        foreign["origin"]="US"
        encrypted=evidence(6)
        encrypted["encryption_status"]="ENCRYPTED"
        banned=evidence(7)
        with patch("v2.paket3_scoped_checkpoint.needs_recheck",return_value=True):
            result,auth,parts,manifest,receipt=prepare(raw,raw,queue,[good,foreign,encrypted,banned],{banned["url_sha256"]},checksum(raw))
            self.assertEqual(receipt["expected_pending"],384)
            self.assertEqual(receipt["counts"],{"VERIFIED_CLEAR_TARGET":1,"PROTECTED_SKIPPED":1,"PENDING_EVIDENCE_NO_PROBE":382})
            self.assertFalse(receipt["queue_complete"])
            self.assertEqual(split_records(result)[1],[records[0],records[3],records[1],records[2]]+records[4:])
            self.assertEqual(bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"]),result)
            with self.assertRaises(ValueError):
                prepare(raw,raw,queue[:-1],[good],set(),checksum(raw))
            with self.assertRaises(ValueError):
                prepare(raw,raw,queue,[dict(good,record_sha256="0"*64)],set(),checksum(raw))
