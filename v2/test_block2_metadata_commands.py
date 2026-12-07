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
    def test_managed_archive_add_and_rename_use_alphabetical_position(self):
        raw = self.raw.replace(b"B (1)", b"T\xc3\x9cRK AR\xc5\x9e\xc4\xb0V\xc4\xb0 (1)")
        spec = dict(self.base, expected_sha256=checksum(raw), action="add",
                    target="TÜRK ARŞİVİ", name="Alpha", url="https://example.invalid/3")
        added, _, _ = prepare_edit(raw, spec, set())
        self.assertLess(added.index(b",Alpha"), added.index(b",Two"))
        renamed, _, _ = prepare_edit(added, dict(self.base, expected_sha256=checksum(added),
                                               action="edit", source="TÜRK ARŞİVİ",
                                               channels=[{"position": 1}], changes={"name":"Zulu"}), set())
        self.assertLess(renamed.index(b",Two"), renamed.index(b",Zulu"))
        self.assertTrue(renamed.startswith(raw.split(b'#EXTINF:-1 group-title="T')[0]))

    def test_url_edit_preserves_display_commas_and_every_other_byte(self):
        raw = (b'#EXTM3U\r\n#EXTINF:-1 group-title="A (1)",One\r\nhttps://example.invalid/1\r\n'
               b'#EXTINF:-1 tvg-name="News, Local" group-title="B (1)",News, Local\r\n'
               b'#EXTVLCOPT:program=1\r\n  https://example.invalid/2  ')
        spec = dict(self.base, expected_sha256=checksum(raw), action="edit", source="B",
                    channels=[{"position": 1}], changes={"url": "https://example.invalid/3"})
        result, parts, manifest = prepare_edit(raw, spec, set())
        self.assertEqual(result, raw.replace(b"https://example.invalid/2", b"https://example.invalid/3"))
        self.assertFalse(result.endswith(b"\n"))
        self.assertEqual(bytes.fromhex(manifest["header_hex"]) +
                         b"".join(parts[e["file"]] for e in manifest["entries"]), result)
        renamed, _, _ = prepare_edit(raw, dict(spec, changes={"name": "RENAMED"}), set())
        self.assertEqual(renamed, raw.replace(b'",News, Local\r\n', b'",RENAMED\r\n'))

    def test_existing_url_collision_refused_but_different_query_preserved(self):
        spec = dict(self.base, action="edit", channels=["One"])
        with self.assertRaisesRegex(ValueError, "belongs to another record"):
            prepare_edit(self.raw, dict(spec, changes={"url": "https://EXAMPLE.invalid/2"}), set())
        result, _, _ = prepare_edit(self.raw, dict(spec, changes={"url": "https://example.invalid/2?program=3"}), set())
        self.assertIn(b"https://example.invalid/2?program=3", result)
        self.assertIn(b"https://example.invalid/2\n", result)

    def test_unchanged_shared_url_remains_unchanged_and_bad_new_addresses_fail(self):
        raw = self.raw.replace(b"https://example.invalid/2", b"https://example.invalid/1")
        spec = dict(self.base, action="edit", channels=["One"], expected_sha256=checksum(raw))
        result, _, _ = prepare_edit(raw, dict(spec, changes={"url": "https://example.invalid/1"}), set())
        self.assertEqual(result, raw)
        for value in ("https://example.invalid:bad/stream", "https://example.invalid/space here",
                      "https://user@example.invalid/path", "https://example.invalid/live#fragment",
                      "https://example.invalid:0/live"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "Invalid URL"):
                prepare_edit(raw, dict(spec, changes={"url": value}), set())

    def test_category_order(self):
        result,_,_=prepare_edit(self.raw,dict(self.base,action="category_reorder",order=["B","A"]),set())
        self.assertLess(result.index(b",Two"),result.index(b",One"))
    def test_injection(self):
        with self.assertRaises(ValueError): prepare_edit(self.raw,dict(self.base,action="edit",channels=["One"],changes={"name":"Bad\n#EXTINF"}),set())
