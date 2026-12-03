import unittest
from v2.sort_turkic_top import eligible, catalogue, prepare, checksum
def record(name,url="https://example.invalid/a",metadata=""):
    return ('#EXTINF:-1 group-title="YABANCI ARŞİVİ (6)" '+metadata+','+name+'\n'+url+'\n').encode()
class TestOfflineSort(unittest.TestCase):
    def test_foreign_names_not_selected(self):
        for name in ("NTV (BRAZIL) (720P)","NTV (MALDIVES)","BRİTİSH COMEDY","TV8 (ITALY)","ATV"):
            self.assertFalse(eligible(record(name),set()))
    def test_catalogue_finds_unlisted_local_channel(self):
        idx=catalogue([{"id":"Local.tr","name":"Local Station","country":"TR"},{"id":"Other.br","name":"NTV","country":"BR"}],[{"channel":"Local.tr","url":"https://example.invalid/a"}])
        self.assertTrue(eligible(record("Local Station"),set(),idx))
        self.assertFalse(eligible(record("Local Station"),{checksum(b"https://example.invalid/a")},idx))
        self.assertFalse(eligible(record("NTV","https://example.invalid/b",'tvg-id="Other.br"'),set(),idx))
    def test_stable_reorder_no_deletion(self):
        a,b=record("Unknown"),record("TRT Haber","https://example.invalid/b")
        result,auth,parts,manifest=prepare(b"#EXTM3U\n"+a+b,set())
        self.assertEqual(result,b"#EXTM3U\n"+b+a)
        self.assertEqual(auth["channels"],["TRT Haber"])
if __name__=="__main__":
    unittest.main()
