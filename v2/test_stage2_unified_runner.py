import tempfile
import unittest
from pathlib import Path
from v2.stage2_unified_runner import run, TASKS, summarize_media

class Stage2Tests(unittest.TestCase):
    def test_end_to_end_offline(self):
        source={k:{"status":"OBSERVED"} for k in TASKS[:8]}
        record={"healthy_rounds":3,"rounds":[{"evidence":[{"full_sample":True,
                "language_review":{"asr":{"status":"TEST"},"ocr":{},"webvtt":{}}}]}]}
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report"
            report=run(b"fixture",lambda:source.copy(),lambda:[record],out,"offline")
            self.assertEqual(set(report["tasks"]),set(TASKS))
            self.assertEqual(report["tasks"]["B19"]["three_round_av"],1)
            self.assertEqual(report["tasks"]["B30"]["selected"],0)
            self.assertFalse(report["production_accepted"])
            self.assertTrue((out/"stage2.md").exists())
    def test_live_hash_guard(self):
        with self.assertRaises(ValueError):
            run(b"fixture",lambda:{},lambda:[],Path("unused"),"live")
    def test_no_evidence_is_not_pass(self):
        self.assertEqual(summarize_media([])["B19"]["status"],"INCOMPLETE")

    def test_history_rejects_unreviewed_bytes(self):
        from v2.stage2_unified_runner import history_urls
        with self.assertRaises(ValueError):
            history_urls(b"fake")

    def test_active_video_requires_live_metadata(self):
        from v2.stage2_unified_runner import youtube_live
        def search(_):
            return [{"video_id":"abcdefghijk"}],None
        self.assertEqual(youtube_live(search,lambda r:("NOT_CURRENTLY_LIVE",None))["live_verified"],0)
        self.assertEqual(youtube_live(search,lambda r:("LIVE_METADATA_VERIFIED",None))["live_verified"],1)

    def test_no_fake_language_evidence(self):
        r={"rounds":[{"evidence":[{"language_review":{"asr":{"speech_detected":False},
             "ocr":{"status":"UNAVAILABLE"},"webvtt":{"cue_count":0}}}]}]}
        report=summarize_media([r])
        for task in ("B26","B27","B28"):
            self.assertEqual(report[task]["observations"],0)

    def test_history_digest_format_and_bytes(self):
        import hashlib
        from v2.stage2_unified_runner import verify_history_digest, HISTORY_SHA
        self.assertRegex(HISTORY_SHA, r"^[0-9a-f]{64}$")
        data=b"historical report fixture"
        expected=hashlib.sha256(data).hexdigest()
        verify_history_digest(data,expected)
        for invalid in (expected+"0",expected[:-1],"x"*64):
            with self.assertRaises(ValueError):
                verify_history_digest(data,invalid)
        with self.assertRaises(ValueError):
            verify_history_digest(data+b"changed",expected)

    def test_ci_uses_python_history_verification(self):
        workflow=(Path(__file__).resolve().parents[1]/".github/workflows/ci.yml").read_text()
        job=workflow.split("  stage2-unified-live:",1)[1]
        self.assertIn("verify_history_digest(Path(sys.argv[1]).read_bytes())",job)
        self.assertNotRegex(job,r'echo "[0-9a-f]+  .*stage2-history\.json"')
