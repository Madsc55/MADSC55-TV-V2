"""Phase-one fail-closed tests; no publisher or schedule is enabled."""
import unittest
from v2.main_actions_security_gate import audit_one


class StreamHealthPhaseOne(unittest.TestCase):
    def test_reserved_workflows_stay_disabled(self):
        for name in ("stream-health-monitor.yml", "stream-health-move-pr.yml"):
            for source in ("on: workflow_dispatch", "on: push",
                           "on: {schedule: [{cron: '23 5 * * 1'}]}",
                           "permissions: {contents: write}",
                           "run: git push origin HEAD:main",
                           "env: {KEY: ${{ secrets.STREAM_HEALTH_APP_PRIVATE_KEY }}}"):
                with self.subTest(name=name, source=source):
                    self.assertEqual(audit_one(name, source),
                                     ["STREAM_HEALTH_WORKFLOW_NOT_ACTIVATED"])


if __name__ == "__main__":
    unittest.main()
