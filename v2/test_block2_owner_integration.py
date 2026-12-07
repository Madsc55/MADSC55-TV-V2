import unittest
from hashlib import sha256
from v2.block2_owner_integration import bind_category_swap, parse_command, proposal, filter_discovery, pending_positions
from v2.playlist_parts_manager import checksum

def rec(name, group, url):
    return f'#EXTINF:-1 group-title="{group}",{name}\n{url}\n'.encode()

class Block2Tests(unittest.TestCase):
    def setUp(self):
        self.raw = b"#EXTM3U\n" + rec("A","ULUSAL","https://example.invalid/a") + rec("B","ULUSAL","https://example.invalid/b") + rec("C","YEDEKLER","https://example.invalid/c")
    def test_move_and_parts(self):
        spec = parse_command('"A" kanalını "YEDEKLER" kategorisinin başına taşı', checksum(self.raw))
        result, parts, manifest, _, report = proposal(self.raw,spec)
        self.assertEqual(report["deleted"],0)
        self.assertEqual(manifest["total_records"],3)
        self.assertIn(b",A\n",result)
    def test_parse_exact_single_move_or_copy(self):
        digest = checksum(self.raw)
        for ending, action, position in (("başına taşı", "move", 1), ("sonuna kopyala", "copy", None)):
            command = f'"ULUSAL" kategorisinin 2. sırasındaki kanalı "FAVORİLER" kategorisinin {ending}'
            with self.subTest(ending=ending):
                parsed = parse_command(command, digest)
                self.assertEqual(parsed["channels"], [{"position": 2}])
                self.assertEqual((parsed["source"], parsed["target"]), ("ULUSAL", "FAVORİLER"))
                self.assertEqual((parsed["action"], parsed.get("position")), (action, position))
                self.assertEqual(parsed["expected_sha256"], digest)
        with self.assertRaisesRegex(ValueError, "Invalid ordinal"):
            parse_command('"ULUSAL" kategorisinin 0. sırasındaki kanalı "FAVORİLER" kategorisinin başına taşı', digest)

    def test_category_pair_is_bound_to_the_exact_current_order(self):
        raw = self.raw + rec("Foreign", "YABANCI ARŞİVİ", "https://example.invalid/foreign")
        text = '"ULUSAL" ve "YEDEKLER" kategorilerinin yerini değiştir'
        spec = parse_command(text, checksum(raw))
        bound = bind_category_swap(raw, spec)
        self.assertEqual(bound["order"], ["YEDEKLER", "ULUSAL", "YABANCI ARŞİVİ"])
        self.assertNotIn("swap", bound)
        self.assertEqual(spec["swap"], ["ULUSAL", "YEDEKLER"])
        self.assertEqual(bound["request"], text)
        with self.assertRaisesRegex(ValueError, "Unbound"):
            bind_category_swap(self.raw, spec)
        with self.assertRaisesRegex(ValueError, "Unknown category"):
            bind_category_swap(raw, dict(spec, swap=["ULUSAL", "Unknown"]))
        with self.assertRaisesRegex(ValueError, "distinct"):
            bind_category_swap(raw, dict(spec, swap=["ULUSAL", "ulusal"]))

    def test_stale_and_ambiguous(self):
        spec = parse_command('"A" kanalını "YEDEKLER" kategorisinin başına taşı', "0"*64)
        with self.assertRaises(ValueError): proposal(self.raw,spec)
        with self.assertRaises(ValueError): parse_command("hepsini sil",checksum(self.raw))
    def test_exclusion(self):
        url = "https://example.invalid/a"
        self.assertEqual(filter_discovery([{"url":url}],{sha256(url.encode()).hexdigest()}),[])
        with self.assertRaises(ValueError): filter_discovery([],None)
    def test_pending(self):
        self.assertEqual(pending_positions([{"position":1,"classification":"RECHECK_REQUIRED"}],[1,2]),[1,2])
        with self.assertRaises(ValueError): pending_positions([{"position":3}],[1,2])
