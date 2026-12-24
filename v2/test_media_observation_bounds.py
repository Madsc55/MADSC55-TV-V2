"""Offline boundary regressions: decoder logs and evidence only, no media IO."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from v2.safe_dash_review import decode_track
from v2.yedekler_quality_review import av_timestamp_evidence, decoded_pts, quality
from v2.package8_media_quality import language_observations


class MediaObservationBounds(unittest.TestCase):
    def test_independent_durations_do_not_prove_shared_timing(self):
        pts=[i/10 for i in range(201)]
        aligned=av_timestamp_evidence(pts,[i+.05 for i in pts],20)
        self.assertEqual(aligned["status"],"AV_TIMESTAMP_ALIGNED")
        self.assertFalse(aligned["lip_sync_verified"])
        self.assertEqual(av_timestamp_evidence(pts,[i+3 for i in pts],20)["status"],
                         "AV_TIMESTAMP_MISMATCH")
        short=[i/10 for i in range(197)]
        self.assertEqual(av_timestamp_evidence(short,[i+.9 for i in short],20)["status"],
                         "AV_TIMESTAMP_MISMATCH")
        for bad in ([],[0,float("nan"),20],list(reversed(pts)),[0,.1,20]):
            self.assertEqual(av_timestamp_evidence(pts,bad,20)["status"],"AV_TIMESTAMP_UNVERIFIED")

    def test_quality_exposes_mismatch_and_measured_frame_rate(self):
        def report(offset):
            logs="\n".join([f"Parsed_showinfo_1 pts_time:{i/10}" for i in range(201)]
                +[f"Parsed_ashowinfo_2 pts_time:{i/10+offset}" for i in range(201)])
            with patch("v2.yedekler_quality_review.subprocess.run",
                       return_value=SimpleNamespace(returncode=0,stderr=logs.encode())):
                return quality(b"decoder-log-fixture","mpegts","ffmpeg")
        good=report(.05)
        self.assertTrue(good["full_sample"])
        self.assertEqual(good["quality_flags"],[])
        self.assertEqual(good["observed_video_fps"],10)
        self.assertEqual(good["observed_fps_method"],"decoded_frame_pts_span")
        bad=report(3)
        self.assertTrue(bad["full_sample"])
        self.assertIn("AV_TIMESTAMP_MISMATCH",bad["quality_flags"])
        for token in ("nan","N/A","inf"):
            _,_,continuous=decoded_pts(f"Parsed_showinfo pts_time:0\nParsed_showinfo pts_time:{token}\nParsed_showinfo pts_time:0.1","Parsed_showinfo")
            self.assertFalse(continuous)

    def test_dash_sparse_disordered_and_invalid_timestamps(self):
        for kind,tag in (("video","showinfo"),("audio","ashowinfo")):
            def run(values,code=0):
                stderr="\n".join(f"[Parsed_{tag}_0] pts_time:{v}" for v in values).encode()
                return decode_track(b"decoder-log-fixture",kind,seconds=2,
                    runner=lambda *a,**kw:SimpleNamespace(returncode=code,stderr=stderr))
            good=[i/10 for i in range(21)]
            self.assertTrue(run(good)["full_sample"])
            self.assertTrue(run(good)["contiguous_timestamps"])
            for bad in ([0,2],[0,.1,2],[0,.2,.1]+good[3:],
                        [0,.1,"nan",2],[0,.1,"N/A",2],[-1e308,1e308]):
                self.assertFalse(run(bad)["full_sample"],bad)
            self.assertFalse(run(good,1)["full_sample"])

    def test_local_decoded_cue_counts_do_not_claim_language_or_rights(self):
        c={"capture_status":"CAPTURED","sample_sha256":"a"*64,
           "webvtt_tracks":[{"status":"DECODED_CUES","cue_count":2,
                             "turkish_text_hint":True,"tag_and_text_turkish_hint":False},
                            {"status":"DECODED_CUES","cue_count":0},
                            {"status":"SUBTITLE_UNAVAILABLE"},
                            {"status":"DECODED_CUES","cue_count":True,"turkish_text_hint":True}]}
        result=language_observations([c,c,dict(c,sample_sha256="bad")])
        self.assertEqual(result["decoded_subtitle_track_observations"],2)
        self.assertEqual(result["decoded_subtitle_cue_count"],2)
        self.assertEqual(result["decoded_subtitle_cue_samples"],1)
        self.assertEqual(result["turkish_decoded_subtitle_text_hint_samples"],1)
        self.assertEqual(result["turkish_subtitle_cue_hint_samples"],0)
        self.assertFalse(result["turkish_speech_observed"])
        self.assertFalse(result["turkish_subtitle_language_verified"])
        self.assertFalse(result["publication_authorized"])


if __name__=="__main__":
    unittest.main()
