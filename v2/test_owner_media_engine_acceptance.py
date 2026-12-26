import unittest
from v2 import owner_media_engine_acceptance as m

class MediaAcceptanceTests(unittest.TestCase):
    def test_exact_publisher_player_and_source_before_media(self):
        from v2.playlist_parts_manager import PLAYLIST
        address=m.authorized_target(PLAYLIST.read_bytes())
        calls=[]
        def read(url,limit,timeout):
            calls.append(url)
            if url==m.PAGE: return ('<title>Canlı Yayın « İlke TV</title><iframe src="'+m.FRAME+'"></iframe>').encode()
            if url==m.FRAME: return ('<script>hls.loadSource("'+address+'");</script>').encode()
            self.fail('unexpected network URL')
        self.assertTrue(m.publisher_chain(address,read)['publisher_url_confirmed'])
        self.assertEqual(calls,[m.PAGE,m.FRAME])
        calls.clear()
        self.assertEqual(m.publisher_chain(address,lambda *_:b'<title>Wrong page</title>')['status'],'OFFICIAL_PLAYER_LINK_NOT_VERIFIED')
        with self.assertRaises(ValueError): m.publisher_chain('https://example.invalid/x.m3u8',read)
        self.assertFalse(calls)
    def test_stale_playlist_refused(self):
        with self.assertRaises(ValueError): m.authorized_target(b'different')
    def test_two_distinct_real_aligned_samples_required(self):
        def sample(pin):
            return [dict(video=True,audio=True,full_sample=True,contiguous_timestamps=True,quality_flags=[],
              av_timestamp_evidence={'status':'AV_TIMESTAMP_ALIGNED'},observed_video_fps=25.0,observed_fps_method='decoded_frame_pts_span',startup_seconds=4.5,
              language_review=dict(capture_status='CAPTURED',single_av_program=True,program_sha256='a'*64,sample_sha256=pin,
              asr=dict(speech_detected=True,detected_language='tr',language_probability=.9),ocr=dict(catalogue_label_observed=True),measurements=dict(width=1920,height=1080,video_bitrate=4000000)))]
        a,b=sample('1'*64),sample('2'*64)
        proof={'publisher_url_confirmed':True}; sub={'independent_review':{'subtitle_language_verified':True}}
        result=m.summarize([a,b],proof,sub)
        self.assertTrue(result['quality_metrics_verified']);self.assertTrue(result['publisher_page_and_broadcast_identity_verified'])
        self.assertFalse(result['perceptual_lip_sync_verified']);self.assertFalse(result['dash_live_accepted']);self.assertFalse(result['mpts_live_pid_accepted']);self.assertFalse(result['publication_authorized'])
        for rows in ([a,a],[a],[a,[dict(b[0],quality_flags=['FREEZE_INTERVAL'])]]):
            self.assertFalse(m.summarize(rows,proof,sub)['quality_metrics_verified'])
        self.assertFalse(m.summarize([a,b],{},sub)['publisher_page_and_broadcast_identity_verified'])
        self.assertFalse(m.summarize([a,b],proof,{})['independent_subtitle_language_verified'])

    def test_duplicates_do_not_inflate_evidence_or_mix_sources(self):
        import copy
        from v2.media_engine_live_evidence import load_receipts, observed_samples, TVNET
        from v2.playlist_parts_manager import ROOT
        receipt=load_receipts(ROOT)["tvnet_initial"]
        self.assertEqual(len(observed_samples([receipt,receipt])[TVNET]),2)
        mixed=copy.deepcopy(receipt);mixed["target_url_sha256"]="a"*64
        with self.assertRaises(ValueError):observed_samples([receipt,mixed])


class ActualMotorEvidenceReconciliationTests(unittest.TestCase):
    def test_exact_actual_receipts_and_no_strict_gate_upgrade(self):
        from v2.media_engine_live_evidence import reconcile, serialized, OUTPUT
        from v2.playlist_parts_manager import ROOT
        result=reconcile(ROOT)
        self.assertEqual(result["counts"],{
            "total":7,"motor_live_evidence_verified":4,"strict_accepted":1,
            "partial_live_evidence":3,"no_eligible_live_evidence":3})
        self.assertEqual(result["items"]["asr_ocr_live"]["distinct_tvnet_speech_samples"],4)
        self.assertEqual(result["items"]["asr_ocr_live"]["distinct_tvnet_ocr_positive_samples"],2)
        self.assertEqual(result["items"]["asr_ocr_live"]["distinct_tvnet_ocr_matching_frames"],5)
        self.assertEqual(result["items"]["independent_broadcaster_identity"]["clean_same_capture_samples"],1)
        self.assertFalse(result["items"]["independent_broadcaster_identity"]["strict_acceptance"])
        self.assertFalse(result["items"]["asr_ocr_live"]["strict_acceptance"])
        self.assertFalse(result["production_admission_authorized"])
        self.assertFalse(result["strict_gate_changed"])
        self.assertEqual(serialized(ROOT),(ROOT/OUTPUT).read_text(encoding="utf-8"))

    def test_receipt_tampering_refused(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from v2.media_engine_live_evidence import load_receipts, INPUTS
        from v2.playlist_parts_manager import ROOT
        with TemporaryDirectory() as work:
            folder=Path(work)/"v2/reports";folder.mkdir(parents=True)
            for filename,*_ in INPUTS.values():
                (folder/filename).write_bytes((ROOT/"v2/reports"/filename).read_bytes())
            self.assertEqual(len(load_receipts(work)),5)
            p=folder/INPUTS["tvnet_initial"][0];p.write_bytes(p.read_bytes()+b" ")
            with self.assertRaises(ValueError):load_receipts(work)

if __name__=='__main__':unittest.main()
