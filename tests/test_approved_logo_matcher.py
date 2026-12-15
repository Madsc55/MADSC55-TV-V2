import unittest

from v2.approved_logo_fill import (
    blank_logo_record, logo_name, match_approved_logo, validate_logo_fill, REQUEST
)
from v2.playlist_parts_manager import checksum

URL = "https://example.com/stream.m3u8"
LOGO = "https://example.com/logo.png"

def record(name, url=URL, group="YEDEKLER", logo=""):
    return ('#EXTINF:-1 tvg-id="id" tvg-logo="' + logo + '" group-title="' +
            group + '",' + name + '\n' + url + '\n').encode()

def entry(name="TRT 2", url=URL):
    return dict(name=name, country="TR", languages=["tr"],
                url_sha256=checksum(url.encode()), publisher_page="https://example.com/",
                logo_url=LOGO, logo_sha256="a"*64,
                evidence="PUBLISHER_CONFIRMED_RECORD_AND_LOGO")

class ApprovedLogoMatcherTests(unittest.TestCase):
    def setUp(self):
        self.approved = entry()
        self.registry = {checksum(record("TRT 2")):self.approved}
        self.spec = dict(operation="metadata", request=REQUEST+"test", channels=["TRT 2"])

    def test_exact_and_safe_fallback(self):
        self.assertIs(match_approved_logo(record("TRT 2"),self.registry),self.approved)
        before = record("TRT 2 1080P FULL HD YENI YEDEK ADAY")
        self.assertIs(match_approved_logo(before,self.registry),self.approved)
        after = blank_logo_record(before,self.approved,fallback=True)
        self.assertEqual(after,before.replace(b'tvg-logo=""',b'tvg-logo="'+LOGO.encode()+b'"'))
        self.assertTrue(validate_logo_fill([before],[after],self.spec,self.registry))

    def test_exact_turkish_labels_only(self):
        self.assertEqual(logo_name("çiftçi tv HD"),logo_name("ÇİFTÇİ TV"))
        for name in ("TRT 1 HD","TRT 2 1 HD","TRT 2 [TEST]","TRT 2 [GEO-BLOCKED]"):
            self.assertIsNone(match_approved_logo(record(name),self.registry))
        self.assertNotEqual(logo_name("ÇİFTÇİ TV"),logo_name("CIFTCI TV"))
        self.assertIsNone(match_approved_logo(record("TRT 2 HD","https://example.com/other"),self.registry))

    def test_conflict_and_protections(self):
        before = record("TRT 2 HD")
        conflict = dict(self.approved,logo_url="https://example.com/other.png",logo_sha256="b"*64)
        self.assertIsNone(match_approved_logo(before,dict(self.registry,**{"f"*64:conflict})))
        for item in (record("TRT 2 HD",group="⚠️ ÇALIŞMAYANLAR"),
                     record("TRT 2 HD",group="YABANCI ARŞİVİ"),
                     record("TRT 2 HD",logo="https://example.com/existing.png")):
            with self.assertRaises(ValueError):
                blank_logo_record(item,self.approved,fallback=True)
        after=blank_logo_record(before,self.approved,fallback=True)
        self.assertFalse(validate_logo_fill([before,before],[after,before],self.spec,self.registry))
        self.assertFalse(validate_logo_fill([before],[after.replace(URL.encode(),b"https://example.com/other")],
                                            self.spec,self.registry))

if __name__ == "__main__":
    unittest.main()
