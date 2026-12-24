import unittest
from import_fresh_decisions import attach


class DecisionImportTests(unittest.TestCase):
    def test_two_dates_multiple_positions_and_replay(self):
        positive = {"decoded_av_verified": True}
        row = {"url_sha256": "same", "result": positive, "checked_at": 5,
               "diagnostics": {"old": "preserved"}, "recovery_attempts": 2}
        old = {"first": row, "other": {**row, "url_sha256": "other"}}
        evidence = {"same": {"1/5": {"run_id": 1}, "1/6": {"run_id": 1},
                             "2/5": {"run_id": 2}}, "unmatched": {"1/8": {"run_id": 1}}}
        rows, matched, inserted = attach(old, evidence)
        self.assertEqual(set(rows), set(old))
        self.assertEqual(matched, {"same"})
        self.assertEqual(inserted, {"1": 2, "2": 1})
        self.assertEqual(rows["first"], {**row, "diagnostics": {"old": "preserved", "fresh_av_history": evidence["same"]}})
        self.assertEqual(old["first"]["diagnostics"], {"old": "preserved"})
        self.assertIs(rows["other"], old["other"])
        self.assertEqual(attach(rows, evidence), (rows, matched, {}))
        with self.assertRaisesRegex(ValueError, "differs"):
            attach(rows, {"same": {"1/5": {"run_id": 2}}})

    def test_group2_runtime_context_is_exact(self):
        from import_fresh_decisions import current_group2_job
        env = {"GITHUB_JOB":"group2-independent-decision-restore", "GITHUB_EVENT_NAME":"push",
               "GITHUB_REF":"refs/heads/main", "GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2",
               "GITHUB_ACTOR":"Madsc55"}
        self.assertTrue(current_group2_job(env))
        for key in env:
            self.assertFalse(current_group2_job(dict(env, **{key:"other"})))

    def test_runtime_readback_refuses_unpinned_history(self):
        from import_fresh_decisions import current_runtime_readback
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import json
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = root / "v2/reports/decision-memory-20261127-index.json"
            report.parent.mkdir(parents=True)
            report.write_text(json.dumps({"receipt":{"restored_rows":28844}}))
            with self.assertRaisesRegex(ValueError, "Pinned historical receipt mismatch"):
                current_runtime_readback(root, root, {"restored_rows":28843}, "test-only")

    def test_current_history_readback_checks_actual_encrypted_rows_without_new_rejects(self):
        import base64
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from import_fresh_decisions import current_runtime_readback, CHECKPOINT, OBSERVATIONS
        from v2.decision_memory_migrator import canonical, digest
        from v2.scan_checkpoint import SCHEMA, checkpoint_row
        from v2.secure_archive import encrypt
        secret = "test-only-passphrase"
        url = "https://example.invalid/a"
        current = {digest(url.encode()): "REJECT"}
        decision = encrypt(canonical({"schema":"MADSC55-COMMON-DECISIONS-1", "decisions":current}), secret)
        checkpoint = encrypt(canonical({"schema":SCHEMA,"worldwide":True,
                              "rows":[checkpoint_row(url,None,{},checked_at=100)]}),secret)
        observations = encrypt(b"test observation",secret)
        receipt = {"restored_rows":1,"prior_positive_rows_preserved":0,
                   "checkpoint_sha256":digest(checkpoint),"observations_sha256":digest(observations)}
        env = {"V2_ARCHIVE_PASSPHRASE":secret,"V2_COMMON_DECISIONS_B64":base64.b64encode(decision).decode(),
               "V2_COMMON_DECISIONS_SHA256":digest(decision)}
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "v2/reports/decision-memory-20261127-index.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"receipt":receipt}))
            (root/CHECKPOINT).write_bytes(checkpoint)
            (root/OBSERVATIONS).write_bytes(observations)
            with patch("import_fresh_decisions.ROW_COUNT",1), patch(
                    "v2.package8_repository_inputs.sealed_runtime_inputs",return_value=(env,b"",b"",current)):
                result = current_runtime_readback(root,root,receipt,secret)
                self.assertEqual(result["decision_count"],1)
                self.assertTrue(result["historical_28844_import_verified"])
                self.assertFalse(result["direct_keyed_drive_restore"])
                self.assertFalse(result["runtime_integration_accepted"])
                (root/OBSERVATIONS).write_bytes(b"corrupt")
                with self.assertRaises(ValueError):
                    current_runtime_readback(root,root,receipt,secret)

    def test_current_history_marker_is_exclusive_to_guarded_readonly_job(self):
        import yaml
        from pathlib import Path
        path = Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml"
        jobs = yaml.safe_load(path.read_text())["jobs"]
        marker = "[group2-current-history-readback]"
        matched = [name for name, job in jobs.items() if marker in str(job.get("if", ""))]
        self.assertEqual(matched, ["group2-independent-decision-restore"])
        job = jobs[matched[0]]
        for predicate in ("github.event_name == 'push'", "github.ref == 'refs/heads/main'",
                          "github.repository == 'Madsc55/MADSC55-TV-V2'", "github.actor == 'Madsc55'"):
            self.assertIn(predicate, job["if"])
        self.assertNotIn("[group2-live-acceptance]",job["if"])
        self.assertEqual(job["permissions"],{"contents":"read","actions":"read"})
