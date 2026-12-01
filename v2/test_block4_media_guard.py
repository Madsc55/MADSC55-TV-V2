import unittest
from unittest.mock import patch,Mock
from v2.block4_media_guard import child_url,decode_bytes,fetch_children

class MediaGuardTests(unittest.TestCase):
    def test_private_and_non_http(self):
        for ref in ("http://127.0.0.1/a","http://169.254.169.254/a","http://[::1]/a","file:///etc/passwd"):
            with self.assertRaises(Exception): child_url("https://example.com/a",ref)
    def test_prevalidate_all_children(self):
        fetch=Mock()
        with patch("v2.block4_media_guard.vetted_target",side_effect=[None,ValueError("private")]):
            with self.assertRaises(ValueError): fetch_children("https://example.com/a",["x","y"],fetch)
        fetch.assert_not_called()
    def test_decoder_pipe_only(self):
        runner=Mock()
        decode_bytes(b"fixture","mpegts",runner=runner)
        args=runner.call_args.args[0]
        self.assertEqual(args[args.index("-protocol_whitelist")+1],"pipe")
        self.assertEqual(runner.call_args.kwargs["input"],b"fixture")
        with self.assertRaises(ValueError): decode_bytes(b"fixture","hls",runner=runner)

    def test_shared_dns_rejects_non_unicast(self):
        from v2.shared_url_safe_probe import vetted_target, SafeFetchError
        import socket
        for address in ("224.0.0.1","ff02::1","::ffff:127.0.0.1","10.0.0.2","169.254.169.254"):
            family=socket.AF_INET6 if ":" in address else socket.AF_INET
            with patch("v2.shared_url_safe_probe.socket.getaddrinfo",return_value=[(family,socket.SOCK_STREAM,6,"",(address,443))]):
                with self.assertRaises(SafeFetchError):
                    vetted_target("https://example.com/live")
