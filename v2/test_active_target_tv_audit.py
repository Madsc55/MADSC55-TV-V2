import unittest
from unittest.mock import Mock
from v2.active_target_tv_audit import audit_active,require_manual

def record(group,url,ident="fixture.tr",country="TR"):
    return ('#EXTINF:-1 group-title="'+group+'" tvg-id="'+ident+'" tvg-country="'+country+'",Fixture\n'+url+'\n').encode()

class ActiveTargetAuditTests(unittest.TestCase):
    def test_scope_and_two_attempts(self):
        raw=b"#EXTM3U\n"+b"".join([
            record("HABER (2)","https://example.invalid/a"),
            record("SPOR (1)","https://EXAMPLE.invalid:443/a"),
            record("HABER (2)","https://example.invalid/b"),
            record("YEDEKLER (1)","https://example.invalid/backup"),
            record("ANA ARŞİV (1)","https://example.invalid/archive"),
            record("TÜRK ARŞİVİ (1)","https://example.invalid/turk"),
            record("YABANCI ARŞİVİ (1)","https://example.invalid/foreign"),
            record("HABER (2)","https://example.invalid/us",country="US")])
        probe=Mock(return_value=dict(status="VIDEO_AND_AUDIO_DECODED",decoded_video=True,decoded_audio=True))
        result=audit_active(raw,probe=probe)
        self.assertEqual(result["selected_records"],3)
        self.assertEqual(probe.call_count,4)
        self.assertEqual(len(result["duplicate_urls"]),1)
        self.assertEqual(len(result["active_tvg_id_collisions"]),1)
        self.assertFalse(result["playlist_modified"])
        self.assertEqual({a.args[0].lower().replace(":443","") for a in probe.call_args_list},
                         {"https://example.invalid/a","https://example.invalid/b"})

    def test_manual_gate(self):
        with self.assertRaises(ValueError):
            require_manual({},{})

if __name__=="__main__":
    unittest.main()
