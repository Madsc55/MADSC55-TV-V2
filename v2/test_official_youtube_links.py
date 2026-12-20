import hashlib
import unittest
from unittest.mock import patch, MagicMock

from official_youtube_links import PUBLISHERS, channel_url, inspect, read_page


class OfficialYouTubeLinkTests(unittest.TestCase):
    def test_only_exact_channel_identity_is_confirmed(self):
        row = PUBLISHERS[0]
        body = b'<a href="https://youtube.com/@TRTHABER/streams?ref=site">Official</a>'
        result = inspect(row, read=lambda _: ("text/html", "utf-8", body))
        self.assertEqual(result["status"], "PUBLISHER_LINK_CONFIRMED")
        self.assertEqual(result["body_sha256"], hashlib.sha256(body).hexdigest())
        for href in ("https://youtube.com.evil.example/@trthaber",
                     "https://youtube.com/@trthaber_other",
                     "https://youtube.com/watch?v=abcdefghijk",
                     "https://youtube.com/@trthaber/evil"):
            result = inspect(row, read=lambda _: ("text/html", "utf-8", ('<a href="' + href + '">x</a>').encode()))
            self.assertEqual(result["status"], "EXPECTED_LINK_NOT_FOUND")

    def test_partial_response_cannot_confirm_link(self):
        body = b'<a href="https://youtube.com/@trthaber">Official</a>'
        response = MagicMock()
        response.status = 200
        response.read.return_value = body
        for headers in ({"Content-Length": str(len(body) + 10)},
                        {"Content-Length": "broken"},
                        {"Content-Encoding": "gzip"}):
            response.headers = headers
            opener = MagicMock()
            opener.open.return_value.__enter__.return_value = response
            with patch("official_youtube_links.urllib.request.build_opener", return_value=opener):
                self.assertEqual(inspect(PUBLISHERS[0])["status"], "READ_ERROR")

    def test_channel_id_case_preserved(self):
        expected = PUBLISHERS[5][2]
        self.assertEqual(channel_url(expected + "/live"), expected)
        self.assertIsNone(channel_url(expected + "/unrecognized"))


if __name__ == "__main__":
    unittest.main()
