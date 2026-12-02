import unittest
from v2.stage2_pinned_wave_materialize import reconcile_authorized_moves,rebase_prefix
from channel_command_engine import operate,record_name
from playlist_parts_manager import checksum,split_records

class Stage2AuthorizedMoveTests(unittest.TestCase):
    def test_move_replay_and_preserve_new_archive_placement(self):
        def row(group,name):
            return f'#EXTINF:-1 group-title="{group}",{name}\nhttps://example.invalid/{name}\n'.encode()
        a=row("ANA ARŞİV (1)","A")
        f=[row("YABANCI ARŞİVİ (4)",n) for n in ("One","Two","Three","Four")]
        original=b"#EXTM3U\n"+a+b"".join(f)
        spec=dict(action="move",source="YABANCI ARŞİVİ",target="ANA ARŞİV",range={"start":1,"end":1},expected_sha256=checksum(original))
        current,_,_=operate(original,spec)
        revisions=[(checksum(original),checksum(current),1,1)]
        reconcile_authorized_moves(current,original,revisions)
        proposed=b"#EXTM3U\n"+a+b"".join([f[0],f[3],f[1],f[2]])
        result,names=rebase_prefix(current,original,proposed,2)
        self.assertEqual(names,["Four"])
        self.assertEqual([record_name(r) for r in split_records(result)[1]],["A","One","Four","Two","Three"])
        with self.assertRaises(ValueError):
            reconcile_authorized_moves(current.replace(b",Three",b",Other"),original,revisions)
