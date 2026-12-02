import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from foreign_archive_plan import pending_batches, needs_recheck

class HourlyCheckpointTests(unittest.TestCase):
    def test_unresolved_candidates_requeued(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for batch in range(2):
                rows=[{"classification":"QUICK_AV_VERIFIED"} for _ in range(25)]
                if batch==1:
                    rows[-1]["classification"]="QUICK_RECHECK_REQUIRED"
                (root/f"batch-{batch}.json").write_text(json.dumps(dict(playlist_sha256="revision",batch=batch,scope="foreign",complete=True,results=rows)))
            with patch("foreign_archive_plan.EXPECTED",50):
                self.assertEqual(pending_batches(root,"revision"),[1])
    def test_384_candidates(self):
        rows=[{"classification":"AV_SHORT_REVIEW"} for _ in range(384)]
        self.assertEqual(sum(needs_recheck(r) for r in rows),384)
    def test_retired_foreign_schedule_and_replay_wiring(self):
        workflow=(Path(__file__).resolve().parents[1]/".github/workflows/ci.yml").read_text()
        self.assertNotIn("for event in push schedule; do",workflow)
        self.assertNotIn("branch=main&event=$event",workflow)
        self.assertNotIn("from foreign_archive_plan import needs_recheck",workflow)
        self.assertNotIn("foreign_archive_wave_review.py --playlist",workflow)

    def test_384_candidates_are_requeued_in_exact_bounded_waves(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for batch in range(17):
                rows=[{"classification": "AV_SHORT_REVIEW" if batch*25+i < 384 else "QUICK_AV_VERIFIED"} for i in range(25)]
                (root/f"batch-{batch}.json").write_text(json.dumps(dict(playlist_sha256="revision",batch=batch,scope="foreign",complete=True,results=rows)))
            with patch("foreign_archive_plan.EXPECTED",425):
                pending=pending_batches(root,"revision")
                self.assertEqual(pending,list(range(16)))
                self.assertEqual(len(pending[:20]),16)
                self.assertEqual(sum(needs_recheck(row) for batch in pending for row in json.loads((root/f"batch-{batch}.json").read_text())["results"]),384)
                with self.assertRaisesRegex(ValueError,"Stale checkpoint"):
                    pending_batches(root,"changed-revision")
