"""Isolated OWNER queue acceptance; all writes confined to temporary directories."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts import apply_owner_manifest as owner
from v2.owner_cleanup_guard import protected_positions
from v2.dedup_archive import analyze
from v2.test_dedup_archive import proof

class OwnerAcceptance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.parts = self.root / "v2/playlists/parts"
        self.parts.mkdir(parents=True)
        self.groups = ["ULUSAL-HEPSİ", "HABER", "SPOR", "FAVORİLER", "FAVORİLER 1", "FAVORİLER 2"] + ["GRUP %d" % i for i in range(15)] + ["YABANCI ARŞİV"]
        self.header = b"#EXTM3U\n"
        self.rows = []
        entries = []
        for i, group in enumerate(self.groups):
            data = self.record(group, "base%d" % i) + self.record(group, "other%d" % i)
            self.rows.append(data)
            filename = "%04d.m3u" % i
            (self.parts / filename).write_bytes(data)
            entries.append(dict(file=filename, group=group+" (2)", records=2, sha256=owner.digest(data)))
        self.raw = self.header + b"".join(self.rows)
        (self.root / owner.PLAY).write_bytes(self.raw)
        self.write(self.parts / "manifest.json", dict(entries=entries,total_records=44,source_sha256=owner.digest(self.raw),header_hex=self.header.hex()))
        self.write(self.root / "v2/owner_cleanup_protection.json", dict(version=1,names=[],url_sha256=[]))
    def write(self,path,obj):
        path.write_text(json.dumps(obj,ensure_ascii=False),encoding="utf-8")
    def record(self,group,name):
        return ('#EXTINF:-1 group-title="%s (2)",%s\nhttps://example.invalid/%s\n' % (group,name,name)).encode()
    def execute(self,*commands):
        path=self.root / "v2/owner_command_queue.json"
        raw=(self.root / owner.PLAY).read_bytes()
        self.write(path,dict(version=1,owner_override=True,base_sha256=owner.digest(raw),commands=list(commands)))
        with patch.object(owner,"ROOT",self.root), patch.object(owner,"PARTS",self.parts):
            owner.apply_queue()
        result=(self.root / owner.PLAY).read_bytes()
        manifest=json.loads((self.parts/"manifest.json").read_text())
        self.assertEqual(len(manifest["entries"]),22)
        chunks=[(self.parts/e["file"]).read_bytes() for e in manifest["entries"]]
        self.assertEqual(result,self.header+b"".join(chunks))
        self.assertEqual(manifest["source_sha256"],owner.digest(result))
        self.assertEqual(manifest["total_records"],len(owner.split(result)[1]))
        self.assertEqual(chunks[-1],self.rows[-1])
        for e,c in zip(manifest["entries"],chunks):
            self.assertEqual(e["sha256"],owner.digest(c))
            self.assertEqual(e["records"],len(owner.split(c)[1]))
        return result
    def select(self,action,**kw):
        return dict(action=action,source=self.groups[0],url="https://example.invalid/base0",**kw)
    def test_01_add(self):
        result=self.execute(dict(action="add_channel",category=self.groups[0],record=self.record(self.groups[0],"new").decode()))
        self.assertIn(b"/new\n",result)
    def test_02_delete(self):
        self.assertNotIn(b"/base0\n",self.execute(self.select("delete_channel")))
    def test_03_move(self):
        result=self.execute(self.select("move_channel",category=self.groups[1]))
        self.assertIn(b'HABER (3)",base0',result)
        self.assertEqual(result.count(b"/base0\n"),1)
    def test_move_preserves_other_memberships(self):
        self.execute(self.select("copy_to_categories",categories=self.groups[3:6]))
        result=self.execute(self.select("move_channel",category=self.groups[1]))
        self.assertEqual(result.count(b"/base0\n"),4)
        rows=[r for r in owner.split(result)[1] if b"/base0\n" in r]
        self.assertEqual({owner.logical(r).decode() for r in rows},set([self.groups[1]]+self.groups[3:6]))

    def test_04_copy_multiple(self):
        result=self.execute(self.select("copy_to_categories",categories=self.groups[1:3]))
        self.assertEqual(result.count(b"/base0\n"),3)
    def test_05_favorites(self):
        result=self.execute(*(self.select("favorite_channel",category=g) for g in self.groups[3:6]))
        self.assertEqual(result.count(b"/base0\n"),4)
    def test_06_reorder(self):
        order=self.groups[:]; order[0],order[1]=order[1],order[0]
        result=self.execute(dict(action="reorder_categories",categories=order))
        self.assertTrue(owner.split(result)[1][0].startswith(b'#EXTINF:-1 group-title="HABER'))
    def test_07_cross_category_cleanup(self):
        raw=self.execute(self.select("copy_to_categories",categories=self.groups[1:6]))
        rows=owner.split(raw)[1]
        positions=protected_positions(rows,dict(version=1,names=[],url_sha256=[]))
        self.assertEqual(sum(b"/base0\n" in r for i,r in enumerate(rows,1) if i in positions),6)
        self.assertFalse(analyze(raw,[proof(raw,"https://example.invalid/base0")])["archive_proposals"])
    def test_08_last_working(self):
        raw=self.header+self.record(self.groups[0],"single")
        evidence = proof(raw,"https://example.invalid/single")
        self.assertFalse(analyze(raw,[evidence])["archive_proposals"])
        duplicates = raw + self.record(self.groups[0],"single")
        proposal = analyze(duplicates,[proof(duplicates,"https://example.invalid/single")])
        self.assertEqual([(p["position"], p["keep_position"]) for p in proposal["archive_proposals"]], [(2, 1)])
        variant = self.record(self.groups[1],"single").replace(b"example.invalid", b"EXAMPLE.invalid:443")
        across = duplicates + variant
        self.assertFalse(analyze(across,[proof(across,"https://example.invalid/single")])["archive_proposals"])
    def test_09_owner_protected(self):
        self.execute(dict(action="add_channel",category=self.groups[0],record=self.record(self.groups[0],"new").decode()))
        registry=json.loads((self.root/"v2/owner_cleanup_protection.json").read_text())
        raw=(self.root/owner.PLAY).read_bytes()
        self.assertIn(owner.digest(b"https://example.invalid/new"),registry["url_sha256"])
        self.assertTrue(any(b"/new\n" in r for i,r in enumerate(owner.split(raw)[1],1) if i in protected_positions(owner.split(raw)[1],registry)))
    def test_10_parts_hash_and_stale(self):
        self.execute(self.select("copy_to_categories",categories=[self.groups[1]]))
        path=self.root/"v2/owner_command_queue.json"
        self.write(path,dict(version=1,owner_override=True,base_sha256="0"*64,commands=[self.select("delete_channel")]))
        before=(self.root/owner.PLAY).read_bytes()
        with patch.object(owner,"ROOT",self.root),patch.object(owner,"PARTS",self.parts):
            with self.assertRaises(ValueError): owner.apply_queue()
        self.assertEqual(before,(self.root/owner.PLAY).read_bytes())

    def test_range_ordered_copy_and_move(self):
        result = self.execute(
            dict(action="by_range", source="ulusal", start=1, end=1,
                 categories=["Favoriler 1", "Favoriler 2"], mode="copy"),
            dict(action="by_range", source="ulusal", start=1, end=1,
                 categories=["Haber"], mode="move"),
        )
        rows = [r for r in owner.split(result)[1] if b"/base0\n" in r]
        self.assertEqual({owner.logical(r).decode() for r in rows},
                         {"HABER", "FAVORİLER 1", "FAVORİLER 2"})
        self.assertEqual(len(rows), 3)

    def test_range_invalid_preserves_playlist_and_parts(self):
        before = {p: p.read_bytes() for p in self.parts.iterdir()}
        for command in [
            dict(action="by_range", source="ulusal", start=0, end=1, categories=["Haber"]),
            dict(action="by_range", source="Yabancı Arşiv", start=1, end=1, categories=["Haber"]),
            dict(action="by_range", source="ulusal", start=1, end=2, categories=["Haber"], mode="move"),
            dict(action="by_range", source="ulusal", start=1, end=1, categories=["Yabancı Arşiv"]),
        ]:
            with self.assertRaises(ValueError):
                self.execute(command)
            self.assertEqual((self.root / owner.PLAY).read_bytes(), self.raw)
            self.assertEqual({p: p.read_bytes() for p in self.parts.iterdir()}, before)

    def test_reorder_alias(self):
        order = self.groups[:]
        order[0], order[1] = "Haber", "ulusal"
        result = self.execute(dict(action="reorder_categories", categories=order))
        self.assertEqual(owner.logical(owner.split(result)[1][0]).decode(), "HABER")

if __name__ == "__main__":
    unittest.main()
