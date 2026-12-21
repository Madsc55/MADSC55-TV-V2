"""Offline tests for the fail-closed URL request preflight (publication not enabled)."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import channel_command_engine as engine
import owner_chat_preview as chat
import owner_command_proposal as proposal
import main_actions_security_gate as gate
from playlist_parts_manager import checksum
from test_channel_command_engine import SAMPLE
from test_owner_batch_commands import blob, event, fixture_22, write_fixture


def request(raw, source="HABER", position=1, new_url="https://sample.test/new"):
    _, groups, _ = engine.grouped(raw)
    record = groups[engine.key(source)][position - 1]
    return {"action": "url", "source": source, "position": position,
            "expected_name": engine.record_name(record),
            "expected_record_sha256": checksum(record),
            "expected_git_blob_sha": blob(raw), "new_url": new_url,
            "request": "OWNER_DIRECT_COMMAND: URL offline fixture"}


def bound(raw, command=None):
    return engine.bind_git_blob_revision(raw, chat.single_request(command or request(raw)))


class OwnerURLPreflightTests(unittest.TestCase):
    def test_unique_valid_url_still_rejected_without_evidence(self):
        raw = SAMPLE
        command = bound(raw)
        with patch("socket.getaddrinfo", side_effect=AssertionError("network forbidden")), \
                patch("socket.create_connection", side_effect=AssertionError("network forbidden")):
            for _ in range(2):
                with self.assertRaisesRegex(ValueError, "Doğrulanmış kanal kimliği ve arşiv kanıtı yok"):
                    engine.operate(raw, command)
        with self.assertRaisesRegex(ValueError, "Doğrulanmış kanal kimliği ve arşiv kanıtı yok"):
            engine.operate(raw, bound(raw, request(raw, new_url="https://sample.test/n1")))

    def test_duplicate_urls_across_all_categories(self):
        for address in ("https://sample.test/n2", "https://SAMPLE.TEST:443/1",
                        "https://sample.test/a", "https://sample.test/t",
                        "https://sample.test/x", "https://sample.test/f"):
            with self.subTest(address=address), self.assertRaisesRegex(ValueError, "Mükerrer"):
                engine.operate(SAMPLE, bound(SAMPLE, request(SAMPLE, new_url=address)))

    def test_invalid_url_and_protected_scope_rejected(self):
        for url in (None, "", "ftp://sample.test/new", "https://",
                    "https://sample.test/a https://sample.test/b",
                    "https://user:pass@sample.test/a", "https://sample.test/a#b",
                    "https://sample.test/a\n", "https://sample.test/a\\b"):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "one valid HTTP"):
                engine.operate(SAMPLE, bound(SAMPLE, request(SAMPLE, new_url=url)))
        for group in ("YEDEKLER", "ANA ARŞİV", "TÜRK ARŞİVİ", "YABANCI ARŞİVİ"):
            with self.subTest(group=group), self.assertRaisesRegex(ValueError, "active category"):
                engine.operate(SAMPLE, bound(SAMPLE, request(SAMPLE, group)))

    def test_evidence_locks_and_injected_proof_rejected(self):
        for command in ({**bound(SAMPLE), "expected_record_sha256": "0"*64},
                        {**bound(SAMPLE), "expected_name": "Wrong"},
                        {**bound(SAMPLE), "owner_override": False},
                        {**bound(SAMPLE), "identity_verified": True},
                        {**bound(SAMPLE), "archives_verified": True}):
            with self.assertRaises(ValueError):
                engine.operate(SAMPLE, command)
        changed = SAMPLE.replace(b",News A\n", b",News A EDITED\n", 1)
        with self.assertRaises(ValueError):
            engine.operate(changed, bound(SAMPLE))
        for field in ("identity_verified", "archives_verified", "archive_proof"):
            with self.assertRaises(ValueError):
                chat.single_request({**request(SAMPLE), field: True})

    def test_cli_rejection_no_playlist_parts_manifest_receipt_or_status_write(self):
        raw = fixture_22()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            playlist, parts = write_fixture(root, raw)
            files = {p.name: p.read_bytes() for p in parts.iterdir()}
            receipt, status, command = (root / p for p in ("receipt.json", "status.json", "request.json"))
            for spec in (bound(raw), bound(raw, request(raw, new_url="https://sample.test/n2"))):
                command.write_text(json.dumps(spec), encoding="utf-8")
                with patch.multiple(engine, PLAYLIST=playlist, PARTS=parts,
                                    MANIFEST=parts / "manifest.json", AUTHORIZED=receipt,
                                    STATUS_PATH=status), patch("sys.argv", [
                                        "engine", "--request", str(command), "--apply"]):
                    with self.assertRaises(ValueError):
                        engine.run_cli()
                self.assertEqual(playlist.read_bytes(), raw)
                self.assertEqual(files, {p.name: p.read_bytes() for p in parts.iterdir()})
                self.assertFalse(receipt.exists())
                self.assertFalse(status.exists())

    def test_gate_rejects_forged_url_mutation(self):
        command = bound(SAMPLE)
        candidate = SAMPLE.replace(b"https://sample.test/n1\n", b"https://sample.test/new\n", 1)
        spec = {"base_sha256": checksum(SAMPLE), "result_sha256": checksum(candidate),
                "operation": "metadata", "request": command["request"],
                "owner_override": True, "channels": ["News A"], "command": command}
        self.assertFalse(gate.safe_owner_command_replay(SAMPLE, candidate, spec))

    def test_chat_denies_unauthorized_scheduled_and_injected_proof(self):
        req = request(SAMPLE)
        for field in ("sender", "schedule", "proof", "issue"):
            payload = event(SAMPLE, req)
            if field == "sender":
                payload["sender"]["login"] = "not-owner"
            elif field == "schedule":
                payload["action"] = "schedule"
            elif field == "issue":
                payload["issue"]["number"] = 905
            else:
                payload["comment"]["body"] = "/owner-propose " + json.dumps({**req, "archive_proof": True})
            with patch.object(chat, "make_proposal") as push:
                with self.assertRaises(ValueError):
                    chat.handle(payload, propose=True)
                push.assert_not_called()

    def test_chat_preview_and_direct_submit_rejected(self):
        req = request(SAMPLE)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "playlist.m3u8"
            path.write_bytes(SAMPLE)
            payload = event(SAMPLE, req)
            payload["comment"]["body"] = "/owner-preview " + json.dumps(req)
            with patch.object(chat, "PLAYLIST", path):
                with self.assertRaisesRegex(ValueError, "Doğrulanmış kanal kimliği ve arşiv kanıtı yok"):
                    chat.handle(payload)
            self.assertEqual(path.read_bytes(), SAMPLE)
        with patch.object(proposal, "run") as git:
            with self.assertRaisesRegex(ValueError, "isolated chat"):
                proposal.make_proposal(".", bound(SAMPLE), submit=True)
            git.assert_not_called()


if __name__ == "__main__":
    unittest.main()
