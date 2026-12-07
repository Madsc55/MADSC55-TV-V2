import unittest

from playlist_parts_manager import checksum, split_records
from v2.owner_name_review import review, turkish_upper


def playlist():
    return ('#EXTM3U\r\n'
            '#EXTINF:-1 tvg-name="News, Local" group-title="YEDEKLER (3)",News, Local\r\n'
            'https://fixture.invalid/a?token=fixture-only\r\n'
            '#EXTINF:-1 group-title="YEDEKLER (3)",izmir ışık\r\nhttps://fixture.invalid/b\r\n'
            '#EXTINF:-1 group-title="YEDEKLER (3)",Dıs\u0327\r\nhttps://fixture.invalid/c\r\n'
            '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign, Only\r\nhttps://fixture.invalid/foreign\r\n').encode()


class OwnerNameReviewTests(unittest.TestCase):
    def test_summary_is_scoped_and_excludes_all_names_urls_and_proposals(self):
        result = review(playlist())
        self.assertEqual(result["record_count"], 3)
        self.assertEqual(result["finding_counts"], {"DISPLAY_COMMA": 1, "NON_NFC_DISPLAY_NAME": 1})
        self.assertIsNone(result["selected"])
        self.assertNotIn("fixture.invalid", str(result))
        self.assertNotIn("News", str(result))

    def test_exact_name_preserves_commas_and_blocks_inherited_ambiguity(self):
        raw = playlist()
        selected = review(raw, expected_sha256=checksum(raw), position=1, uppercase=True)["selected"]
        self.assertEqual(selected["name"], "News, Local")
        self.assertEqual(selected["uppercase_status"], "FORMAT_REVIEW_REQUIRED")
        self.assertNotIn("preview_name", selected)

    def test_preview_preserves_every_other_byte_and_uses_turkish_casing(self):
        raw = playlist()
        old = split_records(raw)[1][1]
        report = review(raw, expected_sha256=checksum(raw), position=2, uppercase=True)
        selected = report["selected"]
        self.assertEqual(selected["preview_name"], "İZMİR IŞIK")
        self.assertEqual(selected["record_sha256"], checksum(old))
        self.assertEqual(selected["preview_record_sha256"], checksum(old.replace(
            "izmir ışık".encode(), "İZMİR IŞIK".encode(), 1)))
        self.assertFalse(report["broadcast_language_verified"])
        self.assertFalse(report["playlist_changed"])
        self.assertEqual(turkish_upper("Dıs\u0327"), "DIŞ")

    def test_position_requires_current_base_and_is_never_global(self):
        raw = playlist()
        for kwargs in ({"position": 1}, {"expected_sha256": "stale", "position": 1},
                       {"expected_sha256": checksum(raw), "position": 4}, {"uppercase": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                review(raw, **kwargs)
