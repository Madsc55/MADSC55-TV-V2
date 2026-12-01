import unittest
from v2.stage2_unified_runner import fallback_evidence

class ProviderResilienceTests(unittest.TestCase):
    def test_optional_subtitle_needs_same_verified_stream(self):
        row={"url_sha256":"a"*64,"classification":"AV_60S_VERIFIED",
             "rounds":[{"started":i*180,"finished":i*180+60,"healthy_60s":True,
                        "evidence":[{"full_sample":True,"video":True,"audio":True}]} for i in range(3)],
             "publisher_identity":{"publisher_url_confirmed":True},
             "local_captures":[{"asr":{"speech_detected":True},"ocr":{"observations":["fixture"]}}]}
        tasks={"B28":{"observations":0},"B03":{"status":"INCOMPLETE"}}
        result=fallback_evidence([row],tasks)
        self.assertEqual(result["official_direct_av_observed"],1)
        self.assertTrue(result["webvtt_optional_for_media_observation"])
        self.assertFalse(result["production_accepted"])
        self.assertEqual(tasks["B03"]["status"],"INCOMPLETE")
        self.assertFalse(fallback_evidence([dict(row,rounds=[])],tasks)["webvtt_optional_for_media_observation"])
        self.assertFalse(fallback_evidence([dict(row,local_captures=[{"asr":{"speech_detected":True}}])],tasks)["webvtt_optional_for_media_observation"])
        self.assertFalse(fallback_evidence([row],{"B28":{"observations":1}})["webvtt_optional_for_media_observation"])
