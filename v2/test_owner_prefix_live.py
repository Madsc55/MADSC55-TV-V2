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

class TestClearMaster(unittest.TestCase):
    def test_clear_variant_and_encrypted_variant(self):
        from v2.owner_prefix_live import clear_hls_tree, SafeFetchError
        from unittest.mock import Mock
        root="https://example.org/master.m3u8"
        child="https://example.org/variant.m3u8"
        master=b"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1000000\nvariant.m3u8\n"
        media=b"#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXTINF:6,\nsegment.ts\n"
        read=Mock(side_effect=lambda u: ({root:master,child:media}[u],u))
        self.assertTrue(clear_hls_tree(root,read))
        self.assertEqual(read.call_count,2)
        encrypted=b'#EXTM3U\n#EXT-X-KEY:METHOD=AES-128,URI="key"\n#EXTINF:6,\nsegment.ts\n'
        read=Mock(side_effect=lambda u: ({root:master,child:encrypted}[u],u))
        with self.assertRaisesRegex(SafeFetchError,"ENCRYPTED_HLS_UNSUPPORTED"):
            clear_hls_tree(root,read)
        self.assertEqual(read.call_count,2)

class TestOwnerMediaCompatibility(unittest.TestCase):
    def test_relative_root_and_parent_segments(self):
        from v2.owner_prefix_live import parse_owner_clear_media
        base="https://example.org/live/channel/index.m3u8"
        media=b"#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXTINF:6,\n../seg1.ts\n#EXT-X-DISCONTINUITY\n#EXTINF:6,\n/live/seg2?token=x\n"
        self.assertEqual(parse_owner_clear_media(media,base),(
            "https://example.org/live/seg1.ts","https://example.org/live/seg2?token=x"))
    def test_encryption_and_cross_origin_remain_rejected(self):
        from v2.owner_prefix_live import parse_owner_clear_media, SafeFetchError
        base="https://example.org/live/index.m3u8"
        for media in (
            b'#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXT-X-KEY:METHOD=AES-128,URI="key"\n#EXTINF:6,\nseg.ts\n',
            b"#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXTINF:6,\n//other.example/seg.ts\n",
            b"#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXTINF:6,\nhttp://example.org/seg.ts\n",
        ):
            with self.assertRaises(SafeFetchError):
                parse_owner_clear_media(media,base)

if __name__=="__main__":
    unittest.main()
