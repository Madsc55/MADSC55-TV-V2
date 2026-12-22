"""Offline OWNER batch acceptance; all playlist writes are isolated fixtures."""
import hashlib
import json
from itertools import groupby
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import channel_command_engine as engine
import main_actions_security_gate as gate
import owner_chat_preview as chat
import owner_command_proposal as proposal
from playlist_parts_manager import category, checksum, logical, split_records, verified_parts
from test_channel_command_engine import SAMPLE


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def envelope(raw, commands):
    return {"commands": commands, "expected_git_blob_sha": blob(raw),
            "request": "OWNER_DIRECT_COMMAND: isolated regression fixture"}


def copy_step():
    return {"action": "copy", "source": "HABER", "target": "FAVORİLER 1",
            "channels": ["News A"]}


def move_step():
    return {"action": "move", "source": "HABER", "target": "TÜRK ARŞİVİ",
            "channels": ["News B"]}


def reorder_step():
    return {"action": "reorder", "source": "FAVORİLER 1",
            "range": {"start": 2, "end": 2}, "position": 1}


def canonical(raw, steps):
    return engine.bind_git_blob_revision(raw, chat.ordered_request(envelope(raw, steps)))


def event(raw, request):
    return {"action": "created", "repository": {"full_name": chat.REPO},
            "issue": {"number": 1428}, "sender": {"login": "Madsc55"},
            "comment": {"id": 123, "user": {"login": "Madsc55"},
                        "author_association": "OWNER",
                        "body": "/owner-propose " + json.dumps(request)}}


def fixture_22():
    return SAMPLE + b"".join(
        (f'#EXTINF:-1 group-title="Fixture {i} (1)",Extra {i}\n'
         f'https://sample.test/extra/{i}\n').encode() for i in range(16))


def write_fixture(root, raw):
    playlist = root / "playlist.m3u8"
    parts = root / "parts"
    parts.mkdir()
    payloads, manifest = engine.parts_for(raw, checksum(raw))
    for name, content in payloads.items():
        (parts / name).write_bytes(content)
    (parts / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    playlist.write_bytes(raw)
    return playlist, parts


def run_fixture_cli(root, raw, steps):
    playlist, parts = write_fixture(root, raw)
    command = canonical(raw, steps)
    request_file = root / "request.json"
    request_file.write_text(json.dumps(command), encoding="utf-8")
    auth = root / "receipt.json"
    status = root / "status.json"
    with patch.multiple(engine, PLAYLIST=playlist, PARTS=parts,
                        MANIFEST=parts / "manifest.json", AUTHORIZED=auth,
                        STATUS_PATH=status), patch("sys.argv", [
                            "channel_command_engine.py", "--request", str(request_file), "--apply"]):
        engine.run_cli()
    return playlist, parts, auth


class OwnerBatchTests(unittest.TestCase):
    def test_single_command_golden_bytes_and_parts(self):
        # Frozen legacy fixture semantics, independently assembled from original rows.
        header, rows = split_records(SAMPLE)
        favorite = "⭐ FAVORİLER 1 (2)".encode()
        copied = [rows[0].replace("⭐ FAVORİLER 1 (62)".encode(), favorite),
                  rows[1].replace("📺 HABER (73)".encode(), favorite), *rows[1:]]
        moved = [rows[0], rows[1].replace("📺 HABER (73)".encode(), "📺 HABER (1)".encode()),
                 *rows[3:8], rows[2].replace("📺 HABER (73)".encode(), "TÜRK ARŞİVİ (2)".encode()),
                 rows[8].replace("TÜRK ARŞİVİ (424)".encode(), "TÜRK ARŞİVİ (2)".encode()), rows[9]]
        reordered = [rows[0], rows[2], rows[1], *rows[3:]]
        commands = (copy_step(), move_step(),
                    {"action": "reorder", "source": "HABER",
                     "channels": ["News B"], "position": 1})
        for step, golden_rows in zip(commands, (copied, moved, reordered)):
            with self.subTest(action=step["action"]):
                result, _, _ = engine.operate(SAMPLE, {**step, "expected_sha256": checksum(SAMPLE)})
                golden = header + b"".join(golden_rows)
                self.assertEqual(result, golden)
                self.assertNotIn(b"\r", result)
                parts, manifest = engine.parts_for(result, checksum(SAMPLE))
                expected_parts, expected_entries = {}, []
                for i, (group, records) in enumerate(groupby(golden_rows, category)):
                    records = list(records)
                    payload = b"".join(records)
                    name = f"{i:04d}.m3u"
                    expected_parts[name] = payload
                    expected_entries.append({"file": name, "group": logical(group),
                                             "records": len(records), "sha256": checksum(payload)})
                self.assertEqual(parts, expected_parts)
                self.assertEqual(manifest, {"version": 1, "header_hex": header.hex(),
                    "source_sha256": checksum(SAMPLE), "total_records": len(golden_rows),
                    "entries": expected_entries})

    def test_atomic_real_fixture_apply_and_existing_gate_replay(self):
        raw = fixture_22()
        steps = [copy_step(), move_step(), reorder_step()]
        with tempfile.TemporaryDirectory() as tmp:
            playlist, parts, auth = run_fixture_cli(Path(tmp), raw, steps)
            result, manifest = verified_parts(parts)
            self.assertEqual(result, playlist.read_bytes())
            self.assertEqual(len(manifest["entries"]), 22)
            self.assertEqual(manifest["source_sha256"], checksum(raw))
            self.assertNotIn(b"\r", result)
            expected, _, report = engine.operate(raw, canonical(raw, steps))
            self.assertEqual(result, expected)
            receipt = json.loads(auth.read_text())
            self.assertEqual(receipt["operation"], "category")
            self.assertEqual(receipt["channels"], report["selected"])
            self.assertEqual(receipt["base_sha256"], checksum(raw))
            self.assertEqual(receipt["result_sha256"], checksum(result))
            self.assertTrue(gate.safe_owner_command_replay(raw, result, receipt))
            self.assertFalse(gate.safe_owner_command_replay(raw, result + b"\n", receipt))
            self.assertFalse(gate.safe_owner_command_replay(raw, result,
                             {**receipt, "channels": ["incorrect"]}))

    def test_invalid_second_step_cannot_write_any_file(self):
        raw = fixture_22()
        steps = [copy_step(), {**move_step(), "channels": ["missing fixture"]}]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist, parts = write_fixture(root, raw)
            before = {p.name: p.read_bytes() for p in parts.iterdir()}
            req = root / "request.json"
            req.write_text(json.dumps(canonical(raw, steps)))
            auth = root / "receipt.json"
            status = root / "status.json"
            with patch.multiple(engine, PLAYLIST=playlist, PARTS=parts,
                                MANIFEST=parts / "manifest.json", AUTHORIZED=auth,
                                STATUS_PATH=status), patch("sys.argv", [
                                    "engine", "--request", str(req), "--apply"]):
                with self.assertRaisesRegex(engine.BatchCommandError, "step 2 rejected"):
                    engine.run_cli()
            self.assertEqual(playlist.read_bytes(), raw)
            self.assertEqual(before, {p.name: p.read_bytes() for p in parts.iterdir()})
            self.assertFalse(auth.exists())
            self.assertFalse(status.exists())

    def test_unsupported_commands_rejected_before_proposal(self):
        for action in ("add", "delete", "remove", "edit", "rename", "logo", "url",
                       "category_reorder", "hide_category", "restore_category", "archive"):
            request = envelope(SAMPLE, [copy_step(), {**move_step(), "action": action}])
            with self.subTest(action=action), patch.object(chat, "make_proposal") as push:
                with self.assertRaisesRegex(ValueError, "Unsupported ordered"):
                    chat.handle(event(SAMPLE, request), propose=True)
                push.assert_not_called()

    def test_missing_revision_and_unauthorized_event_rejected(self):
        request = envelope(SAMPLE, [copy_step(), move_step()])
        for bad in ({**request, "expected_git_blob_sha": None}, {**request, "request": ""}):
            with patch.object(chat, "make_proposal") as push:
                with self.assertRaises(ValueError):
                    chat.handle(event(SAMPLE, bad), propose=True)
                push.assert_not_called()
        for change in ("sender", "schedule", "issue", "association"):
            payload = event(SAMPLE, request)
            if change == "sender":
                payload["sender"]["login"] = "other"
            elif change == "schedule":
                payload["action"] = "schedule"
            elif change == "issue":
                payload["issue"]["number"] = 905
            else:
                payload["comment"]["author_association"] = "MEMBER"
            with patch.object(chat, "make_proposal") as push:
                with self.assertRaises(ValueError):
                    chat.handle(payload, propose=True)
                push.assert_not_called()

    def test_authenticated_batch_routes_one_isolated_proposal(self):
        request = envelope(SAMPLE, [copy_step(), move_step()])
        with patch.object(chat, "make_proposal", return_value={"status": "BRANCH_PUSHED"}) as push:
            self.assertEqual(chat.handle(event(SAMPLE, request), propose=True)["status"], "BRANCH_PUSHED")
            push.assert_called_once_with(chat.ROOT, {**request, "action": "batch", "owner_override": True},
                                         proposal_branch="owner/ibo-chat-123")

    def test_chat_event_to_isolated_apply_and_gate_replay(self):
        raw = fixture_22()
        steps = [copy_step(), move_step(), reorder_step()]
        request = envelope(raw, steps)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            playlist, parts = write_fixture(root, raw)
            req, auth, status = root / "request.json", root / "receipt.json", root / "status.json"
            def isolated_proposal(_root, cmd, *, proposal_branch):
                self.assertEqual(proposal_branch, "owner/ibo-chat-123")
                bound, _report, expected_sha = proposal.preflight(playlist.read_bytes(), cmd)
                req.write_text(json.dumps(bound), encoding="utf-8")
                with patch.multiple(engine, PLAYLIST=playlist, PARTS=parts,
                                    MANIFEST=parts / "manifest.json", AUTHORIZED=auth,
                                    STATUS_PATH=status), patch("sys.argv", [
                                        "engine", "--request", str(req), "--apply"]):
                    engine.run_cli()
                rebuilt, manifest = verified_parts(parts)
                self.assertEqual(rebuilt, playlist.read_bytes())
                self.assertEqual(len(manifest["entries"]), 22)
                self.assertEqual(checksum(rebuilt), expected_sha)
                receipt = json.loads(auth.read_text())
                self.assertTrue(gate.safe_owner_command_replay(raw, rebuilt, receipt))
                return {"status": "ISOLATED_FIXTURE_VERIFIED", "result_sha256": expected_sha}
            with patch.object(chat, "make_proposal", side_effect=isolated_proposal) as submit:
                result = chat.handle(event(raw, request), propose=True)
                self.assertEqual(result["status"], "ISOLATED_FIXTURE_VERIFIED")
                frozen = playlist.read_bytes()
                with self.assertRaises(ValueError):
                    chat.handle(event(raw, request), propose=True)
                self.assertEqual(playlist.read_bytes(), frozen)
                self.assertEqual(submit.call_count, 2)

    def test_idempotent_replay_and_duplicate_url_rejection(self):
        command = canonical(SAMPLE, [copy_step(), copy_step()])
        first, _, _ = engine.operate(SAMPLE, command)
        second, _, _ = engine.operate(SAMPLE, command)
        self.assertEqual(first, second)
        self.assertEqual(sum(engine.record_url(row) == "https://sample.test/n1"
                             for row in split_records(first)[1]), 2)
        with self.assertRaises(ValueError):
            engine.operate(first, command)
        collision = SAMPLE.replace(b"https://sample.test/f\n", b"https://sample.test/n1\n")
        with self.assertRaisesRegex(engine.BatchCommandError, "step 1 rejected"):
            engine.operate(collision, canonical(collision, [copy_step(), move_step()]))

    def test_layout_rejects_changed_or_missing_part(self):
        raw = fixture_22()
        result, _, _ = engine.operate(raw, canonical(raw, [copy_step(), move_step()]))
        payloads, manifest = engine.parts_for(result, checksum(raw))
        engine.validate_batch_layout(raw, result, payloads, manifest)
        bad = dict(payloads)
        bad["0000.m3u"] += b"\n"
        with self.assertRaisesRegex(ValueError, "manifest mismatch"):
            engine.validate_batch_layout(raw, result, bad, manifest)
        with self.assertRaisesRegex(ValueError, "manifest mismatch"):
            engine.validate_batch_layout(raw, result, payloads,
                                         {**manifest, "entries": manifest["entries"][:-1]})

    def test_no_main_push_and_existing_workflow_hash_lock(self):
        command = canonical(SAMPLE, [copy_step(), move_step()])
        with patch.object(proposal, "run", return_value=next(iter(proposal.REMOTE_URLS))) as git:
            with self.assertRaisesRegex(ValueError, "Invalid chat proposal branch"):
                proposal.make_proposal(".", command, proposal_branch="main")
            git.assert_called_once()
        with patch.object(proposal, "run") as git:
            with self.assertRaisesRegex(ValueError, "isolated chat"):
                proposal.make_proposal(".", command, submit=True)
            git.assert_not_called()
        source = (chat.ROOT / ".github/workflows/owner-chat-preview.yml").read_text()
        self.assertEqual(gate.audit_one("owner-chat-preview.yml", source), [])
        for changed in (source + "\n", source.replace("  issue_comment:", "  schedule:\n    - cron: '0 * * * *'\n  issue_comment:")):
            self.assertEqual(gate.audit_one("owner-chat-preview.yml", changed),
                             ["OWNER_CHAT_PREVIEW_SCOPE_CHANGED"])


if __name__ == "__main__":
    unittest.main()
