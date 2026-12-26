"""Only the exact OWNER-released read-only monitor is allowed; publisher remains denied."""
import unittest
from pathlib import Path
from v2.main_actions_security_gate import audit_one


class StreamHealthPhaseOne(unittest.TestCase):
    def test_reserved_workflows_stay_disabled(self):
        for name in ("stream-health-monitor.yml", "stream-health-move-pr.yml", "stream-health-move.yml"):
            for source in ("on: workflow_dispatch", "on: push",
                           "on: {schedule: [{cron: '23 5 * * 1'}]}",
                           "permissions: {contents: write}",
                           "run: git push origin HEAD:main",
                           "env: {KEY: ${{ secrets.STREAM_HEALTH_APP_PRIVATE_KEY }}}"):
                with self.subTest(name=name, source=source):
                    self.assertEqual(audit_one(name, source),
                                     ["STREAM_HEALTH_WORKFLOW_NOT_ACTIVATED"])

    def test_durable_historical_exclusion_evidence(self):
        import hashlib
        import json
        import os
        import subprocess
        import tempfile
        import yaml
        from v2.full_autonomous_pipeline import HISTORICAL_MANIFEST_SHA256
        from v2.package7_production_proposal import historical_blocks
        root = Path(__file__).resolve().parents[1]
        relative = Path("v2/reports/issue497-historical-exclusion-manifest.json")
        raw = (root / relative).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), HISTORICAL_MANIFEST_SHA256)
        self.assertNotRegex(raw, rb"(?:https?|ftp)://")
        rows = json.loads(raw)["retry_queue"]
        protected = {r["url_sha256"] for r in rows}
        self.assertEqual(len(rows), 685)
        self.assertEqual(len(protected), 685)
        for filename, destination in (
            ("ci.yml", "item38-locked"),
            ("package-a-source-receipts.yml", "package7-locked"),
            ("v2-step7-existing-health.yml", "package7-locked"),
            ("stream-health-monitor.yml", "package7-locked"),
        ):
            with self.subTest(workflow=filename), tempfile.TemporaryDirectory() as d:
                temp = Path(d)
                source = temp / "checkout" / relative
                source.parent.mkdir(parents=True)
                source.write_bytes(raw)
                runner = temp / "runner"
                runner.mkdir()
                workflow = yaml.load((root / ".github/workflows" / filename).read_text(), Loader=yaml.BaseLoader)
                steps = [
                    step for job in workflow["jobs"].values() for step in job.get("steps", [])
                    if step.get("name") == "Restore pinned historical OWNER exclusion evidence from repository"
                ]
                self.assertEqual(len(steps), 1)
                command = steps[0]["run"]
                env = dict(os.environ, RUNNER_TEMP=str(runner))
                subprocess.run(["bash", "-c", command], cwd=temp / "checkout", env=env,
                               check=True, capture_output=True)
                output = runner / destination / "manifest.json"
                self.assertEqual(output.read_bytes(), raw)
                if destination == "package7-locked":
                    self.assertTrue(protected.issubset(historical_blocks(root, runner)))
                output.unlink()
                source.write_bytes(raw + b" ")
                result = subprocess.run(["bash", "-c", command], cwd=temp / "checkout", env=env,
                                        capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(output.exists())

    def test_exact_released_readonly_schedule_and_drift(self):
        path=Path(__file__).resolve().parents[1]/".github/workflows/stream-health-monitor.yml"
        source=path.read_text(encoding="utf-8")
        self.assertEqual(audit_one(path.name,source),[])
        self.assertEqual(source.count("if: github.repository"),2)
        for altered in (
            source.replace("fetch-depth: 0","fetch-depth: 1"),
            source.replace("if: github.repository","if: true || github.repository"),
            source.replace("probe-step7","probe"),
            source.replace("23 5 * * *","0 * * * *"),
            source.replace("contents: read","contents: write"),
            source.replace("persist-credentials: false","persist-credentials: true"),
            source.replace("vars.STREAM_HEALTH_DRY_RUN_ENABLED == 'true'","true"),
            source.replace("git diff --exit-code","git push origin HEAD:main"),
            source.replace("secrets.STREAM_HEALTH_HISTORY_KEY","secrets.STREAM_HEALTH_APP_PRIVATE_KEY"),
        ):
            self.assertNotEqual(altered,source)
            self.assertEqual(audit_one(path.name,altered),["STREAM_HEALTH_WORKFLOW_NOT_ACTIVATED"])
        self.assertTrue(audit_one("stream-health-move-pr.yml",source))
        self.assertTrue(audit_one("stream-health-move.yml",source))

    def test_both_daily_jobs_can_read_the_approved_pre_move_revision(self):
        import yaml
        from v2.step7_existing_health import historical_snapshot
        root = Path(__file__).resolve().parents[1]
        workflow = yaml.load((root/".github/workflows/stream-health-monitor.yml").read_text(),
                             Loader=yaml.BaseLoader)
        self.assertEqual(set(workflow["jobs"]), {"observe", "archive-diagnostic"})
        for job in workflow["jobs"].values():
            checkouts = [s["with"] for s in job["steps"] if s.get("uses") == "actions/checkout@v4"]
            self.assertEqual(checkouts, [{"fetch-depth":"0", "persist-credentials":"false"}])
        historical_snapshot(root)


if __name__ == "__main__":
    unittest.main()
