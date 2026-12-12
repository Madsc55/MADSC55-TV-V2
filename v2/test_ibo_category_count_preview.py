import hashlib
import unittest

from v2.ibo_category_count_preview import preview


def playlist(*labels):
    return ("#EXTM3U\n" + "".join(
        f'#EXTINF:-1 group-title="{label}",Channel {idx}\nhttps://example.test/{idx}\n'
        for idx, label in enumerate(labels, 1))).encode()


def check(raw):
    return preview(raw, hashlib.sha256(raw).hexdigest())


class CategoryCountPreviewTests(unittest.TestCase):
    def test_scoped_preview_never_changes_bytes(self):
        raw = playlist("🌍 BELGESEL (12)", "🌍 BELGESEL (12)",
                       "YABANCI ARŞİVİ (500)", "YEDEKLER (10)", "HABER (1)")
        result = check(raw)
        self.assertEqual(result["candidates"], [
            {"category": "🌍 BELGESEL", "current_label": "🌍 BELGESEL (12)",
             "proposed_label": "🌍 BELGESEL (2)", "declared": 12, "file_records": 2}])
        self.assertEqual(len(result["blocked"]), 2)
        self.assertFalse(result["playlist_modified"])
        self.assertFalse(result["publication_authorized"])
        self.assertFalse(result["device_verified"])

    def test_mixed_labels_never_get_an_automatic_correction(self):
        result = check(playlist("HABER (4)", "HABER (5)"))
        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["blocked"], [
            {"category": "HABER", "reason": "AMBIGUOUS_CATEGORY_LABEL"}])

    def test_stale_digest_and_unparseable_records_rejected(self):
        raw = playlist("HABER (4)")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            preview(raw, "0" * 64)
        with self.assertRaisesRegex(ValueError, "malformed"):
            check(raw.replace(b"https://example.test/1", b"not a URL"))
