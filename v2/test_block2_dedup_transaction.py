import unittest
from unittest.mock import patch
from v2.block2_dedup_transaction import prepare, dead_exclusions
from v2.playlist_parts_manager import checksum

class DedupTransactionTests(unittest.TestCase):
    def test_reviewed_occurrence_and_backup(self):
        raw=b"#EXTM3U\n"+b"".join(f'#EXTINF:-1 group-title="{g}",{n}\nhttps://example.invalid/{u}\n'.encode() for g,n,u in [("A (4)","One","1"),("A (4)","Copy","1"),("A (4)","Alt","2"),("A (4)","Dead","3"),("YEDEKLER (1)","Keep","4")])
        from v2.playlist_parts_manager import split_records
        rows=split_records(raw)[1]
        def entry(p,k,reason):
            return dict(position=p,keep_position=k,reason=reason,record_sha256=checksum(rows[p-1]),url_sha256=checksum(("https://example.invalid/"+("1" if p==2 else "3")).encode()))
        report=dict(archive_proposals=[entry(2,1,"EXACT_URL_COPY"),entry(4,None,"CONFIRMED_DEAD")],yedekler_proposals=[dict(position=3,keep_position=1)])
        spec=dict(authority="OWNER_DIRECT_COMMAND",request="reviewed archive",expected_sha256=checksum(raw),archive_positions=[2,4],backup_positions=[3])
        with patch("v2.block2_dedup_transaction.analyze",return_value=report):
            result,_,m,cipher=prepare(raw,spec,[],"test-only-fixture-key")
            self.assertEqual(m["total_records"],3)
            self.assertIn(b'group-title="YEDEKLER (2)",Alt',result)
            self.assertEqual(dead_exclusions(cipher,"test-only-fixture-key"),{checksum(b"https://example.invalid/3")})
            with self.assertRaises(ValueError): prepare(raw,dict(spec,archive_positions=[1]),[],"test-only-fixture-key")
