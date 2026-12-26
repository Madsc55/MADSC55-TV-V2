import unittest
from unittest.mock import Mock, patch
from v2.owner_media_eligibility import observe_page, PAGES, LIMIT, run_if_authorized, read_html
from v2.owner_media_engine_acceptance import sha

class OwnerMediaEligibilityTests(unittest.TestCase):
    def row(self,address,name="TGRT HABER 1080P FHD",category="YEDEKLER"):
        return {"_url":address,"channel":name,"category":category,"position":1,
                "record_sha256":"a"*64,"url_sha256":sha(address.encode())}
    def test_only_exact_existing_links_and_no_media_requests(self):
        target=PAGES[0]
        u="https://example.test/a.m3u8"
        v="https://example.test/b.mpd"
        body=f'<html><head><title>TGRT Haber Canlı</title></head><body><video><source src="{u}"><track kind="subtitles"></video><script>let x="{v}";</script></body></html>'.encode()
        reader=Mock(return_value=("text/html",body))
        got=observe_page(target,[self.row(u),self.row(v),self.row("https://example.test/c.mpd","OTHER"),
                                self.row(u,category="ÇALIŞMAYANLAR")],reader)
        self.assertEqual(got["status"],"OFFICIAL_HTML_OBSERVED")
        self.assertEqual({x["transport_hint"] for x in got["exact_existing_links"]},{"DASH","HLS"})
        self.assertTrue(got["page_subtitle_markup_hint"])
        self.assertNotIn(u,str(got)); self.assertNotIn(v,str(got))
        self.assertFalse(got["live_accepted"]);self.assertFalse(got["media_requested"])
        self.assertFalse(got["manifest_requested"]);self.assertFalse(got["subtitle_requested"])
        reader.assert_called_once_with(target[1],max_bytes=LIMIT)
    def test_wrong_title_substrings_and_non_html_fail_closed(self):
        u="https://example.test/a.m3u8"
        got=observe_page(PAGES[0],[self.row(u)],lambda *a,**k:("text/html",f'<title>Wrong</title>"{u}"'.encode()))
        self.assertEqual(got["status"],"PUBLISHER_TITLE_UNVERIFIED")
        got=observe_page(PAGES[0],[self.row(u)],lambda *a,**k:("text/html",f'<title>TGRT Haber</title>"{u}.bad"'.encode()))
        self.assertEqual(got["exact_existing_links"],[])
        self.assertEqual(observe_page(PAGES[0],[self.row(u)],lambda *a,**k:("video/mp2t",b"data"))["status"],"NOT_BOUNDED_HTML")
    def test_guard_does_not_read_nonmain(self):
        reader=Mock(side_effect=AssertionError("network not allowed"))
        self.assertIsNone(run_if_authorized(None,{},reader=reader))
        reader.assert_not_called()

    def test_non_html_headers_prevent_media_body_request(self):
        with patch("v2.shared_url_safe_probe.vetted_target",return_value=("https","www.tgrthaber.com",443,"8.8.8.8","/canli")), patch("v2.shared_url_safe_probe.PinnedHTTPS") as conn:
            response=conn.return_value.getresponse.return_value
            response.status=200
            response.getheader.side_effect=lambda k,d=None:"video/mp2t" if k=="Content-Type" else d
            self.assertEqual(read_html(PAGES[0][1]),("video/mp2t",b""))
            response.read.assert_not_called()
            conn.return_value.close.assert_called_once()
