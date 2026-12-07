#!/usr/bin/env python3
"""Validate the restored historical task ledger without promoting acceptance."""
import json
import unittest
from pathlib import Path

LEDGER = Path(__file__).resolve().parent / "tasks" / "state.json"

class TaskLedgerIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(LEDGER.read_text(encoding="utf-8"))

    def test_all_34_ids_are_unique_and_present(self):
        ids = [row["id"] for row in self.ledger["statuses"]]
        self.assertEqual(ids, list(range(1, 35)))

    def test_statuses_are_allowed(self):
        allowed = set(self.ledger["allowed_statuses"])
        self.assertEqual(allowed, {"pending", "in_progress", "blocked", "completed"})
        for row in self.ledger["statuses"]:
            with self.subTest(id=row["id"]):
                self.assertIn(row["status"], allowed)
                self.assertIsInstance(row.get("evidence_urls"), list)

    def test_snapshot_is_explicitly_historical(self):
        self.assertEqual(self.ledger["schema"], 1)
        self.assertIn("historical", self.ledger["note"].lower())
        self.assertTrue(self.ledger["generated_at"])
        self.assertTrue(self.ledger["observed_commit"])

    def test_historical_crosswalk_does_not_promote_current_acceptance(self):
        from v2.section1_acceptance import legacy_evidence

        report = legacy_evidence(self.ledger)
        self.assertEqual(report["archived_task_count"], 34)
        self.assertEqual(report["groups"]["administrative_scope"], [5, 6])
        self.assertEqual(report["google_drive_restore_recorded"]["historical_ids"], [13, 14, 24])
        self.assertTrue(report["cohorts_must_not_be_summed"])
        self.assertFalse(report["s3_restore_verified_by_historical_crosswalk"])
        self.assertFalse(report["device_acceptance_verified_by_historical_crosswalk"])
        self.assertFalse(report["current_production_acceptance_from_historical_crosswalk"])

    def test_historical_partition_refuses_changed_reasons_and_overlapping_ids(self):
        from copy import deepcopy
        from v2.section1_acceptance import legacy_evidence

        ledger = deepcopy(self.ledger)
        ledger["statuses"][0]["reason"] = "Updated without a matching review"
        with self.assertRaisesRegex(ValueError, "crosswalk is stale"):
            legacy_evidence(ledger)
        ledger = deepcopy(self.ledger)
        ledger["legacy_acceptance_crosswalk_20261206"]["groups"]["administrative_scope"].append(13)
        with self.assertRaisesRegex(ValueError, "exactly once"):
            legacy_evidence(ledger)

class Section1AcceptanceTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        from v2.channel_command_engine import parts_for
        from v2.playlist_parts_manager import PLAYLIST, checksum

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.raw = ('#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER (1)",One\nhttps://example.invalid/1\n'
                    '#EXTINF:-1 group-title="ANA ARŞİV (1)",Archive\nhttps://example.invalid/2\n').encode()
        self.playlist = self.root / PLAYLIST.name
        self.playlist.write_bytes(self.raw)
        self.published = self.root / "downloaded.m3u8"
        self.published.write_bytes(self.raw)
        digest = checksum(self.raw)
        parts, manifest = parts_for(self.raw, digest)
        part_root = self.root / "v2/playlists/parts"
        self.part_files = [part_root / name for name in parts]
        for name, payload in parts.items():
            (part_root / name).parent.mkdir(parents=True, exist_ok=True)
            (part_root / name).write_bytes(payload)
        self.write_json("v2/playlists/parts/manifest.json", manifest)
        self.write_json("v2/ibo_authorized_change.json", {"base_sha256": "a" * 64, "result_sha256": digest})
        self.state = {
            "owner_plan_20261205": {
                "section2_enabled": False, "hourly_automation_enabled": False,
                "tasks": [{"id": n, "status": "pending" if n in (44,45) else "completed"}
                          for n in range(1, 46)],
            },
            "section1_ibo_device_counts_20261206": {
                "canonical_playlist_sha256": digest,
                "observed_categories": {"YEDEKLER": 1, "ANA ARŞİV": 1},
            },
        }

    def write_json(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value), encoding="utf-8")

    def read_report(self, *, supply_snapshot=True):
        from v2.section1_acceptance import check

        self.write_json("v2/tasks/state.json", self.state)
        return check(self.root, published_snapshot=self.published if supply_snapshot else None)

    def test_ready_means_manual_review_and_does_not_change_playlist(self):
        report = self.read_report()
        self.assertEqual(report["status"], "READY_FOR_MANUAL_REVIEW")
        self.assertEqual(report["open_task_ids"], [44, 45])
        self.assertEqual(report["records"], 2)
        self.assertFalse(report["production_accepted_by_this_tool"])
        self.assertFalse(report["merged_checks_verified_by_this_tool"])
        self.assertEqual(self.playlist.read_bytes(), self.raw)

    def test_open_tasks_scope_changes_and_stale_device_counts_remain_separate(self):
        plan = self.state["owner_plan_20261205"]
        plan["tasks"][6]["acceptance"] = "owner_deferred_to_section2_not_technical"
        plan["tasks"][28]["status"] = "blocked"
        plan["section2_enabled"] = True
        self.state["section1_ibo_device_counts_20261206"]["canonical_playlist_sha256"] = "1" * 64
        report = self.read_report()
        self.assertEqual(report["open_task_ids"], [29, 44, 45])
        self.assertEqual(report["administrative_scope_closures"]["owner_deferred_to_section2_not_technical"], [7])
        self.assertEqual(report["device_count_status"], "STALE_PLAYLIST_SHA256")
        self.assertEqual(report["blockers"], ["SECTION1_TASKS_OPEN", "MANUAL_SCOPE_NOT_CONFIRMED",
                                              "CURRENT_DEVICE_COUNT_MATCH_NOT_CONFIRMED"])

    def test_publication_readback_missing_and_mismatched_are_distinct(self):
        missing = self.read_report(supply_snapshot=False)
        self.assertEqual(missing["published_snapshot_status"], "NOT_PROVIDED")
        self.assertEqual(missing["blockers"], ["PUBLISHED_PLAYLIST_NOT_CHECKED"])
        self.assertIsNone(missing["published_snapshot_sha256"])
        self.published.write_bytes(self.raw + b"\n")
        stale = self.read_report()
        self.assertEqual(stale["published_snapshot_status"], "MISMATCH")
        self.assertEqual(stale["blockers"], ["PUBLISHED_PLAYLIST_DIGEST_MISMATCH"])
        self.assertNotEqual(stale["published_snapshot_sha256"], stale["playlist_sha256"])
        self.assertEqual(self.playlist.read_bytes(), self.raw)

    def test_playlist_mismatch_is_not_repaired_as_side_effect(self):
        changed = self.raw + b"\n"
        self.playlist.write_bytes(changed)
        with self.assertRaisesRegex(ValueError, "differs from verified parts"):
            self.read_report()
        self.assertEqual(self.playlist.read_bytes(), changed)

    def test_bad_part_and_unbound_receipt_are_rejected(self):
        self.write_json("v2/ibo_authorized_change.json", {"base_sha256": "a" * 64, "result_sha256": "b" * 64})
        with self.assertRaisesRegex(ValueError, "receipt does not bind"):
            self.read_report()
        part = self.part_files[0]
        part.write_bytes(part.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "Part checksum mismatch"):
            self.read_report()

    def test_duplicate_task_cannot_replace_missing_task(self):
        self.state["owner_plan_20261205"]["tasks"][0]["id"] = 2
        with self.assertRaisesRegex(ValueError, "Incomplete or duplicate"):
            self.read_report()


if __name__ == "__main__":
    unittest.main()
