import unittest
from v2.block2_metadata_commands import prepare_edit
from v2.playlist_parts_manager import checksum

class MetadataCommandTests(unittest.TestCase):
    def setUp(self):
        self.raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/1\n#EXTINF:-1 group-title="B (1)",Two\nhttps://example.invalid/2\n'
        self.base=dict(authority="OWNER_DIRECT_COMMAND",request="explicit owner edit",expected_sha256=checksum(self.raw))
    def test_edit(self):
        result,_,m=prepare_edit(self.raw,dict(self.base,action="edit",channels=["One"],changes={"name":"New","tvg-id":"new.id"}),set())
        self.assertIn(b",New\n",result)
        self.assertIn(b'tvg-id="new.id"',result)
        self.assertEqual(m["total_records"],2)
    def test_name_edit_preserves_crlf_and_unrelated_labels(self):
        raw = self.raw.replace(b"A (1)", b"A").replace(b"B (1)", b"B (99)")
        raw = raw.replace(b"\n", b"\r\n")
        spec = dict(self.base, expected_sha256=checksum(raw), action="edit",
                    channels=["One"], changes={"name": "New"})
        result, parts, manifest = prepare_edit(raw, spec, set())
        self.assertEqual(result, raw.replace(b",One\r\n", b",New\r\n"))
        self.assertEqual(manifest["source_sha256"], checksum(raw))
        self.assertEqual(bytes.fromhex(manifest["header_hex"]) +
                         b"".join(parts[e["file"]] for e in manifest["entries"]), result)

    def test_add_and_exclude(self):
        spec=dict(self.base,action="add",target="C",create_category=True,name="Three",url="https://example.invalid/3")
        _,_,m=prepare_edit(self.raw,spec,set())
        self.assertEqual(m["total_records"],3)
        with self.assertRaises(ValueError): prepare_edit(self.raw,spec,{checksum(spec["url"].encode())})
    def test_category_order(self):
        result,_,_=prepare_edit(self.raw,dict(self.base,action="category_reorder",order=["B","A"]),set())
        self.assertLess(result.index(b",Two"),result.index(b",One"))
    def test_injection(self):
        with self.assertRaises(ValueError): prepare_edit(self.raw,dict(self.base,action="edit",channels=["One"],changes={"name":"Bad\n#EXTINF"}),set())
