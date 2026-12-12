import unittest
from v2.block2_owner_integration import parse_command, bind_exact_selectors
from v2.channel_command_engine import grouped,resolve_selectors
from v2.playlist_parts_manager import checksum

RAW=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.org/one\n#EXTINF:-1 group-title="B (1)",Two\nhttps://example.org/two\n'
SHA=checksum(RAW)

class OwnerSetupHardeningTests(unittest.TestCase):
    def test_invisible_controls(self):
        for char in ("\u202e","\u200b","\x00"):
            with self.assertRaises(ValueError):
                parse_command('"A'+char+'" kategorisini gizle',SHA)

    def test_exact_category_order(self):
        for text in ('Kategorileri "A" sırasına göre düzenle','Kategorileri "A", "A" sırasına göre düzenle'):
            with self.assertRaises(ValueError):
                bind_exact_selectors(RAW,parse_command(text,SHA))
        spec=parse_command('Kategorileri "B", "A" sırasına göre düzenle',SHA)
        self.assertEqual(bind_exact_selectors(RAW,spec),spec)

    def test_global_delete_cannot_claim_a_source_category(self):
        spec = dict(parse_command('Kategorileri "B", "A" sırasına göre düzenle', SHA),
                    action="delete", positions=[1], source="B")
        with self.assertRaisesRegex(ValueError, "ambiguous deletion"):
            bind_exact_selectors(RAW, spec)

    def test_strict_selection(self):
        buckets=grouped(RAW)[1]
        for selector in ({"position":1,"unexpected":True},{"url":None},{"url":""}):
            with self.assertRaises(ValueError):
                resolve_selectors(buckets,{"source":"A","channels":[selector]})
        self.assertEqual(len(resolve_selectors(buckets,{"source":"A","channels":[{"position":1}]})),1)

    def test_epg_edit_rejected_before_proposal(self):
        spec=parse_command('"A" kategorisinin 1. sırasındaki kanalın EPG kimliğini "fixture" olarak değiştir',SHA)
        with self.assertRaises(ValueError):
            bind_exact_selectors(RAW,spec)
