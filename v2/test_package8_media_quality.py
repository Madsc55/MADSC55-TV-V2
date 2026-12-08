import unittest
from unittest.mock import patch
from v2.package8_media_quality import assess, relay_readiness, review_stream

class PackageEightTests(unittest.TestCase):
    def test_incomplete_is_never_archive(self):
        row={"url_sha256":"a"*64,"rounds":[]}
        self.assertEqual(assess(row,[],None,historical_playable=False)["status"],"REVIEW_REQUIRED")
        self.assertFalse(assess(row,[],None,historical_playable=False)["archive_eligible"])
        row["rounds"] = [{"evidence": []}] * 3
        self.assertEqual(assess(row,[],None,historical_playable=False)["status"],"REVIEW_REQUIRED")
        self.assertFalse(assess(row,[],None,historical_playable=False)["archive_eligible"])

    def test_hard_failure_requires_three_independent_rounds_and_no_history(self):
        rounds=[dict(started=i*121,finished=i*121+1,evidence=[{"status":"ORIGINAL_HTTP_404","video":False,"audio":False}]) for i in range(3)]
        row={"url_sha256":"a"*64,"rounds":rounds}
        self.assertTrue(assess(row,[],None,historical_playable=False)["archive_eligible"])
        self.assertFalse(assess(row,[],None,historical_playable=True)["archive_eligible"])
        rounds[1]["evidence"][0]["status"]="TIMEOUT"
        self.assertFalse(assess(row,[],None,historical_playable=False)["archive_eligible"])

    def test_stable_requires_distinct_samples_and_actual_raster(self):
        e=dict(status="MEDIA_60S",full_sample=True,video=True,audio=True,decoder_returncode=0,quality_flags=[],video_seconds=60,audio_seconds=60)
        row=dict(url_sha256="a"*64,country="TR",rounds=[dict(started=i*181,finished=i*181+60,healthy_60s=True,startup_seconds=2,evidence=[e]) for i in range(3)])
        captures=[dict(capture_status="CAPTURED",sample_sha256=str(i)*64,asr=dict(speech_detected=True,language_probability=.9,detected_language="tr"),measurements=dict(width=1920,height=1080,fps=25,video_bitrate=3000000)) for i in range(3)]
        with patch("v2.package8_media_quality.corroborated_identity",return_value=dict(identity_evidence_verified=True,observed_channel_id="Test.tr")):
            self.assertEqual(assess(row,captures,None,historical_playable=False)["quality_label"],"1080P FHD")
            captures[0]["measurements"]["fps"]=0
            self.assertEqual(assess(row,captures,None,historical_playable=False)["status"],"REVIEW_REQUIRED")

    def test_unreviewed_target_never_probed(self):
        with patch("v2.package8_media_quality.clear_hls_tree") as clear:
            with self.assertRaises(ValueError):
                review_stream({"url":"https://example.invalid/a","country":"US"},None,None,None,set(),set())
            clear.assert_not_called()

    def test_youtube_link_is_not_relay_rights(self):
        self.assertEqual(relay_readiness(dict(country="TR",publisher_link_confirmed=True,youtube_channel_page="https://www.youtube.com/@example"),now=1)["status"],"BLOCKED")
