"""Read-only acceptance against the real canonical snapshot and negative cases."""
import json
import unittest
from pathlib import Path
from v2.owner_universal_engine import dry_run
from v2.playlist_parts_manager import split_records, category, checksum

ROOT = Path(__file__).resolve().parents[1]
class UniversalOwnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
        p = ROOT/"v2/playlists/parts"
        cls.manifest = json.loads((p/"manifest.json").read_text())
        cls.parts = [(p/e["file"]).read_bytes() for e in cls.manifest["entries"]]
    def run_plan(self, commands, **overrides):
        q = dict(version=2, owner_override=True, base_sha256=checksum(self.raw), commands=commands)
        q.update(overrides)
        return dry_run(self.raw,self.manifest,self.parts,q)
    def test_startup_and_visibility(self):
        r = self.run_plan([dict(action="ibo_startup_order"),dict(action="archive_visibility",categories=["Ana Arşiv","Türk Arşivi","Yabancı Arşiv","ÇALIŞMAYANLAR"],visible=False)])
        self.assertEqual(r["records_before"],r["records_after"])
        self.assertEqual(r["parts"],22)
        self.assertEqual(r["deleted"],0)
        self.assertFalse(r["playlist_written"])
        self.assertFalse(r["device_verified"])
        self.assertEqual(len(r["hidden_preferences"]),4)
        self.assertIn("FAVORİLER 1",r["category_order"][0])
        self.assertIn("FAVORİLER 2",r["category_order"][1])
        self.assertEqual(r["manifest"]["entries"][15:],self.manifest["entries"][15:])
    def test_multiple_range_copy(self):
        r = self.run_plan([dict(action="by_range",source="Yedekler",start=1,end=3,categories=["Favoriler 1","Favoriler 2"],mode="copy")])
        self.assertGreaterEqual(r["records_after"],r["records_before"])
        self.assertEqual(r["traces"][0]["count"],3)
    def test_names_and_smart(self):
        from collections import Counter
        rows = [r for r in split_records(self.raw)[1] if "YEDEKLER" in category(r)]
        names = [r.splitlines()[0].rsplit(b",",1)[-1].decode() for r in rows]
        from v2.owner_universal_engine import fold
        counts = Counter(map(fold,names))
        name = next(n for n in names if fold(n) and counts[fold(n)]==1)
        r = self.run_plan([dict(action="by_names",source="Yedekler",names=[name],categories=["Favoriler 1"],mode="copy"),dict(action="match_smart",source="Yedekler",keywords=[name],categories=["Favoriler 2"],mode="copy")])
        self.assertEqual(len(r["traces"]),2)
    def test_unknown_stale_and_protected_fail_closed(self):
        for command in [dict(action="delete_channel"),dict(action="by_range",source="Yabancı Arşiv",start=1,end=2,categories=["Hepsi"]),dict(action="by_range",source="Yedekler",start=0,end=2,categories=["Hepsi"])]:
            with self.assertRaises(ValueError):
                self.run_plan([command])
        with self.assertRaises(ValueError):
            self.run_plan([dict(action="ibo_startup_order")],base_sha256="0"*64)
        with self.assertRaises(ValueError):
            self.run_plan([dict(action="ibo_startup_order")],owner_override=False)
    def test_previous_source_hash_does_not_override_current_revision_binding(self):
        import copy
        q=dict(version=2,owner_override=True,base_sha256=checksum(self.raw),
               commands=[dict(action="archive_visibility",categories=["Ana Arşiv"],visible=False)])
        manifest=copy.deepcopy(self.manifest)
        manifest["source_sha256"]="a"*64
        self.assertFalse(dry_run(self.raw,manifest,self.parts,q)["playlist_written"])
        manifest["entries"][0]["sha256"]="0"*64
        with self.assertRaisesRegex(ValueError,"Part digest mismatch"):
            dry_run(self.raw,manifest,self.parts,q)
        manifest["source_sha256"]="invalid"
        with self.assertRaisesRegex(ValueError,"Base playlist mismatch"):
            dry_run(self.raw,manifest,self.parts,q)

    def test_no_write(self):
        self.run_plan([dict(action="archive_visibility",categories=["Ana Arşiv"],visible=False)])
        self.assertEqual((ROOT/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes(),self.raw)
