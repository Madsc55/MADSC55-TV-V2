import copy
import unittest
from v2 import owner_tvnet_identity_acceptance as m
from v2.playlist_parts_manager import ROOT, PLAYLIST
from v2.shared_url_identity import url_hashes

class TVNETIdentityTests(unittest.TestCase):
    def address(self):
        return m.current_targets(PLAYLIST.read_bytes(), (ROOT / m.SIGNED).read_bytes(), (m.TARGET,))[m.TARGET[2]][0]

    def test_pinned_working_record_and_exact_publisher(self):
        address = self.address()
        page = ('<title>Canlı Yayın - TVNET</title><video><source src="' + address + '"></video>').encode()
        self.assertTrue(m.exact_publisher(address, lambda *_: page, set())["publisher_url_confirmed"])
        with self.assertRaises(ValueError):
            m.exact_publisher(address + "fake", lambda *_: self.fail("unexpected request"), set())
        self.assertFalse(m.exact_publisher(address, lambda *_: ('<title>TVNET</title><p>' + address + '</p>').encode(), set())["publisher_url_confirmed"])
        self.assertEqual(m.exact_publisher(address, lambda *_: self.fail("blocked network"), url_hashes(address))["status"], "AUTHENTICATED_EXCLUSION_BLOCKED")

    def sample(self, digest, frame):
        return [{"video":True,"audio":True,"full_sample":True,"contiguous_timestamps":True,
                 "quality_flags":[],"av_timestamp_evidence":{"status":"AV_TIMESTAMP_ALIGNED"},
                 "language_review":{"capture_status":"CAPTURED","single_av_program":True,"sample_sha256":digest*64,
                 "program_sha256":"a"*64,"asr":{"speech_detected":True,"detected_language":"tr","language_probability":.99},
                 "ocr":{"catalogue_label_observed":True},"ocr_frames":{"matching_frame_hashes":[frame*64],"branding_seen":True}}}]

    def test_same_capture_identity_requires_separate_frames_and_samples(self):
        a,b=self.sample("1","b"),self.sample("2","c")
        p={"publisher_url_confirmed":True}
        self.assertTrue(m.identity_acceptance([a,b],p)["same_capture_full_identity_verified"])
        self.assertFalse(m.identity_acceptance([a,a],p)["same_capture_full_identity_verified"])
        self.assertFalse(m.identity_acceptance([a,self.sample("2","b")],p)["same_capture_full_identity_verified"])
        self.assertFalse(m.identity_acceptance([a,b],{})["same_capture_full_identity_verified"])
        bad=copy.deepcopy(b);bad[0]["language_review"]["asr"]["detected_language"]="en"
        self.assertFalse(m.identity_acceptance([a,bad],p)["same_capture_full_identity_verified"])
        result=m.identity_acceptance([a,b],p)
        self.assertFalse(result["new_quality_acceptance_claimed"])
        self.assertFalse(result["independent_subtitle_language_verified"])
        self.assertFalse(result["publication_authorized"])

    def test_redact_only_hashes_not_raw_text(self):
        a=self.sample("1","b")
        a[0]["language_review"]["asr"]["transcript"]="private speech"
        a[0]["language_review"]["ocr_frames"]["text"]="private frame text"
        self.assertNotIn("private",str(m.redact([a])))
        self.assertEqual(m.redact([a])[0][0]["local"]["ocr_frames"]["matching_frame_hashes"],["b"*64])


    def test_existing_actual_receipt_uses_only_clean_capture(self):
        raw = (ROOT / m.PRIOR_REPORT).read_bytes()
        prior = m.verified_prior(raw)
        self.assertEqual(prior[0]["local"]["sample_sha256"], m.PRIOR_CLEAN_SAMPLE)
        with self.assertRaises(ValueError):
            m.verified_prior(raw + b" ")
        fresh = copy.deepcopy(prior)
        fresh[0]["local"]["sample_sha256"] = "2"*64
        fresh[0]["local"]["ocr_frames"]["matching_frame_hashes"] = ["e"*64]
        publisher = {"publisher_url_confirmed": True}
        result = m.complete_identity(prior, [fresh], publisher)
        self.assertTrue(result["same_capture_full_identity_verified"])
        self.assertFalse(result["new_quality_acceptance_claimed"])
        self.assertFalse(m.complete_identity(prior, [prior], publisher)["same_capture_full_identity_verified"])
        flagged = copy.deepcopy(fresh)
        flagged[0]["quality_flags"] = ["SILENCE_INTERVAL"]
        self.assertFalse(m.complete_identity(prior, [flagged], publisher)["same_capture_full_identity_verified"])
        self.assertTrue(m.complete_identity(prior, [flagged, fresh], publisher)["same_capture_full_identity_verified"])
        mismatch = copy.deepcopy(fresh)
        mismatch[0]["local"]["program_sha256"] = "3"*64
        self.assertFalse(m.complete_identity(prior, [mismatch], publisher)["same_capture_full_identity_verified"])
        self.assertFalse(m.complete_identity(prior, [fresh], {})["same_capture_full_identity_verified"])

if __name__ == "__main__": unittest.main()
