import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from youtube_discovery import QUERIES, query_region, search, verify_detailed

class WorldwideYouTubeDiscoveryTests(unittest.TestCase):
    def test_queries_cover_turkic_stations_and_turkish_diaspora(self):
        regions = {query_region(query) for query in QUERIES}
        self.assertEqual(regions, {"TR", "AZ", "CY-NORTH", "TM", "KZ", "UZ", "KG", "WORLD"})
        self.assertIn("Almanya Türkçe televizyon canlı yayın resmi", QUERIES)
        self.assertNotIn("official international news TV live stream", QUERIES)

    def test_radio_and_encrypted_results_are_excluded(self):
        entries = [{"id": "abcdefghijk", "title": title}
                   for title in ("TRT Radyo canlı", "Şifreli TV", "TRT Haber")]
        with patch("youtube_discovery.subprocess.run", return_value=SimpleNamespace(
                returncode=0, stdout=json.dumps({"entries": entries}), stderr="")):
            rows, error = search(QUERIES[0])
        self.assertIsNone(error)
        self.assertEqual([row["title"] for row in rows], ["TRT Haber"])

    def test_region_mapping_preserves_tr_az_and_world(self):
        self.assertEqual(query_region("Türkiye televizyon canlı yayın resmi"), "TR")
        self.assertEqual(query_region("Azərbaycan TV live yayım"), "AZ")
        self.assertEqual(query_region("African television live stream official"), "WORLD")

    def test_verified_live_requires_actual_metadata(self):
        item = {"url": "https://www.youtube.com/watch?v=abcdefghijk"}
        cases = [
            ({"is_live": True}, ("LIVE_METADATA_VERIFIED", None)),
            ({"live_status": "is_live"}, ("LIVE_METADATA_VERIFIED", None)),
            ({"live_status": "was_live"}, ("NOT_CURRENTLY_LIVE", None)),
            ({}, ("UNVERIFIED", "LIVE_STATUS_MISSING")),
        ]
        for metadata, expected in cases:
            with self.subTest(metadata=metadata):
                result = verify_detailed(item, runner=lambda *a, **kw:
                                         SimpleNamespace(returncode=0, stdout=json.dumps(metadata), stderr=""))
                self.assertEqual(result, expected)

    def test_metadata_restrictions_do_not_claim_offline_video(self):
        item = {"url": "https://www.youtube.com/watch?v=abcdefghijk"}
        cases = [
            ("HTTP Error 429: too many requests", "UPSTREAM_RATE_LIMITED"),
            ("HTTP Error 403: Forbidden", "UPSTREAM_ACCESS_DENIED"),
            ("Sign in to confirm you're not a bot", "SIGN_IN_REQUIRED"),
            ("Video unavailable", "VIDEO_UNAVAILABLE"),
            ("Extractor error", "YTDLP_METADATA_FAILED"),
        ]
        for stderr, reason in cases:
            with self.subTest(stderr=stderr):
                status = verify_detailed(item, runner=lambda *a, **kw:
                                         SimpleNamespace(returncode=1, stdout="", stderr=stderr))
                self.assertEqual(status, ("UNVERIFIED", reason))
        self.assertEqual(verify_detailed(item, runner=lambda *a, **kw:
                         SimpleNamespace(returncode=0, stdout="[]", stderr="")),
                         ("UNVERIFIED", "INVALID_METADATA"))

    def test_invalid_or_mismatched_video_identity_fails_closed(self):
        def never_run(*args, **kwargs):
            self.fail("Invalid identity must not reach network runner")
        for item in ({"url": "https://evil.example/watch?v=abcdefghijk"},
                     {"url": "https://www.youtube.com/watch?v=abcdefghijk&other=1"},
                     {"url": "https://www.youtube.com/watch?v=abcdefghijk", "video_id": "ABCDEFGHIJK"}):
            self.assertEqual(verify_detailed(item, runner=never_run),
                             ("UNVERIFIED", "INVALID_VIDEO_IDENTITY"))
        item = {"url": "https://www.youtube.com/watch?v=abcdefghijk"}
        for meta, reason in (
            ({"id": "ABCDEFGHIJK", "is_live": True}, "VIDEO_IDENTITY_MISMATCH"),
            ({"is_live": True, "live_status": "was_live"}, "CONFLICTING_LIVE_METADATA"),
            ({"is_live": False, "live_status": "is_live"}, "CONFLICTING_LIVE_METADATA"),
        ):
            self.assertEqual(verify_detailed(item, runner=lambda *a, **kw:
                             SimpleNamespace(returncode=0, stdout=json.dumps(meta), stderr="")),
                             ("UNVERIFIED", reason))

    def test_search_results_carry_region_tag(self):
        payload = {"entries": [{"id": "abcdefghijk", "title": "Live News",
                                "channel": "World News"}]}
        with patch("youtube_discovery.subprocess.run",
                   return_value=SimpleNamespace(returncode=0, stdout=json.dumps(payload), stderr="")):
            rows, error = search("official international news TV live stream")
        self.assertIsNone(error)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["region"], "WORLD")
        self.assertEqual(rows[0]["status"], "DISCOVERED_NOT_LIVE_VERIFIED")

if __name__ == "__main__":
    unittest.main()
