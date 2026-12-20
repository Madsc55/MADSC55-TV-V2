import unittest
from unittest.mock import Mock, call, patch

from v2.publisher_connection_check import fixed_proxy_headers, observe


class PublisherConnectionCheckTests(unittest.TestCase):
    def test_same_publisher_redirect_remains_metadata_only(self):
        headers = Mock(side_effect=[
            (302, "", "https://example.org/about"),
            (200, "text/html", None),
        ])
        result = observe(["https://www.example.org/start"], headers)
        self.assertEqual(headers.call_args_list, [
            call("https://www.example.org/start"), call("https://example.org/about"),
        ])
        self.assertEqual(result["results"][0]["status"], "PUBLISHER_HTML_REACHABLE")
        self.assertFalse(result["page_bodies_read"])
        self.assertFalse(result["channel_search_ran"])

    def test_redirect_to_other_host_or_media_is_never_requested(self):
        for location, status in (
            ("https://other.example/about", "PUBLISHER_CROSS_HOST_REDIRECT"),
            ("/channel.%6D3u8", "UNSAFE_PUBLISHER_REDIRECT"),
        ):
            with self.subTest(location=location):
                headers = Mock(return_value=(302, "", location))
                result = observe(["https://example.org/start"], headers)
                headers.assert_called_once_with("https://example.org/start")
                self.assertEqual(result["results"][0]["status"], status)

    def test_error_types_are_preserved_and_do_not_abort_other_pages(self):
        import socket
        import http.client
        from urllib.error import HTTPError, URLError
        from v2.shared_url_safe_probe import SafeFetchError
        for error,status in ((SafeFetchError("DNS_UNVERIFIED"),"DNS_UNVERIFIED"),
                             (URLError(socket.gaierror()),"DNS_UNVERIFIED"),
                             (URLError(TimeoutError()),"PUBLISHER_TIMEOUT"),
                             (HTTPError("https://example.org/",403,"denied",{},None),"HTTP_403"),
                             (http.client.IncompleteRead(b"partial"),"PUBLISHER_TRANSPORT_FAILED")):
            headers=Mock(side_effect=error)
            report=observe(["https://example.org/","https://other.example/"],headers)
            self.assertEqual([r["status"] for r in report["results"]],[status,status])
            self.assertEqual(headers.call_count,2)
            self.assertFalse(report["stream_requested"])

    def test_invalid_roster_never_runs_any_request(self):
        headers = Mock()
        with self.assertRaisesRegex(ValueError, "UNSAFE_PUBLISHER_PAGE"):
            observe(["https://example.org/", "http://example.org/"], headers)
        headers.assert_not_called()


    def test_proxy_rejects_unregistered_paths_before_network(self):
        with patch("v2.publisher_connection_check.build_opener") as opener:
            with self.assertRaisesRegex(ValueError, "UNREGISTERED_PROXY_PUBLISHER_PAGE"):
                fixed_proxy_headers("https://www.atv.com.tr/watch")
            opener.assert_not_called()
