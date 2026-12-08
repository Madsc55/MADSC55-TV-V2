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

    def test_exact_selector_revision_and_bounds(self):
        from v2.block2_owner_integration import bind_exact_selectors
        from v2.playlist_parts_manager import checksum
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n#EXTINF:-1 group-title="B (1)",Two\nhttps://example.invalid/b\n'
        good=parse_command('"A" kategorisinin 1. sırasındaki kanalı "B" kategorisinin sonuna taşı',checksum(raw))
        self.assertEqual(bind_exact_selectors(raw,good),good)
        with self.assertRaises(ValueError):
            bind_exact_selectors(raw,dict(good,expected_sha256="a"*64))
        bad=parse_command('"A" kategorisinin 1. sırasındaki kanalı 2. sıraya taşı',checksum(raw))
        with self.assertRaises(ValueError):
            bind_exact_selectors(raw,bad)

    def test_category_delta_exact_roundtrip(self):
        from v2.block2_category_archive import transform
        from v2.package_a_transaction import verify_category_delta
        from v2.playlist_parts_manager import checksum
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n#EXTINF:-1 group-title="B (1)",Two\nhttps://example.invalid/b\n#EXTINF:-1 group-title="C (1)",Three\nhttps://example.invalid/c\n'
        secret="offline-category-roundtrip-fixture"
        hide=parse_command('"B" kategorisini gizle',checksum(raw))
        result,_,_,archive=transform(raw,hide,secret)
        verify_category_delta(raw,result,hide,secret,None,archive)
        restore=parse_command('"B" kategorisini geri yükle',checksum(result))
        restored,_,_,after=transform(result,restore,secret,archive)
        verify_category_delta(result,restored,restore,secret,archive,after)
        self.assertEqual(restored,raw)
        with self.assertRaises(ValueError):
            verify_category_delta(result,restored.replace(b"Three",b"Wrong"),restore,secret,archive,after)

    def test_bound_chat_requires_confirmation_before_submit(self):
        from v2.package4_owner_metadata import prepare_bound_chat_command
        command='"A" kategorisini gizle'
        with patch("v2.package4_owner_metadata.prepare_chat_command") as call:
            with self.assertRaises(ValueError):
                prepare_bound_chat_command(None,command,"a"*64,b"",[],"","fixture",submit=True)
            call.assert_not_called()
            prepare_bound_chat_command(None,command,"a"*64,b"",[],"","fixture")
            self.assertFalse(call.call_args.kwargs["submit"])

    def test_original_logo_required_before_fetch(self):
        from v2.package4_owner_metadata import require_original_logo
        from unittest.mock import Mock
        address="https://example.invalid/live"
        logo="https://example.invalid/logo.png"
        read=Mock()
        row=dict(url=address,url_sha256=digest_url(address),origin="TR",channel_id="fixture.tr",identity_evidence_verified=True)
        with self.assertRaises(ValueError):
            require_original_logo(address,logo,[row],read_asset=read)
        read.assert_not_called()
        evidence=dict(url_sha256=digest_url(address),identity_evidence_verified=True,observed_channel_id="fixture.tr",
                      logo=dict(official_origin_verified=True,content_verified=True,channel_id="fixture.tr",url=logo,official_source_url="https://example.invalid/",content_sha256="a"*64))
        row["publisher_logo_evidence"]=evidence
        with self.assertRaises(ValueError):
            require_original_logo(address,"https://example.invalid/wrong.png",[row],read_asset=read)
        read.assert_not_called()
        with patch("v2.package4_owner_metadata.discover_reviewed_logo",return_value=logo) as verify:
            self.assertEqual(require_original_logo(address,logo,[row],read_asset=read),logo)
            verify.assert_called_once()


    def test_invalid_new_name_rejected_before_logo_fetch(self):
        from v2.package4_owner_metadata import prepare_reviewed_new_channel
        from unittest.mock import Mock
        read=Mock()
        with self.assertRaises(ValueError):
            prepare_reviewed_new_channel({"name":"bad\nname"}, [], read_asset=read)
        read.assert_not_called()

    def test_owner_range_limits_before_transform(self):
        for first,last in ((0,1),(3,2),(1,2501)):
            command=f'"A" kategorisinin {first}. sırasından {last}. sırasına kadar olan kanalları "B" kategorisinin sonuna taşı'
            with self.subTest(first=first,last=last),self.assertRaises(ValueError):
                parse_command(command,"a"*64)
        command='"A" kategorisinin 1. sırasından 2500. sırasına kadar olan kanalları "B" kategorisinin sonuna taşı'
        self.assertEqual(parse_command(command,"a"*64)["range"],{"start":1,"end":2500})

if __name__ == "__main__":
    unittest.main()
