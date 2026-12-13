"""Isolated Paket B proposal acceptance."""
import unittest
from unittest.mock import patch
from scripts import run_paket_b_bridge as bridge
from scripts import apply_owner_manifest as owner


class BridgeTests(unittest.TestCase):
    def test_owner_label_requires_distinct_decoded_samples(self):
        from v2.active_target_tv_audit import measured_owner_label
        def attempt(digest, height):
            return dict(video=True, audio=True, media_observation=dict(sample=dict(
                sample_sha256=digest * 64, measurements=dict(height=height, width=1920))))
        first = attempt("a", 1080)
        self.assertIsNone(measured_owner_label([first, first]))
        self.assertEqual(measured_owner_label([first, attempt("b", 720)]), "HD")
        self.assertIsNone(measured_owner_label([first, dict(attempt("b", 1080), video=False)]))

    def setUp(self):
        self.record = b'#EXTINF:-1 group-title="HABER (1)",TEST\nhttps://example.invalid/test\n'
        self.raw = b"#EXTM3U\n" + self.record
        self.row = dict(position=1, record_sha256=owner.digest(self.record),
                        category="haber", original_category="HABER",
                        url="https://example.invalid/test", target_metadata_hint=True,
                        program_number=None)
        self.audit = dict(playlist_sha256=owner.digest(self.raw), results=[
            dict(url_sha256=owner.digest(self.row["url"].encode()),
                 records=[dict(position=1, record_sha256=self.row["record_sha256"],
                               program_sample_status="NOT_WORKING_IN_SAMPLES")],
                 attempts=[dict(status="DECODE_FAILED", video=False, audio=False)]*2)])
    def prepare(self, **kw):
        with patch.object(bridge,"select",return_value=([self.row],{})), \
             patch.object(bridge,"reconcile_scope",return_value={"device_verified":False}), \
             patch.object(bridge,"quarantine_decision",return_value={"action":"QUARANTINE"}):
            return bridge.prepare(self.raw,self.audit,approved_positions={1},blocked=set(),**kw)
    def test_quarantine_proposal(self):
        result=self.prepare()
        self.assertFalse(result["queue"]["owner_override"])
        cmd=result["queue"]["commands"][0]
        self.assertEqual(cmd["action"],"move_channel")
        self.assertEqual(cmd["category"],"⚠️ ÇALIŞMAYANLAR")
        self.assertEqual(cmd["original_category"],"HABER")
        self.assertFalse(result["playlist_modified"])
    def diagnostic(self, complete, code):
        self.audit.update(archive_complete=complete, diagnostic_only=not complete)
        group = self.audit["results"][0]
        group["attempts"] = [dict(status=code, video=False, audio=False)]*2
        group["status"] = "NOT_WORKING_IN_SAMPLES"
        item = group["records"][0]
        del item["program_sample_status"]
        item.update(status="DEAD_ENDPOINT_SAMPLE", archive_overlap=False,
                    decision={"action": "QUARANTINE"})

    def test_current_diagnostic_only_never_moves(self):
        self.diagnostic(False, "HTTP_404")
        self.assertEqual(self.prepare()["queue"]["commands"], [])

    def test_current_verified_endpoint_proposal(self):
        self.diagnostic(True, "HTTP_410")
        self.assertEqual(self.prepare()["queue"]["commands"][0]["action"], "move_channel")

    def test_current_blocked_transport_cannot_be_relabelled(self):
        self.diagnostic(True, "HTTP_403")
        with self.assertRaisesRegex(ValueError, "decision mismatch"):
            self.prepare()

    def test_stale_snapshot(self):
        self.audit["playlist_sha256"]="0"*64
        with self.assertRaises(ValueError):
            self.prepare()
    def test_probe_error_deferred(self):
        self.audit["results"][0]["attempts"][0]={"status":"PROBE_ERROR"}
        self.assertFalse(self.prepare()["queue"]["commands"])




class OwnerDiagnosticStatusTests(unittest.TestCase):
    def test_geo_and_dead_samples_keep_separate(self):
        from v2.active_target_tv_audit import owner_record_sample_status, owner_diagnostic_decision
        def result(code):
            return {"attempts": [{"status": code}, {"status": code}]}
        self.assertEqual(owner_record_sample_status(result("HTTP_403"), None), "GEO_BLOCKED_KEEP")
        self.assertEqual(owner_record_sample_status(result("HTTP_404"), None), "DEAD_ENDPOINT_SAMPLE")
        self.assertEqual(owner_record_sample_status(result("FETCH_FAILED"), None), "TRANSPORT_OR_POLICY_UNVERIFIED")
        self.assertEqual(owner_diagnostic_decision({}, "GEO_BLOCKED_KEEP", True)["action"], "KEEP")
        self.assertEqual(owner_diagnostic_decision({"archive_overlap": True}, "DEAD_ENDPOINT_SAMPLE", True)["action"], "KEEP")


if __name__ == "__main__":
    unittest.main()
