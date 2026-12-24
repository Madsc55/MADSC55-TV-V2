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

    def test_bounded_provider_deferral_not_production(self):
        from v2.stage2_unified_runner import bounded_acceptance
        tasks={"B01":{"status":"OBSERVED","counts":{"sources_ok":33,"unique_candidate_urls_across_sources":10}},
               "B03":{"status":"INCOMPLETE","failure_reasons":{"HTTP_403":1}},
               "B05":{"status":"INCOMPLETE","rate_limited":True},
               "B06":{"status":"INCOMPLETE","failure_reasons":{"SIGN_IN_REQUIRED":1}},
               "B28":{"status":"INCOMPLETE"}}
        report={"tasks":tasks,"media_error":None,"fallback_evidence":{"webvtt_optional_for_media_observation":True}}
        result=bounded_acceptance(report,True)
        self.assertTrue(result["bounded_observation_accepted"])
        self.assertFalse(result["production_accepted"])
        self.assertFalse(bounded_acceptance(report,False)["bounded_observation_accepted"])
        tasks["B06"]["failure_reasons"]={"UNKNOWN":1}
        self.assertFalse(bounded_acceptance(report,True)["bounded_observation_accepted"])

    def test_identity_requires_distinct_branding_and_target_speech(self):
        from v2.stage2_unified_runner import broadcast_label_match,corroborated_identity
        self.assertTrue(broadcast_label_match("TRT Haber",{"TRT Haber"}))
        self.assertFalse(broadcast_label_match("Haber",{"Haber"}))
        self.assertFalse(broadcast_label_match("TRT Haber programı",{"TRT Haber"}))
        captures=[{"capture_status":"CAPTURED","sample_sha256":c*64,"ocr":{"catalogue_label_observed":True},
                   "asr":{"speech_detected":True,"detected_language":"tr","language_probability":0.95}} for c in ("a","b")]
        row={"url_sha256":"a"*64,"classification":"AV_60S_VERIFIED",
             "rounds":[{"started":i*180,"finished":i*180+60,"healthy_60s":True,
                        "evidence":[{"full_sample":True,"video":True,"audio":True}]} for i in range(3)],
             "local_captures":captures}
        cat=("TRTHaber.tr",{"TRT Haber"})
        self.assertTrue(corroborated_identity(row,cat)["identity_evidence_verified"])
        self.assertFalse(corroborated_identity(dict(row,local_captures=captures[:1]),cat))
        self.assertFalse(corroborated_identity(dict(row,rounds=[]),cat))
        for bad in (True,1.2,float("nan"),"0.95"):
            bad_captures=[dict(c,asr=dict(c["asr"],language_probability=bad)) for c in captures]
            self.assertFalse(corroborated_identity(dict(row,local_captures=bad_captures),cat))
        self.assertFalse(corroborated_identity(dict(row,local_captures=[
            dict(c,capture_status="INVALID_SAMPLE") for c in captures]),cat))
