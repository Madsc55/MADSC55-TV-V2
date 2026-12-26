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
if __name__=='__main__':unittest.main()
