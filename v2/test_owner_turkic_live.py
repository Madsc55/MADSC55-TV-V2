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

if __name__=="__main__":
    unittest.main()
