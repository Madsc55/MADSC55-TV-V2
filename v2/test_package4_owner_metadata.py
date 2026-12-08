import unittest
from unittest.mock import patch
from v2.package4_owner_metadata import clean_new_name, reviewed_logo, prepare_chat_command
from v2.block2_owner_integration import parse_command
from v2.package2_evidence import digest_url

class PackageFourTests(unittest.TestCase):
    def test_new_name(self):
        self.assertEqual(clean_new_name("  istanbul   ışık  "), "İSTANBUL IŞIK")
        for value in ("", "a,b", "a\u200bb", "a\nb"):
            with self.assertRaises(ValueError):
                clean_new_name(value)

    def test_category_removal_is_lossless_hide(self):
        spec = parse_command('"HABER" kategorisini kaldır', "a" * 64)
        self.assertEqual(spec["action"], "hide_category")

    def test_reviewed_logo(self):
        candidate = {"country":"TR", "channel_id":"fixture.tr", "url":"https://example.invalid/live"}
        logo = "https://example.invalid/logo.png"
        evidence = {"url_sha256":digest_url(candidate["url"]), "identity_evidence_verified":True,
                    "observed_channel_id":"fixture.tr", "logo":{"official_origin_verified":True,
                    "content_verified":True,"channel_id":"fixture.tr","url":logo,
                    "official_source_url":"https://example.invalid/", "content_sha256":"a"*64}}
        self.assertEqual(reviewed_logo(candidate,evidence),logo)
        with self.assertRaises(ValueError):
            reviewed_logo(dict(candidate,country="US"),evidence)
        with self.assertRaises(ValueError):
            reviewed_logo(candidate,dict(evidence,url_sha256="b"*64))

    def test_chat_defaults_to_preflight(self):
        with patch("v2.owner_physical_pr.publish") as publish:
            prepare_chat_command(None,"fixture","a"*64,b"",[],"","fixture")
            self.assertTrue(publish.call_args.kwargs["check_only"])

    def test_publisher_logo_bytes_and_foreign_no_fetch(self):
        import struct
        import zlib
        from v2.package4_owner_metadata import prepare_reviewed_new_channel
        from v2.playlist_parts_manager import checksum
        def chunk(kind, payload):
            return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))
        data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB",4,4,8,2,0,0,0))
                + chunk(b"IDAT", zlib.compress(bytes(13 * 4))) + chunk(b"IEND", b""))
        row = {"country":"TR", "channel_id":"fixture.tr", "name":"istanbul tv",
               "url":"https://example.invalid/live"}
        logo = "https://example.invalid/logo.png"
        evidence = {"url_sha256":digest_url(row["url"]), "identity_evidence_verified":True,
                    "observed_channel_id":"fixture.tr", "logo":{"official_origin_verified":True,
                    "content_verified":True,"channel_id":"fixture.tr","url":logo,
                    "official_source_url":"https://example.invalid/", "content_sha256":checksum(data)}}
        result = prepare_reviewed_new_channel(row, [evidence], read_asset=lambda *a: data)
        self.assertEqual((result["name"],result["logo"]),("İSTANBUL TV",logo))
        with self.assertRaises(ValueError):
            prepare_reviewed_new_channel(row,[evidence],read_asset=lambda *a: b"bad")
        with self.assertRaises(ValueError):
            prepare_reviewed_new_channel(dict(row,country="US"),[evidence],
                                         read_asset=lambda *a: self.fail("foreign fetch"))

    def test_exact_owner_grammar_coverage(self):
        cases = [
            ('"A" kanalını "https://example.invalid/live" adresiyle ve "https://example.invalid/logo.png" logosuyla yeni "B" kategorisine ekle',"add"),
            ('"A" kategorisinin 1. sırasındaki kanalı sil',"delete"),
            ('"A" kategorisinin 1. sırasındaki kanalı "B" kategorisinin sonuna taşı',"move"),
            ('"A" kategorisinin 1. sırasından 2. sırasına kadar olan kanalları "B" kategorisinin başına kopyala',"copy"),
            ('"A" kategorisinin 1. sırasındaki kanalın logosunu "https://example.invalid/logo.png" olarak değiştir',"edit"),
            ('"A" kategorisinin 1. sırasındaki kanalı 2. sıraya taşı',"reorder"),
            ('"A" ve "B" kategorilerinin yerini değiştir',"category_reorder"),
            ('"A" kategorisini gizle',"hide_category"),
            ('"A" kategorisini geri yükle',"restore_category"),
        ]
        for command, action in cases:
            with self.subTest(action=action):
                self.assertEqual(parse_command(command,"a"*64)["action"],action)

if __name__ == "__main__":
    unittest.main()
