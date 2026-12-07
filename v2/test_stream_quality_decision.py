import unittest
from email.message import Message
from urllib.error import HTTPError
from v2.discovery_provider_requests import retry_delay
from v2.stream_quality_decision import decide


class PackageOneTests(unittest.TestCase):
    def row(self, digest, **kwargs):
        return dict(dict(channel_id="TRT 1", observed_channel_id="TRT 1",
                         identity_evidence_verified=True, decoded_video=True,
                         decoded_audio=True, height=1080, width=1920,
                         video_bitrate=4000000, url_sha256=digest * 64), **kwargs)

    def test_rank_and_identity(self):
        rows = [self.row("a"), self.row("b", video_bitrate=5000000),
                self.row("c", height=720, video_bitrate=9000000),
                self.row("d", observed_channel_id="TRT 2", height=2160),
                self.row("e", identity_evidence_verified=False),
                self.row("f", decoded_audio=False)]
        out = decide(rows)["decisions"]
        self.assertEqual([x["url_sha256"] for x in out if x["selected"]], ["b"*64])
        self.assertEqual(out[3]["status"], "IDENTITY_MISMATCH")
        self.assertEqual(out[4]["status"], "IDENTITY_REVIEW_REQUIRED")
        self.assertEqual(out[5]["status"], "INSUFFICIENT_MEASUREMENTS")

    def test_startup_tie_break(self):
        rows=[self.row("a",startup_seconds=4),self.row("b",startup_seconds=1),self.row("c",startup_seconds=0.1,identity_evidence_verified=False)]
        self.assertEqual([x["url_sha256"] for x in decide(rows)["decisions"] if x["selected"]],["b"*64])

    def test_resolution_labels_require_reviewed_identity_and_measured_raster(self):
        rows = [
            self.row("a", width=3840, height=2160),
            self.row("b", width=2560, height=1440),
            self.row("c", width=1280, height=720),
            self.row("d", width=720, height=576),
            self.row("e", width=854, height=480),
            self.row("f", width=640, height=360, name="TRT 1 4K UHD"),
            self.row("1", width=1920, height=1080, identity_evidence_verified=False),
            self.row("2", width=1920, height=1080, decoded_audio=False),
            self.row("3", width=1920, height=1080, observed_channel_id="TRT 2"),
            self.row("4", width="1920", height=1080),
            self.row("5"),
        ]
        self.assertEqual([x["resolution_label"] for x in decide(rows)["decisions"]],
                         ["4K UHD", "1440P QHD", "720P HD", "576P SD", "480P SD",
                          None, None, None, None, None, "1080P FHD"])

    def test_throttle(self):
        for host in ("gitlab.com", "codeberg.org"):
            headers = Message()
            headers["Retry-After"] = "0"
            exc = HTTPError("https://" + host, 429, "Too Many Requests", headers, None)
            self.assertEqual(retry_delay(exc, 1), 30)
            self.assertEqual(retry_delay(exc, 2), 60)
            headers.replace_header("Retry-After", "600")
            self.assertIsNone(retry_delay(exc, 1))


if __name__ == "__main__":
    unittest.main()
