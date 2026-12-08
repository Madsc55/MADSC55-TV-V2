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

if __name__ == "__main__":
    unittest.main()
