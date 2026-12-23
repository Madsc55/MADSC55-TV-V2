"""Exercise the read-only OWNER status entry point on an isolated checkout."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import owner_chat_preview as chat
from playlist_parts_manager import checksum
from test_channel_command_engine import SAMPLE


class OwnerChatStatusTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.header = b"#EXTM3U\n"
        self.playlist_path = self.root / chat.PLAYLIST.relative_to(chat.ROOT)
        self.parts = self.root / chat.PARTS_PATH
        self.parts.mkdir(parents=True)
        entries = []
        chunks = []
        for i, name in enumerate(("YEDEKLER", "ANA ARŞİV")):
            record = f'#EXTINF:-1 group-title="{name}",SAMPLE {i}\nhttps://example.test/{i}\n'.encode()
            filename = f"{i:04}.m3u"
            (self.parts / filename).write_bytes(record)
            chunks.append(record)
            entries.append({"file": filename, "group": name, "records": 1, "sha256": checksum(record)})
        self.playlist = self.header + b"".join(chunks)
        self.playlist_path.write_bytes(self.playlist)
        (self.parts / "manifest.json").write_text(json.dumps({
            "version": 1, "source_sha256": checksum(self.playlist), "header_hex": self.header.hex(), "total_records": 2, "entries": entries
        }), encoding="utf-8")
        self.ledger = self.root / "v2/tasks/state.json"
        self.ledger.parent.mkdir(parents=True)
        self.ledger.write_text(json.dumps({
            "current_main_playlist": {"records": 999, "parts": 99},
            chat.STATUS_LEDGER: {"tasks": [{"status": "pending"}]},
            chat.CURRENT_STATUS_LEDGER: {"work_item_count": 3, "items": [
                {"id": 1, "status": "pending"}, {"id": 2, "status": "locked"},
                {"id": 3, "status": "cancelled"},
            ]},
        }), encoding="utf-8")
        self.event = {
            "action": "created", "repository": {"full_name": chat.REPO},
            "issue": {"number": chat.ISSUE}, "sender": {"login": "Madsc55"},
            "comment": {"user": {"login": "Madsc55"}, "author_association": "OWNER",
                        "body": "/owner-status"},
        }

    def test_setup_receipts_match_both_markdown_ledgers(self):
        state = json.loads((chat.ROOT / "v2/tasks/state.json").read_text(encoding="utf-8"))
        note = (chat.ROOT / "DEVAM_NOTU.md").read_text(encoding="utf-8")
        order = (chat.ROOT / "v2/tasks/REMAINING_EXECUTION_ORDER.md").read_text(encoding="utf-8")
        checkpoint = state["setup_main_checkpoint"]
        result = chat.setup_evidence(state, note, order, checkpoint["playlist_sha256"])
        self.assertTrue(result["playlist_matches_checkpoint"])
        self.assertFalse(result["production_acceptance_inferred"])
        self.assertEqual(result["drive_independent_restore"], checkpoint["drive_independent_restore"])
        if checkpoint["drive_independent_restore"] == "blocked_missing_current_inputs":
            bad = dict(checkpoint, drive_input_evidence=dict(checkpoint["drive_input_evidence"], real_restore_performed=True))
            with self.assertRaises(ValueError):
                chat.setup_evidence({"setup_main_checkpoint": bad}, note, order, checkpoint["playlist_sha256"])
        self.assertFalse(chat.setup_evidence(state, note, order, "0"*64)["playlist_matches_checkpoint"])
        for bad_note, bad_order in ((note, ""), ("", order), (note+note, order)):
            with self.assertRaises(ValueError):
                chat.setup_evidence(state, bad_note, bad_order, "0"*64)
        import copy
        for key, value in (("source_live_acceptance", True), ("drive_independent_restore", "verified"),
                           ("reviewed_through", "0"*40), ("owner_1428", "closed"), ("final_905", "closed")):
            with self.assertRaises(ValueError):
                chat.setup_evidence({"setup_main_checkpoint": dict(checkpoint, **{key: value})},
                                    note, order, checkpoint["playlist_sha256"])
        duplicate = copy.deepcopy(state)
        first = next(iter(duplicate["setup_main_checkpoint"]["merged_prs"].values()))
        first["successful_pr_runs"] = checkpoint["successful_push_runs"]
        with self.assertRaises(ValueError):
            chat.setup_evidence(duplicate, note, order, checkpoint["playlist_sha256"])
        checkpoint["successful_push_runs"]["Offline CI"] += 1
        with self.assertRaises(ValueError):
            chat.setup_evidence(state, note, order, "0"*64)

    def test_status_uses_actual_files_not_historical_totals(self):
        with patch.object(chat, "ROOT", self.root):
            result = chat.handle(self.event)
        self.assertEqual(result["tasks_by_status"], {"pending": 1})
        self.assertEqual(result["task_ledger"], chat.STATUS_LEDGER)
        self.assertEqual(result["current_plan"], {
            "task_ledger": chat.CURRENT_STATUS_LEDGER, "recorded_items": 3,
            "recorded_status_counts": {"pending": 1, "locked": 1, "cancelled": 1},
            "production_acceptance_inferred": False,
        })
        self.assertEqual(result["playlist"], {
            "sha256": checksum(self.playlist), "records": 2, "parts": 2,
            "category_records": {"YEDEKLER": 1, "ANA ARŞİV": 1}, "device_verified": False,
        })
        self.assertEqual(self.playlist_path.read_bytes(), self.playlist)

    def test_official_nine_step_plan_reports_hold_and_rejects_drift(self):
        state=json.loads(self.ledger.read_text())
        plan={"official_order":list(range(1,10)),"setup_steps":list(range(1,7)),
              "live_steps_locked":[7,8,9],"channel_tests_enabled":False,"channel_search_enabled":False,
              "steps":[{"number":i,"status":"pending" if i<7 else "locked_until_separate_owner_release"} for i in range(1,10)]}
        state["owner_nine_step_plan_20261223"]=plan
        state["owner_scope_20261222"]={"channel_testing_on_hold":True}
        self.ledger.write_text(json.dumps(state))
        result=chat.owner_status(self.root)["official_plan"]
        self.assertTrue(result["channel_testing_held"])
        self.assertEqual(len(result["steps"]),9)
        self.assertEqual(result["live_steps_locked"],[7,8,9])
        self.assertFalse(result["production_acceptance_inferred"])
        plan["channel_tests_enabled"]=True
        self.ledger.write_text(json.dumps(state))
        with self.assertRaisesRegex(ValueError,"setup-first hold"):
            chat.owner_status(self.root)

    def test_duplicate_current_task_id_rejected(self):
        state = json.loads(self.ledger.read_text(encoding="utf-8"))
        state[chat.CURRENT_STATUS_LEDGER]["items"][2]["id"] = 2
        self.ledger.write_text(json.dumps(state), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Invalid current OWNER task ledger"):
            chat.owner_status(self.root)

    def test_mismatching_canonical_playlist_rejected(self):
        self.playlist_path.write_bytes(self.playlist.replace(b"SAMPLE", b"ALTERED"))
        with self.assertRaisesRegex(ValueError, "does not match"):
            chat.owner_status(self.root)

    def test_corrupt_part_rejected(self):
        (self.parts / "0000.m3u").write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "Part checksum mismatch"):
            chat.owner_status(self.root)

    def test_unauthenticated_event_cannot_reach_status(self):
        self.event["sender"]["login"] = "other-user"
        with patch.object(chat, "owner_status") as status:
            with self.assertRaisesRegex(ValueError, "Unexpected OWNER"):
                chat.handle(self.event)
        status.assert_not_called()



class OwnerChatOrderedPreviewTests(unittest.TestCase):
    def setUp(self):
        self.blob = hashlib.sha1(b"blob " + str(len(SAMPLE)).encode() + b"\0" + SAMPLE).hexdigest()
        self.first = {"action": "move", "source": "HABER", "target": "TÜRK ARŞİVİ",
                      "range": {"start": 2, "end": 2}}
        self.second = {"action": "move", "source": "TÜRK ARŞİVİ", "target": "HABER",
                       "channels": ["News B"]}
        self.request = {"expected_git_blob_sha": self.blob, "expected_sha256": checksum(SAMPLE),
                        "request": "OWNER_DIRECT_COMMAND: ordered preview fixture",
                        "commands": [self.first, self.second]}

    def event(self, body):
        return {"action": "created", "repository": {"full_name": chat.REPO},
                "issue": {"number": chat.ISSUE}, "sender": {"login": "Madsc55"},
                "comment": {"user": {"login": "Madsc55"}, "author_association": "OWNER",
                            "body": body}}

    def test_authenticated_preview_uses_intermediate_occurrence_and_never_stages(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "playlist.m3u"
            path.write_bytes(SAMPLE)
            with patch.object(chat, "PLAYLIST", path), patch.object(chat, "make_proposal") as propose:
                result = chat.handle(self.event(chat.PREFIX + json.dumps(self.request)))
                propose.assert_not_called()
            self.assertEqual(path.read_bytes(), SAMPLE)
        self.assertEqual(result["status"], "ORDERED_PREVIEW")
        self.assertEqual([x["step"] for x in result["steps"]], [1, 2])
        self.assertFalse(result["playlist_written"])
        self.assertFalse(result["proposal_pushed"])
        with self.assertRaises(ValueError):
            chat.preview_ordered(SAMPLE, {**self.request, "commands": [self.second, self.first]})

    def test_rejects_stale_invalid_or_mutating_form(self):
        for invalid in (
            {**self.request, "expected_git_blob_sha": "0" * 40},
            {**self.request, "expected_sha256": "0" * 64},
            {**self.request, "commands": [self.first]},
            {**self.request, "commands": [self.first] * 11},
            {**self.request, "commands": [self.first, {**self.second, "owner_override": True}]},
            {**self.request, "commands": [self.first, {**self.second, "action": "remove"}]},
            {**self.request, "commands": [self.first, {**self.second, "source": "YABANCI ARŞİVİ"}]},
            {**self.request, "commands": [self.first, {**self.second, "channels": [{"url": "https://example.invalid"}]}]},
        ):
            with self.subTest(request=invalid), self.assertRaises(ValueError):
                chat.preview_ordered(SAMPLE, invalid)
        with patch.object(chat, "make_proposal") as propose:
            with self.assertRaises(ValueError):
                chat.handle(self.event("/owner-propose " + json.dumps(self.request)), propose=True)
            propose.assert_not_called()

    def test_single_command_requires_bound_authorization_before_proposal(self):
        request = dict(self.first, expected_git_blob_sha=self.blob, request=self.request["request"])
        with patch.object(chat, "make_proposal") as propose:
            for change in ({"request": "OWNER_DIRECT_COMMAND:  "}, {"expected_git_blob_sha": 10**39},
                           {"expected_git_blob_sha": ""}, {"request": None}):
                event = self.event("/owner-propose " + json.dumps(dict(request, **change)))
                event["comment"]["id"] = 123
                with self.assertRaises(ValueError):
                    chat.handle(event, propose=True)
            propose.assert_not_called()

    def test_protected_category_spellings_never_reach_any_step(self):
        for name in ("YABANCI ARŞİVİ (15872)", "⚠️ ÇALIŞMAYANLAR (139)", "Yabancı Arşiv"):
            cmd = {**self.second, "source": name}
            with patch.object(chat, "operate") as operate:
                with self.assertRaisesRegex(ValueError, "Unsupported ordered OWNER preview command"):
                    chat.preview_ordered(SAMPLE, {**self.request, "commands": [self.first, cmd]})
                operate.assert_not_called()

    def test_duplicate_json_and_untrusted_event_do_not_reach_preview(self):
        event = self.event(chat.PREFIX + '{"commands":[],"commands":[]}')
        with self.assertRaisesRegex(ValueError, "Duplicate field"):
            chat.handle(event)
        event = self.event(chat.PREFIX + json.dumps(self.request))
        event["sender"]["login"] = "someone-else"
        with patch.object(chat, "preview_ordered") as preview:
            with self.assertRaisesRegex(ValueError, "Unexpected OWNER"):
                chat.handle(event)
            preview.assert_not_called()


def load_tests(loader, tests, pattern):
    """Include batch regressions in the existing explicit Offline CI test target."""
    from v2 import test_owner_batch_commands
    tests.addTests(loader.loadTestsFromModule(test_owner_batch_commands))
    from v2 import test_owner_rename_command
    tests.addTests(loader.loadTestsFromModule(test_owner_rename_command))
    from v2 import test_owner_logo_command
    tests.addTests(loader.loadTestsFromModule(test_owner_logo_command))
    from v2 import test_owner_url_command
    tests.addTests(loader.loadTestsFromModule(test_owner_url_command))
    from v2 import test_owner_evidence_access
    tests.addTests(loader.loadTestsFromModule(test_owner_evidence_access))
    return tests
