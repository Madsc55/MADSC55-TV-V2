import unittest
from hashlib import sha256
from v2.block2_owner_integration import parse_command, proposal, filter_discovery, pending_positions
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
