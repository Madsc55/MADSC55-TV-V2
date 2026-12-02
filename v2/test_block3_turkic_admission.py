import unittest
from v2.block3_turkic_admission import allowed,admit,quality_order
from v2.playlist_parts_manager import checksum

def candidate(url="https://example.invalid/new"):
    return dict(url=url,url_sha256=checksum(url.encode()),provider="official_tv",encryption_status="CLEAR",encryption_evidence_verified=True,encryption_url_sha256=checksum(url.encode()),origin="TR",origin_review_verified=True,identity_evidence_verified=True,name="New",classification="AV_60S_VERIFIED",rounds=[dict(started=i*200,finished=i*200+60,healthy_60s=True,evidence=[dict(full_sample=True,video=True,audio=True)]) for i in range(3)])

class TurkicAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n#EXTINF:-1 group-title="YEDEKLER (1)",Two\nhttps://example.invalid/b\n'
    def test_append_and_exclusion(self):
        row=candidate()
        result,_,m,report=admit(self.raw,[row,row],set(),checksum(self.raw))
        self.assertEqual(report,dict(added=1,deleted=0))
        self.assertEqual(m["total_records"],3)
        self.assertTrue(result.endswith(b"https://example.invalid/new\n"))
        self.assertEqual(admit(self.raw,[row],{row["url_sha256"]},checksum(self.raw))[0],self.raw)
    def test_scope_and_av(self):
        row=candidate()
        self.assertFalse(allowed(dict(row,origin="US"),set()))
        self.assertFalse(allowed(dict(row,origin_review_verified=False),set()))
        self.assertEqual(admit(self.raw,[dict(row,rounds=row["rounds"][:2])],set(),checksum(self.raw))[0],self.raw)
        with self.assertRaises(ValueError): admit(self.raw,[row],None,checksum(self.raw))
    def test_quality_mixed_rejected(self):
        with self.assertRaises(ValueError): quality_order([candidate()],set())

    def test_owner_dns_failure_does_not_abort_or_admit(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from v2 import owner_turkic_live as live
        from v2.shared_url_safe_probe import SafeFetchError
        urls = ["https://example.invalid/first.m3u8",
                "https://example.invalid/second.m3u8"]
        index = ({"TR1": [{"name": "First", "country": "TR"}],
                  "TR2": [{"name": "Second", "country": "TR"}]},
                 {urls[0]: {("TR1", "")}, urls[1]: {("TR2", "")}})
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(live, "fetch", return_value=b"[]"), \
             patch.object(live, "directory_index", return_value=index), \
             patch.object(live, "target_directory_channel", return_value=True), \
             patch.object(live, "get_quality_decoder", return_value="ffmpeg"), \
             patch.object(live, "publisher_identity", side_effect=[
                 SafeFetchError("DNS_UNVERIFIED"), {}]) as identity, \
             patch.object(live, "bounded_get") as probe:
            receipt = live.run(self.raw, set(), Path(tmp) / "proposal")
            self.assertEqual(identity.call_count, 2)
            probe.assert_not_called()
            self.assertEqual(receipt["safe_fetch_failures"], 1)
            self.assertEqual(receipt["publisher_candidates_checked"], 2)
            self.assertEqual(receipt["added"], 0)
            self.assertEqual(receipt["base_sha256"], receipt["result_sha256"])
            self.assertFalse(receipt["published"])
