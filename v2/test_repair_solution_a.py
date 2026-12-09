import unittest
from v2.repair_solution_a import url_proposal,redirect_proposal,terminal_classification,approved_headers,verify_replacement
from v2.repair_clear_formats import hls_fragments
from v2.playlist_parts_manager import checksum

class RepairSolutionTests(unittest.TestCase):
    def test_syntax(self):
        self.assertEqual(url_proposal(" https://https://example.invalid/a b "),"https://example.invalid/a%20b")
        for value in ("https://user:pass@example.invalid/a","https://example.invalid/a%0a","https://example.invalid/a?token=a b","https://http://example.invalid/a","https://example.invalid/a#x"):
            with self.assertRaises(ValueError):
                url_proposal(value)
    def test_redirect(self):
        self.assertEqual(redirect_proposal("https://example.invalid/a","/b",blocked=set(),vet=lambda u:None),"https://example.invalid/b")
        with self.assertRaises(ValueError):
            redirect_proposal("https://example.invalid/a","https://other.invalid/b",blocked=set(),vet=lambda u:None)
    def test_stops(self):
        self.assertEqual(terminal_classification(["HTTP_401"]*2),"UNAUTHORIZED_STOP")
        self.assertEqual(terminal_classification(["HTTP_404"]*2),"NOT_FOUND_STOP")
        self.assertEqual(terminal_classification(["DNS_UNVERIFIED"]*2),"DNS_UNRESOLVED_STOP")
        self.assertEqual(terminal_classification(["HTTP_404","FETCH_FAILED"]),"UNVERIFIED")
    def test_headers(self):
        self.assertEqual(approved_headers("https://example.invalid/a","https://example.invalid",verified=True)["Origin"],"https://example.invalid")
        with self.assertRaises(ValueError):
            approved_headers("https://example.invalid/a","https://other.invalid",verified=True)
        with self.assertRaises(ValueError):
            approved_headers("https://example.invalid/a","https://example.invalid",verified=False)
    def test_identity(self):
        u="https://example.invalid/a"
        h=checksum(u.encode())
        e=dict(origin="TR",url_sha256=h,observed_name="Fixture TV",publisher_channel_id="id",observed_stream_channel_id="id",independent_publisher_verified=True,decoded_video=True,decoded_audio=True,multiprogram=False,encryption_status="CLEAR",encryption_evidence_verified=True,encryption_url_sha256=h)
        self.assertFalse(verify_replacement("FIXTURE TV","id",u,e,blocked=set(),trusted_receipt=lambda e:True)["publication_authorized"])
        for patch in (dict(multiprogram=True),dict(observed_stream_channel_id="other"),dict(decoded_audio=False)):
            with self.assertRaises(ValueError):
                verify_replacement("FIXTURE TV","id",u,dict(e,**patch),blocked=set(),trusted_receipt=lambda e:True)
    def test_fmp4(self):
        raw=b'#EXTM3U\n#EXT-X-MAP:URI="init.mp4"\n#EXTINF:3,\nseg.m4s\n'
        self.assertEqual(hls_fragments(raw,"https://example.invalid/live",set()),["https://example.invalid/init.mp4","https://example.invalid/seg.m4s"])
        with self.assertRaises(ValueError):
            hls_fragments(raw.replace(b"#EXTINF",b'#EXT-X-KEY:METHOD=AES-128,URI="key"\n#EXTINF'),"https://example.invalid/live",set())
