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



class PackageTwoDecisionTests(unittest.TestCase):
    def row(self, digest, **overrides):
        row = dict(channel_id="TRT 1", observed_channel_id="TRT 1",
                   identity_evidence_verified=True, decoded_video=True,
                   decoded_audio=True, height=1080, width=1920,
                   video_bitrate=4000000, fps=25, url_sha256=digest * 64,
                   target_scope_verified=True, quality_flags=[],
                   two_distinct_full_quality_samples_verified=True,
                   bitrate_method="video_packet_bytes_per_observed_second",
                   turkish_audio_verified=True, turkish_subtitle_status="ABSENT_VERIFIED",
                   publisher_logo_match_verified=True)
        row.update(overrides)
        return row

    def test_defects_excluded_and_resolution_bitrate_fps_ranked(self):
        from v2.stream_quality_decision import decide_package2
        rows = [self.row("a", fps=50), self.row("b", fps=25),
                self.row("c", width=1280, height=720, video_bitrate=9000000),
                self.row("d", width=720, height=576),
                self.row("e", quality_flags=["BLACK_INTERVAL"]),
                self.row("f", quality_flags=["FREEZE_INTERVAL"]),
                self.row("1", quality_flags=["SILENCE_INTERVAL"]),
                self.row("2", video_bitrate=5000000, fps=25)]
        result = decide_package2(rows)
        self.assertEqual([x["url_sha256"] for x in result["decisions"] if x["selected"]], ["2"*64])
        self.assertEqual([x["status"] for x in result["decisions"][4:7]], ["DEFECT_OBSERVED"]*3)
        self.assertFalse(result["publication_authorized"])
        self.assertFalse(result["playlist_modified"])
        self.assertEqual([x["url_sha256"] for x in decide_package2(rows[:2])["decisions"] if x["selected"]], ["a"*64])

    def test_missing_evidence_never_selected(self):
        from v2.stream_quality_decision import decide_package2
        rows = [self.row("a", quality_flags=None), self.row("b", fps=0.02),
                self.row("c", turkish_audio_verified=False),
                self.row("d", turkish_subtitle_status="UNVERIFIED"),
                self.row("e", publisher_logo_match_verified=False),
                self.row("f", observed_channel_id="TRT 2"),
                self.row("1", target_scope_verified=False),
                self.row("2", two_distinct_full_quality_samples_verified=False)]
        self.assertFalse(any(x["selected"] for x in decide_package2(rows)["decisions"]))


    def test_exact_identity_not_display_name_normalization(self):
        from v2.stream_quality_decision import decide_package2
        rows = [self.row("a", channel_id="TRT-1", observed_channel_id="TRT 1"),
                self.row("b", channel_id="TRT-1", observed_channel_id="TRT-1"),
                self.row("c", channel_id="TRT 1", observed_channel_id="TRT 1")]
        out = decide_package2(rows)["decisions"]
        self.assertEqual(out[0]["status"], "IDENTITY_MISMATCH")
        self.assertIsNone(out[0]["resolution_label"])
        self.assertEqual([x["url_sha256"] for x in out if x["selected"]], ["b"*64, "c"*64])

    def test_shared_url_and_program_entries_are_not_alternatives(self):
        from v2.stream_quality_decision import decide_package2
        rows = [self.row("a"),
                self.row("a", channel_id="TRT 2", observed_channel_id="TRT 2"),
                self.row("b", program_number=5),
                self.row("c", multiprogram=True),
                self.row("d")]
        out = decide_package2(rows)["decisions"]
        self.assertEqual([x["status"] for x in out[:4]],
                         ["URL_IDENTITY_REVIEW_REQUIRED"]*2 + ["PROGRAM_OUT_OF_SCOPE"]*2)
        self.assertEqual([x["url_sha256"] for x in out if x["selected"]], ["d"*64])


if __name__ == "__main__":
    unittest.main()


class QualityIdentityPlanTests(unittest.TestCase):
    def row(self,digest,**overrides):
        row=PackageTwoDecisionTests().row(digest)
        row.update(quality_samples=[dict(sample_sha256=c*64,observed_seconds=10,black_seconds=0,freeze_seconds=0,silence_seconds=0) for c in ("1","2")],
                   decoded_speech_language="tr",speech_language_evidence_verified=True,
                   publisher_identity_verified=True,publisher_channel_name="dizi tv",
                   publisher_logo_url="https://example.invalid/logo.png",publisher_logo_sha256="3"*64)
        row.update(overrides)
        return row
    def test_quality_rank_and_metadata(self):
        from v2.stream_quality_decision import quality_identity_plan
        result=quality_identity_plan([self.row("a",fps=50),self.row("b",fps=25,video_bitrate=9000000)])
        self.assertEqual([x["url_sha256"] for x in result["decisions"] if x["selected"]],["a"*64])
        self.assertEqual(result["decisions"][0]["display_name_proposal"],"DİZİ TV 1080P FHD")
        self.assertEqual(result["deleted"],0)
        self.assertFalse(result["publication_authorized"])
    def test_defects_and_missing_proof(self):
        from v2.stream_quality_decision import quality_identity_plan
        defect=self.row("a")
        defect["quality_samples"][0]["black_seconds"]=3
        result=quality_identity_plan([defect,self.row("b",decoded_speech_language="en"),self.row("c",publisher_identity_verified=False),self.row("d",quality_samples=[])])
        self.assertFalse(any(x["selected"] for x in result["decisions"]))
        self.assertEqual(result["decisions"][0]["status"],"DEFECT_OBSERVED")
