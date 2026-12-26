import unittest
from v2 import owner_ocr_subtitle_followup as m
from v2.playlist_parts_manager import ROOT,PLAYLIST

class OCRFollowupTests(unittest.TestCase):
 def test_exact_signed_working_targets(self):
  targets=m.current_targets(PLAYLIST.read_bytes(),(ROOT/m.SIGNED).read_bytes())
  self.assertEqual(set(targets),{x[2] for x in m.TARGETS})
  with self.assertRaises(ValueError):m.current_targets(PLAYLIST.read_bytes(),b'invalid')
 def test_stacked_brand_exact_not_generic(self):
  self.assertTrue(m.exact_brand('TRT\nHABER',('TRT HABER','TRTHABER')))
  self.assertFalse(m.exact_brand('HABER',('TRT HABER','TRTHABER')))
  self.assertFalse(m.exact_brand('TRT HABER başka yazı',('TRT HABER','TRTHABER')))
 def test_publisher_exact_and_variant_link(self):
  address=m.current_targets(PLAYLIST.read_bytes(),(ROOT/m.SIGNED).read_bytes())[m.TARGETS[1][2]][0]
  def read(url,*args):
   if url==m.TRT_PAGE:return ('<title>TRT Haber Canlı</title><video src="'+m.TRT_PARENT+'"></video>').encode()
   if url==m.TRT_PARENT:return ('#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=4000000\n'+address+'\n').encode()
   self.fail('unexpected request')
  self.assertTrue(m.trt_publisher(address,read,set())['publisher_url_confirmed'])
  self.assertFalse(m.trt_publisher(address,lambda *_:b'<title>TRT Haber</title>',set()).get('publisher_url_confirmed',False))
  from v2.shared_url_identity import url_hashes
  self.assertEqual(m.trt_publisher(address,lambda *_:self.fail('blocked network'),url_hashes(address))['status'],'AUTHENTICATED_EXCLUSION_BLOCKED')
 def test_two_different_frames_and_samples_required(self):
  a={'single_av_program':True,'branding_seen':True,'matching_frame_hashes':['a'*64],'sample_sha256':'1'*64};b={**a,'sample_sha256':'2'*64,'matching_frame_hashes':['b'*64]}
  self.assertFalse(m.evaluate([a,a],{'publisher_url_confirmed':True},{})['ocr_live_branding_verified'])
  self.assertFalse(m.evaluate([a,{**b,'matching_frame_hashes':['a'*64]}],{}, {})['ocr_live_branding_verified'])
  result=m.evaluate([a,b],{'publisher_url_confirmed':True},{'independent_review':{'subtitle_language_verified':True}})
  self.assertTrue(result['ocr_live_branding_verified']);self.assertTrue(result['independent_subtitle_language_verified']);self.assertFalse(result['same_capture_full_identity_verified']);self.assertFalse(result['publication_authorized'])
if __name__=='__main__':unittest.main()
