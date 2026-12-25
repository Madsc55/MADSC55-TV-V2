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

    def test_exact_released_readonly_schedule_and_drift(self):
        path=Path(__file__).resolve().parents[1]/".github/workflows/stream-health-monitor.yml"
        source=path.read_text(encoding="utf-8")
        self.assertEqual(audit_one(path.name,source),[])
        self.assertEqual(source.count("if: github.repository"),2)
        for altered in (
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


if __name__ == "__main__":
    unittest.main()
