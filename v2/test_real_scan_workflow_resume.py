#!/usr/bin/env python3
"""Offline regression: previous successful PARTIAL scans must be resume sources."""
import json
import os
import pathlib
import subprocess
import tempfile
import unittest

from scan_checkpoint import checkpoint_row, save_progress

WORKFLOW = pathlib.Path(__file__).resolve().parents[1] / ".github/workflows/v2-real-iptv-scan.yml"


def restore_shell():
    # Historical checkpoint importer remains tested independently; not a live workflow step.
    return "set -euo pipefail\nwork=\"$(mktemp -d \"${RUNNER_TEMP:?}/v2-resume.XXXXXXXX\")\"\nimport_run=44429064188\n# The import started from scan 43608247496, created 14 November.\n# Put its enriched copy just ahead of that scan in chronological order.\nruns=\"$(gh run list --workflow v2-real-iptv-scan.yml --branch main --status completed --limit 12 --json databaseId,status,createdAt)\"\nPREVIOUS_RUNS=\"$(jq -r --argjson imported \"$import_run\" '\n  [.[] | select(.status == \"completed\")]\n  + [{databaseId: $imported, createdAt: \"2026-11-14T15:05:12Z\"}]\n  | sort_by(.createdAt, (.databaseId == $imported)) | reverse | .[].databaseId\n' <<< \"$runs\")\"\nfor PREVIOUS_RUN in $PREVIOUS_RUNS; do\n  RESUME_DIR=\"$work/$PREVIOUS_RUN\"\n  mkdir \"$RESUME_DIR\"\n  artifact=v2-real-scan-evidence\n  if [ \"$PREVIOUS_RUN\" = \"$import_run\" ]; then\n    artifact=v2-bounded-retry-15-merged-checkpoint\n  fi\n  if ! gh run download \"$PREVIOUS_RUN\" --name \"$artifact\" --dir \"$RESUME_DIR\" 2>/dev/null; then\n    continue\n  fi\n  checkpoint=\"$RESUME_DIR/ibo-scan-progress.enc\"\n  if [ \"$PREVIOUS_RUN\" = \"$import_run\" ]; then\n    test -f \"$checkpoint\" && test ! -L \"$checkpoint\" || exit 1\n    printf '%s  %s\\n' 7327c323864bbb991428bea609f3bf439968637a2d30a6215df50f2d242ecd32 \"$checkpoint\" | sha256sum --check\n  elif [ ! -s \"$checkpoint\" ] || [ -L \"$checkpoint\" ]; then\n    inventory=\"$RESUME_DIR/ibo-candidate-inventory.jsonl.pending.enc\"\n    scan_report=\"$RESUME_DIR/ibo-real-scan-report.json\"\n    if [ ! -f \"$inventory\" ] || [ ! -f \"$scan_report\" ]; then\n      continue\n    fi\n    if ! started=\"$(gh run view \"$PREVIOUS_RUN\" --json createdAt --jq '.createdAt')\"; then\n      continue\n    fi\n    if ! python v2/bootstrap_pending_checkpoint.py --inventory \"$inventory\" --report \"$scan_report\" --observed-at \"$started\" --output \"$checkpoint\"; then\n      continue\n    fi\n  fi\n  # Work on a private copy. Later scans can contain a different URL set.\n  install -m 600 \"$checkpoint\" \"$work/ibo-scan-progress.enc\"\n  python v2/merge_bounded_retry_checkpoint.py --checkpoint \"$work/ibo-scan-progress.enc\" --report v2/reports/task17-18-20-bounded-retry-20261118.json --prepare-resume\n  install -m 600 \"$work/ibo-scan-progress.enc\" v2/reports/ibo-scan-resume.enc\n  echo \"Restored authenticated progress from run $PREVIOUS_RUN.\"\n  break\ndone\n"


class ResumeWorkflowTests(unittest.TestCase):
    def test_worldwide_workflows_check_readiness_before_discovery(self):
        import yaml
        workflow = yaml.load(WORKFLOW.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        jobs = workflow["jobs"]
        self.assertEqual(jobs["scan"]["needs"], "readiness")
        self.assertEqual(set(jobs), {"readiness","scan"})
        guard = "PYTHONPATH=v2:. python -m v2.package8_workflow --preflight"
        self.assertIn(guard, [step.get("run") for step in jobs["readiness"]["steps"]])
        metadata = WORKFLOW.with_name("v2-world-discovery.yml").read_text(encoding="utf-8")
        # The OWNER-approved Package 7 manual route has a separate readiness
        # boundary: owner context plus both authenticated production archives.
        from v2 import package7_manual_discovery as manual
        from unittest.mock import patch, Mock
        doc = yaml.load(metadata, Loader=yaml.BaseLoader)
        self.assertEqual(set(doc["on"]), {"workflow_dispatch"})
        self.assertEqual(doc["permissions"], {"contents": "read", "actions": "read"})
        job = doc["jobs"]["discover"]
        self.assertEqual(job["permissions"], {"contents":"write","pull-requests":"write","actions":"read"})
        self.assertIn("python -m v2.package7_production_proposal --publish", metadata)
        for condition in ("github.ref == 'refs/heads/main'",
                          "github.actor == 'Madsc55'",
                          "github.triggering_actor == 'Madsc55'"):
            self.assertIn(condition, job["if"])
        self.assertIn("python -m v2.package7_manual_discovery", metadata)
        self.assertNotIn("python v2/discover.py", metadata)
        runner = Mock()
        root = WORKFLOW.parents[2]
        with patch.object(manual, "require_owner_context", side_effect=ValueError("not OWNER")), patch.object(manual, "archive_inputs") as archives:
            with self.assertRaises(ValueError):
                manual.run(root, {}, runner=runner)
            archives.assert_not_called()
        runner.assert_not_called()
        with patch.object(manual, "require_owner_context"), patch.object(manual, "archive_inputs", side_effect=ValueError("missing archive")):
            with self.assertRaises(ValueError):
                manual.run(root, {}, runner=runner)
        runner.assert_not_called()

    def test_package8_workflow_has_no_old_scan_or_guide_dependency(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertNotIn("epg", workflow.lower())
        self.assertNotIn("prescan_readiness_gate", workflow)
        self.assertNotIn("real_ibo_scan.py", workflow)
        self.assertIn("python -m v2.package8_workflow --preflight", workflow)
        self.assertIn("python -m v2.package8_workflow\n", workflow)
        self.assertIn("quality-proposal.enc", workflow)
        self.assertIn("github.triggering_actor == 'Madsc55'", workflow)

    def test_reads_newest_completed_run_including_successful_partial(self):
        script = restore_shell()
        self.assertIn("select(.status == \"completed\")", script)
        self.assertNotIn("--status failure", script)
        self.assertIn('--workflow v2-real-iptv-scan.yml --branch main', script)
        self.assertIn("for PREVIOUS_RUN in $PREVIOUS_RUNS", script)
        self.assertIn('gh run download "$PREVIOUS_RUN"', script)
        self.assertIn("ibo-scan-progress.enc", script)
        self.assertIn("bootstrap_pending_checkpoint.py", script)
        self.assertIn("break", script)

    def test_resume_order_and_encrypted_artifact_integrity(self):
        imported = "44429064188"
        source = "43608247496"
        newer = "43842056360"
        runs = [
            {"databaseId": int(source), "status": "completed", "createdAt": "2026-11-14T15:05:12Z"},
            {"databaseId": 99999999001, "status": "in_progress", "createdAt": "2026-11-20T08:00:00Z"},
            {"databaseId": int(newer), "status": "completed", "createdAt": "2026-11-16T09:41:48Z"},
        ]
        gh_script = """#!/bin/sh
set -eu
case "$2" in
  list) cat "$RUNS" ;;
  download)
    echo "$3 $5" >> "$DOWNLOADS"
    [ "$3" = "$AVAILABLE" ] || exit 1
    cp "$FIXTURE" "$7/ibo-scan-progress.enc" ;;
  *) exit 2 ;;
esac
"""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            reports = root / "v2/reports"
            reports.mkdir(parents=True)
            module_dir = pathlib.Path(__file__).resolve().parent
            importer = "merge_bounded_retry_checkpoint.py"
            report = "task17-18-20-bounded-retry-20261118.json"
            (root / "v2" / importer).symlink_to(module_dir / importer)
            (reports / report).write_bytes((module_dir / "reports" / report).read_bytes())
            runner_temp = root / "runner"
            runner_temp.mkdir()
            gh = root / "gh"
            gh.write_text(gh_script)
            gh.chmod(0o700)
            fixture = root / "ibo-scan-progress.enc"
            secret = "local-resume-test-passphrase"
            url = "https://example.org/newer-scan"
            save_progress(fixture, secret, worldwide=True,
                          rows={url: checkpoint_row(url, None, {}, checked_at=1)})
            run_list, downloads = root / "runs.json", root / "downloads"
            run_list.write_text(json.dumps(runs))
            env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ["PATH"],
                       RUNS=str(run_list), DOWNLOADS=str(downloads), FIXTURE=str(fixture),
                       RUNNER_TEMP=str(runner_temp), V2_ARCHIVE_PASSPHRASE=secret)
            cases = [
                (newer, [newer], True),
                (source, [newer, imported, source], True),
                (imported, [newer, imported], False),  # A different encrypted file at the pinned ID.
            ]
            output = reports / "ibo-scan-resume.enc"
            for available, expected, success in cases:
                with self.subTest(available=available):
                    downloads.write_text("")
                    output.unlink(missing_ok=True)
                    result = subprocess.run(["bash", "-c", restore_shell()], cwd=root,
                                            env={**env, "AVAILABLE": available}, capture_output=True)
                    self.assertEqual(result.returncode == 0, success, result.stderr)
                    entries = [line.split() for line in downloads.read_text().splitlines()]
                    self.assertEqual([run for run, artifact in entries], expected)
                    for run, artifact in entries:
                        expected_name = ("v2-bounded-retry-15-merged-checkpoint" if run == imported
                                         else "v2-real-scan-evidence")
                        self.assertEqual(artifact, expected_name)
                    self.assertEqual(output.exists(), success)
                    if success:
                        self.assertEqual(output.read_bytes(), fixture.read_bytes())

    def test_script_bash_syntax_and_no_writer_permissions(self):
        script = restore_shell()
        result = subprocess.run(
            ["bash", "-n"], input=script, text=True,
            capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("  contents: read", workflow)
        self.assertIn("  actions: read", workflow)
        self.assertNotIn("contents: write", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertNotIn("\n  schedule:", workflow)


if __name__ == "__main__":
    unittest.main()
