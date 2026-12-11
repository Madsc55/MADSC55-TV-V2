import json
import unittest

from v2.active_audit_identity import review_identities
from v2.playlist_parts_manager import checksum
from v2.stage1_metadata_refresh import API
from v2.shared_url_safe_probe import SafeFetchError


class PublisherReviewTests(unittest.TestCase):
    def test_exact_target_only_with_publisher_corroboration(self):
        raw = b'#EXTM3U\n#EXTINF:-1 group-title="HABER",Test TV\nhttps://unit.example/news\n'
        record = raw.split(b'\n', 1)[1]
        site = "https://publisher.example/"
        report = {"playlist_sha256": checksum(raw), "results": [{"attempts": [],
                  "records": [{"position": 1, "record_sha256": checksum(record)}]}]}
        def read(url, *args):
            if url == site:
                return b'<title>Test TV</title><video src="https://unit.example/news"></video>'
            values = {
                "channels": [{"id": "test.tr", "name": "Test TV", "country": "TR", "website": site}],
                "streams": [{"channel": "test.tr", "url": "https://unit.example/news"}],
                "logos": [],
            }
            return json.dumps(values[url.removeprefix(API).removesuffix(".json")]).encode()
        row = review_identities(raw, report, read=read)["records"][0]
        self.assertEqual(row["status"], "PUBLISHER_LABEL_AND_STREAM_MATCH")
        self.assertFalse(row["published_logo_url_matches"])
        report["results"][0]["records"][0]["program_number"] = 42
        row = review_identities(raw, report, read=read)["records"][0]
        self.assertEqual(row["status"], "DIRECTORY_MATCH_UNVERIFIED")

    def test_directory_error_preserves_reason(self):
        def read(*args):
            raise SafeFetchError("DNS_UNVERIFIED")
        result = review_identities(b"", {"playlist_sha256": checksum(b"")}, read=read)
        self.assertEqual((result["status"], result["reason"]), ("DIRECTORY_UNAVAILABLE", "DNS_UNVERIFIED"))
