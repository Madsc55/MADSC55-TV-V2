"""Offline regression for exact historical inputs; never fetch media."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import yaml

from v2.main_actions_security_gate import audit_one
from v2.package7_production_proposal import historical_blocks
from v2.package8_workflow import positive_history, POSITIVE_HISTORY_RECEIPT, POSITIVE_HISTORY_SHA256
from v2.stage2_unified_runner import HISTORY_SHA

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = (("package8-live-discovery.yml", "discovery"), ("v2-real-iptv-scan.yml", "scan"))
MANIFEST = Path("v2/reports/issue497-historical-exclusion-manifest.json")

class DurableHistoryTests(unittest.TestCase):
    def test_exact_hash_only_positive_projection(self):
        data = (ROOT / POSITIVE_HISTORY_RECEIPT).read_bytes()
        doc = json.loads(data)
        self.assertEqual(hashlib.sha256(data).hexdigest(), POSITIVE_HISTORY_SHA256)
        self.assertEqual(doc["source_report_sha256"], HISTORY_SHA)
        self.assertEqual(len(positive_history(ROOT)), 143)
        self.assertEqual(len(doc["positive_url_sha256"]), 143)
        self.assertEqual(set(doc), {"schema","source_artifact_id","source_zip_sha256","source_report_sha256",
                                     "source_playlist_sha256","source_records","positive_url_sha256"})
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / POSITIVE_HISTORY_RECEIPT
            p.parent.mkdir(parents=True)
            with self.assertRaises(FileNotFoundError):
                positive_history(root)
            p.write_bytes(data+b"\n")
            with self.assertRaisesRegex(ValueError, "Unreviewed"):
                positive_history(root)
            p.write_bytes(data)
            self.assertEqual(positive_history(root), positive_history(ROOT))

    def test_workflow_actual_restore_and_tamper(self):
        for name, job in WORKFLOWS:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                source = (ROOT / ".github/workflows" / name).read_text()
                self.assertEqual(audit_one(name, source), [])
                self.assertTrue(audit_one(name, source.replace("contents: read","contents: write",1)))
                self.assertTrue(audit_one(name, source.replace("sha256sum -c -","true",1)))
                self.assertNotIn("44842556117", source)
                self.assertNotIn("15147217790", source)
                step = next(s for s in yaml.safe_load(source)["jobs"][job]["steps"]
                            if s.get("name") == "Restore verified historical exclusion manifest")
                temp = Path(d)/"runner"
                temp.mkdir()
                repo = Path(d)/"repo"
                f = repo / MANIFEST
                f.parent.mkdir(parents=True)
                shutil.copyfile(ROOT/MANIFEST,f)
                env = dict(os.environ,RUNNER_TEMP=str(temp))
                subprocess.run(["bash","-c",step["run"]],cwd=repo,env=env,check=True,capture_output=True)
                target = temp/"package7-locked/manifest.json"
                self.assertEqual(target.read_bytes(),(ROOT/MANIFEST).read_bytes())
                self.assertGreaterEqual(len(historical_blocks(ROOT,temp)),685)
                target.unlink()
                f.write_bytes(f.read_bytes()+b"\n")
                with self.assertRaises(subprocess.CalledProcessError):
                    subprocess.run(["bash","-c",step["run"]],cwd=repo,env=env,check=True,capture_output=True)
                self.assertFalse(target.exists())

if __name__ == "__main__":
    unittest.main()
