import unittest
from v2.owner_prefix_live import proposal, candidates
from v2.playlist_parts_manager import checksum

class TestOwnerPrefixLive(unittest.TestCase):
    def test_no_evidence_no_change(self):
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="YABANCI AR\xc5\x9e\xc4\xb0V\xc4\xb0",Other\nhttps://example.org/a.m3u8\n'
        result,auth,parts,manifest,receipt=proposal(raw,[],set())
        self.assertEqual(raw,result)
        self.assertEqual(receipt["selected"],0)
        self.assertFalse(receipt["physical_change"])
    def test_blocked_never_candidate(self):
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="YABANCI AR\xc5\x9e\xc4\xb0V\xc4\xb0",Other\nhttps://example.org/a.m3u8\n'
        self.assertEqual(list(candidates(raw,({}, {}, {}),{checksum(b"https://example.org/a.m3u8")})),[])

class TestDiagnosticRecovery(unittest.TestCase):
    def test_error_codes_do_not_leak_urls(self):
        from v2.owner_prefix_live import error_code
        from v2.shared_url_safe_probe import SafeFetchError
        self.assertEqual(error_code(TimeoutError("secret")), "TIMEOUT")
        self.assertEqual(error_code(SafeFetchError("PRIVATE_IP")), "PRIVATE_IP")
        self.assertEqual(error_code(ValueError("https://secret.invalid")), "VALIDATION_REJECTED")
    def test_transient_retry_not_policy_retry(self):
        from unittest.mock import Mock
        from v2.owner_prefix_live import retry_public_read
        from v2.shared_url_safe_probe import SafeFetchError
        read=Mock(side_effect=[TimeoutError(),b"ok"])
        self.assertEqual(retry_public_read(read,"x"),b"ok")
        self.assertEqual(read.call_count,2)
        read=Mock(side_effect=SafeFetchError("PRIVATE_IP"))
        with self.assertRaises(SafeFetchError):
            retry_public_read(read,"x")
        self.assertEqual(read.call_count,1)

if __name__=="__main__":
    unittest.main()
