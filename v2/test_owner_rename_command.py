"""Offline regression for one explicit display-only OWNER rename."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import channel_command_engine as engine
import owner_chat_preview as chat
import owner_command_proposal as proposal
import main_actions_security_gate as gate
from playlist_parts_manager import category, checksum, split_records, verified_parts
from test_channel_command_engine import SAMPLE
from test_owner_batch_commands import blob, event, fixture_22, write_fixture, copy_step


def name_request(raw, source="HABER", position=1, new_name="  ışık   iletişim  "):
    _, groups, _ = engine.grouped(raw)
    record = groups[engine.key(source)][position-1]
    return {"action": "rename", "source": source, "position": position,
            "expected_name": engine.record_name(record),
            "expected_record_sha256": checksum(record),
            "expected_git_blob_sha": blob(raw),
            "new_name": new_name, "request": "OWNER_DIRECT_COMMAND: exact display name fixture"}


def bound(raw, request=None):
    return engine.bind_git_blob_revision(raw, chat.single_request(request or name_request(raw)))


def apply_fixture(root, raw, request):
    playlist, parts = write_fixture(root, raw)
    receipt = root / "receipt.json"
    status = root / "status.json"
    command = root / "request.json"
    command.write_text(json.dumps(request), encoding="utf-8")
    with patch.multiple(engine, PLAYLIST=playlist, PARTS=parts,
                        MANIFEST=parts / "manifest.json", AUTHORIZED=receipt,
                        STATUS_PATH=status), patch("sys.argv", [
                            "engine", "--request", str(command), "--apply"]):
        engine.run_cli()
    return playlist, parts, receipt


class OwnerRenameTests(unittest.TestCase):
    def test_exact_display_only_golden_and_existing_gate(self):
        raw = fixture_22().replace(
            b'#EXTINF:-1 group-title="' + "📺 HABER (73)".encode() + b'",News A\n',
            b'#EXTINF:-1 tvg-name="Existing tvg name" tvg-id="fixture-1" tvg-logo="https://sample.test/logo.png" group-title="'
            + "📺 HABER (73)".encode() + b'",News A\n')
        request = bound(raw)
        golden = raw.replace(b",News A\n", ",IŞIK İLETİŞİM\n".encode(), 1)
        result, statuses, report = engine.operate(raw, request, {"fixture": {"status": "unchecked"}})
        self.assertEqual(result, golden)
        self.assertEqual(statuses, {"fixture": {"status": "unchecked"}})
        self.assertEqual(report["before_total"], report["after_total"])
        self.assertEqual(report["selected"], ["News A"])
        self.assertNotIn(b"\r", result)
        with tempfile.TemporaryDirectory() as d:
            playlist, parts, receipt = apply_fixture(Path(d), raw, request)
            reconstructed, manifest = verified_parts(parts)
            self.assertEqual(playlist.read_bytes(), golden)
            self.assertEqual(reconstructed, golden)
            self.assertEqual(len(manifest["entries"]), 22)
            self.assertEqual(manifest["source_sha256"], checksum(raw))
            self.assertEqual(manifest["total_records"], len(split_records(raw)[1]))
            spec = json.loads(receipt.read_text())
            self.assertEqual(spec["operation"], "rename")
            self.assertTrue(gate.safe_owner_command_replay(raw, golden, spec))
            self.assertFalse(gate.safe_owner_command_replay(raw, golden + b"\n", spec))
            self.assertFalse(gate.safe_owner_command_replay(raw, golden,
                {**spec, "command": {**spec["command"], "expected_record_sha256": "0"*64}}))
            self.assertEqual(spec["result_sha256"], checksum(golden))

    def test_idempotent_exact_occurrence_and_stale_replay(self):
        request = bound(SAMPLE)
        one, _, _ = engine.operate(SAMPLE, request)
        two, _, _ = engine.operate(SAMPLE, request)
        self.assertEqual(one, two)
        with self.assertRaises(ValueError):
            engine.operate(one, request)
        no_op = bound(one, name_request(one, new_name="IŞIK İLETİŞİM"))
        result, _, report = engine.operate(one, no_op)
        self.assertEqual(result, one)
        self.assertEqual(report["before_total"], report["after_total"])
        self.assertEqual(len(split_records(one)[1]), len(split_records(SAMPLE)[1]))

    def test_manual_favorite_rename_does_not_change_other_copy(self):
        raw, _, _ = engine.operate(SAMPLE, {**copy_step(), "expected_sha256": checksum(SAMPLE)})
        request = bound(raw, name_request(raw, "FAVORİLER 1", 2, "haber yeni"))
        updated, _, _ = engine.operate(raw, request)
        _, before, _ = engine.grouped(raw)
        _, after, _ = engine.grouped(updated)
        self.assertEqual(before[engine.key("HABER")], after[engine.key("HABER")])
        self.assertEqual(before[engine.key("FAVORİLER 1")][0], after[engine.key("FAVORİLER 1")][0])
        self.assertEqual(engine.record_name(after[engine.key("FAVORİLER 1")][1]), "HABER YENİ")

    def test_bad_evidence_does_not_write_playlist_receipt_or_parts(self):
        raw = fixture_22()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            playlist, parts = write_fixture(root, raw)
            before = {p.name: p.read_bytes() for p in parts.iterdir()}
            receipt = root / "receipt.json"
            status = root / "status.json"
            command = root / "request.json"
            valid = bound(raw)
            for bad in ({**valid, "expected_record_sha256": "0"*64},
                        {**valid, "expected_name": "wrong name"},
                        {**valid, "position": 2},
                        {**valid, "new_name": "https://sample.test/stream"},
                        {**valid, "new_name": "bad\nname"},
                        {**valid, "owner_override": False}):
                command.write_text(json.dumps(bad))
                with patch.multiple(engine, PLAYLIST=playlist, PARTS=parts,
                                    MANIFEST=parts / "manifest.json", AUTHORIZED=receipt,
                                    STATUS_PATH=status), patch("sys.argv", [
                                        "engine", "--request", str(command), "--apply"]):
                    with self.assertRaises(ValueError):
                        engine.run_cli()
                self.assertEqual(playlist.read_bytes(), raw)
                self.assertEqual(before, {p.name: p.read_bytes() for p in parts.iterdir()})
                self.assertFalse(receipt.exists())
                self.assertFalse(status.exists())

    def test_inactive_protected_or_excluded_record_fails_closed(self):
        for group in ("YEDEKLER", "ANA ARŞİV", "TÜRK ARŞİVİ", "YABANCI ARŞİVİ"):
            with self.subTest(group=group), self.assertRaises(ValueError):
                engine.operate(SAMPLE, bound(SAMPLE, name_request(SAMPLE, group)))
        raw = SAMPLE.replace(b",News A\n", b",RADIO NEWS\n", 1)
        with self.assertRaisesRegex(ValueError, "excluded"):
            engine.operate(raw, bound(raw))

    def test_chat_preview_and_proposal_only_use_single_verified_rename(self):
        request = name_request(SAMPLE)
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "playlist.m3u8"
            file.write_bytes(SAMPLE)
            payload = event(SAMPLE, request)
            payload["comment"]["body"] = "/owner-preview " + json.dumps(request)
            with patch.object(chat, "PLAYLIST", file):
                result = chat.handle(payload)
            self.assertEqual(result["status"], "PREVIEW")
            self.assertEqual(result["before_total"], result["after_total"])
            self.assertEqual(file.read_bytes(), SAMPLE)
        with patch.object(chat, "make_proposal", return_value={"status": "BRANCH_PUSHED"}) as push:
            chat.handle(event(SAMPLE, request), propose=True)
            push.assert_called_once_with(chat.ROOT, {**request, "owner_override": True},
                                         proposal_branch="owner/ibo-chat-123")
        for bad in ({**request, "url": "https://sample.test/replacement"},
                    {**request, "tvg-logo": "https://sample.test/logo"},
                    {**request, "expected_record_sha256": None}):
            with patch.object(chat, "make_proposal") as push:
                with self.assertRaises(ValueError):
                    chat.handle(event(SAMPLE, bad), propose=True)
                push.assert_not_called()

    def test_unauthorized_schedule_and_direct_publish_rejected(self):
        request = name_request(SAMPLE)
        for field in ("sender", "schedule", "issue"):
            payload = event(SAMPLE, request)
            if field == "sender":
                payload["sender"]["login"] = "not-owner"
            elif field == "schedule":
                payload["action"] = "schedule"
            else:
                payload["issue"]["number"] = 905
            with patch.object(chat, "make_proposal") as push:
                with self.assertRaises(ValueError):
                    chat.handle(payload, propose=True)
                push.assert_not_called()
        with patch.object(proposal, "run") as git:
            with self.assertRaisesRegex(ValueError, "isolated chat"):
                proposal.make_proposal(".", bound(SAMPLE), submit=True)
            git.assert_not_called()


if __name__ == "__main__":
    unittest.main()
