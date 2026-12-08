"""Offline regression tests for stream URL equivalence."""
import unittest
from v2.shared_url_identity import normalized_url


class PackageOneURLProtection(unittest.TestCase):
    def test_equivalent_urls(self):
        self.assertEqual(normalized_url("https://EXAMPLE.com.:443/live#x"),
                         normalized_url("https://example.com/live"))
        self.assertEqual(normalized_url("http://example.com:80"),
                         normalized_url("http://example.com/"))

    def test_distinct_stream_selectors(self):
        base = "https://example.com/live"
        for other in (base + "?program=2", base + "?token=abc",
                      "https://example.com:8443/live", base + "/"):
            self.assertNotEqual(normalized_url(base), normalized_url(other))

    def test_invalid_authority(self):
        for url in ("https://user@example.com/live", "https://example.com:0/live",
                    "https://example.com:bad/live"):
            self.assertIsNone(normalized_url(url))


if __name__ == "__main__":
    unittest.main()
