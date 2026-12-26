import unittest
from v2 import owner_trt_variant_ocr as m
from v2.playlist_parts_manager import ROOT, PLAYLIST
from v2.shared_url_identity import url_hashes


class TRTVariantOCRTests(unittest.TestCase):
    def targets(self):
        return m.current_targets(PLAYLIST.read_bytes(), (ROOT / m.SIGNED).read_bytes(), m.TARGETS)

    def test_exact_signed_targets(self):
        self.assertEqual(set(self.targets()), {x[2] for x in m.TARGETS})
        self.assertEqual(len(self.targets()), 2)

    def test_exact_player_master_and_only_pinned_variants(self):
        addresses = [t[0] for t in self.targets().values()]
        page = ('<title>TRT Haber Canlı</title><script>sources: [{src: "' + m.TRT_PARENT + '"}]</script>').encode()
        master = ('#EXTM3U\n' + ''.join('#EXT-X-STREAM-INF:BANDWIDTH=4000000\n' + a + '\n' for a in addresses)
                  + '#EXT-X-STREAM-INF:BANDWIDTH=4000000\nmaster_1440p.m3u8\n').encode()
        calls = []
        def read(url, *_):
            calls.append(url)
            return {m.TRT_PAGE: page, m.TRT_PARENT: master}[url]
        links, evidence = m.official_variant_links(read, set())
        self.assertEqual(set(links), set(self.targets()))
        self.assertEqual(calls, [m.TRT_PAGE, m.TRT_PARENT])
        self.assertFalse(evidence['master_subtitle_declared'])
        links, _ = m.official_variant_links(read, url_hashes(addresses[0]))
        self.assertNotIn(m.sha(addresses[0].encode()), links)

    def test_no_unlinked_parent_or_unrelated_origin(self):
        calls = []
        def read(url, *_):
            calls.append(url)
            return ('<title>TRT Haber</title><p>' + m.TRT_PARENT + '</p>').encode()
        self.assertFalse(m.official_variant_links(read, set())[0])
        self.assertEqual(calls, [m.TRT_PAGE])
        self.assertFalse(m.official_variant_links(lambda *_: self.fail('blocked parent'),
                                                   url_hashes(m.TRT_PARENT))[0])

    def test_bad_or_encrypted_master_rejected(self):
        address = list(self.targets().values())[0][0]
        page = ('<title>TRT Haber</title><video src="' + m.TRT_PARENT + '"></video>').encode()
        for body in (b'not HLS', ('#EXTM3U\n#EXT-X-SESSION-KEY:METHOD=AES-128,URI="key"\n#EXT-X-STREAM-INF:BANDWIDTH=10000\n' + address).encode()):
            self.assertFalse(m.official_variant_links(lambda url, *_: page if url == m.TRT_PAGE else body, set())[0])


if __name__ == "__main__":
    unittest.main()
