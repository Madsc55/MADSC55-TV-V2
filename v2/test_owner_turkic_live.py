import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from v2 import owner_turkic_live as live
from v2.shared_url_safe_probe import SafeFetchError

class OwnerDiscoveryDNS(unittest.TestCase):
    def test_bad_publisher_does_not_abort_or_bypass_exclusions(self):
        raw=(b'#EXTM3U\n#EXTINF:-1 group-title="ULUSAL (1)",Protected\n'
             b'https://example.org/protected.m3u8\n'
             b'#EXTINF:-1 group-title="YEDEKLER (1)",Existing\n'
             b'https://example.org/existing.m3u8\n')
        urls=["https://example.org/blocked.m3u8","https://example.org/bad.m3u8","https://example.org/next.m3u8"]
        channels=[dict(id="Test.tr",name="Test",country="TR")]
        streams=[dict(channel="Test.tr",url=u) for u in urls]
        with tempfile.TemporaryDirectory() as d, patch.object(live,"fetch",side_effect=[json.dumps(channels).encode(),json.dumps(streams).encode()]), patch.object(live,"get_quality_decoder",return_value="ffmpeg"), patch.object(live,"publisher_identity",side_effect=[SafeFetchError("DNS_UNVERIFIED"),{}]) as identity:
            out=Path(d)/"proposal"
            receipt=live.run(raw,{live.checksum(urls[0].encode())},out)
            self.assertEqual(identity.call_count,2)
            self.assertEqual([c.args[0]["url"] for c in identity.call_args_list],urls[1:])
            self.assertEqual(receipt["candidate_failures"],{"DNS_UNVERIFIED":1,"PUBLISHER_UNCONFIRMED":1})
            self.assertEqual(receipt["added"],0)
            self.assertEqual((out/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes(),raw)

    def test_both_entry_modes_filter_before_publisher_and_playback(self):
        def url(label):
            return f"https://example.invalid/{label}.m3u8"

        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="ULUSAL (1)",Protected\n'
               b'https://example.invalid/protected.m3u8\n'
               b'#EXTINF:-1 group-title="YEDEKLER (1)",Existing\n'
               b'https://example.invalid/known.m3u8\n')
        rows = {
            "known": {},
            "blocked": {},
            "foreign-language": {"languages": ["eng"]},
            "radio": {"is_radio": "yes"},
            "drm": {"drm": 1},
            "closed": {"closed": "2023-01-01"},
            "replaced": {"replaced_by": "current"},
            "bad-name": {"name": ["Invalid"]},
            "ambiguous": {},
            "duplicate-identity": {},
            "good": {"languages": ["tur"], "alt_names": 7},
        }
        channels = [{"id": key, "country": "TR", "name": "Fixture TV", **data}
                    for key, data in rows.items()]
        channels.append(dict(channels[-2]))
        streams = [{"channel": key, "url": url(key)} for key in rows]
        streams += [{"channel": "good", "feed": "second", "url": url("ambiguous")},
                    {"channel": "good", "url": "https://example.invalid:99999/bad.m3u8"}]
        blocked = {live.checksum(url("blocked").encode())}
        # In six-source mode, also exercise the caller's final validation of hints.
        collected = ([(row["url"], ["official_tv"]) for row in streams], {})
        for six_sources in (False, True):
            with (
                self.subTest(six_sources=six_sources),
                tempfile.TemporaryDirectory() as d,
                patch.object(live, "fetch", side_effect=[json.dumps(channels), json.dumps(streams)]),
                patch.object(live, "get_quality_decoder", return_value="decoder"),
                patch("v2.paket4_sources.collect", return_value=collected) as collect,
                patch.object(live, "publisher_identity", return_value={}) as identity,
                patch.object(live, "bounded_get") as stream_request,
            ):
                out = Path(d) / "proposal"
                receipt = live.run(raw, blocked, out, six_sources=six_sources)
                self.assertEqual([c.args[0]["url"] for c in identity.call_args_list], [url("good")])
                self.assertEqual(receipt["candidate_failures"], {"PUBLISHER_UNCONFIRMED": 1})
                self.assertEqual(receipt["added"], 0)
                self.assertEqual((out / "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes(), raw)
                stream_request.assert_not_called()
                if six_sources:
                    self.assertEqual(collect.call_args.kwargs, {"blocked": blocked, "excluded_urls": {url("known"), url("protected")}})
                else:
                    collect.assert_not_called()


if __name__=="__main__":
    unittest.main()
