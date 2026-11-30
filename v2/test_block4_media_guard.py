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
