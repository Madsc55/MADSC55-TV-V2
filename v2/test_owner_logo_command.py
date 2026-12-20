"""Offline OWNER logo changes with pre-existing, revision-bound target identity proof."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import channel_command_engine as engine
import owner_chat_preview as chat
import owner_command_proposal as proposal
import main_actions_security_gate as gate
from playlist_parts_manager import checksum, split_records, verified_parts
from test_channel_command_engine import SAMPLE
from test_owner_batch_commands import blob, event, fixture_22, write_fixture, copy_step

NEW = "https://publisher.test/new.png"
OLD = "https://publisher.test/old.png"


def logo_fixture(raw=SAMPLE):
    return raw.replace(
        b'#EXTINF:-1 group-title="' + "📺 HABER (73)".encode() + b'",News A\n',
        b'#EXTINF:-1 tvg-name="Existing name" tvg-id="fixture-1" tvg-logo="' + OLD.encode()
        + b'" group-title="' + "📺 HABER (73)".encode() + b'",News A\n', 1)


def logo_request(raw, source="HABER", position=1, new_logo=NEW):
    _, groups, _ = engine.grouped(raw)
    record = groups[engine.key(source)][position-1]
    return {"action": "logo", "source": source, "position": position,
            "expected_name": engine.record_name(record),
            "expected_record_sha256": checksum(record),
            "expected_git_blob_sha": blob(raw), "new_logo": new_logo,
            "request": "OWNER_DIRECT_COMMAND: exact logo regression fixture"}


def bound(raw, request=None):
    return engine.bind_git_blob_revision(raw, chat.single_request(request or logo_request(raw)))


def registry(root, raw, *, country="TR", languages=None, empty=False):
    _, groups, _ = engine.grouped(raw)
    record = groups[engine.key("HABER")][0]
    entry = {
        "name": engine.record_name(record), "country": country,
        "languages": ["tr"] if languages is None else languages,
        "url_sha256": checksum(engine.record_url(record).encode()),
        "publisher_page": "https://publisher.test/channel",
        "logo_url": OLD, "logo_sha256": "a"*64,
        "evidence": "PUBLISHER_CONFIRMED_RECORD_AND_LOGO",
    }
    path = root / "approved.json"
    path.write_text(json.dumps({"version": 1, "records": {} if empty else {checksum(record): entry}}),
                    encoding="utf-8")
    return path


def cli_fixture(root, raw, request, *, fail=False):
    playlist, parts = write_fixture(root, raw)
    receipt, status, command = (root / n for n in ("receipt.json", "status.json", "request.json"))
    command.write_text(json.dumps(request), encoding="utf-8")
    before = {p.name: p.read_bytes() for p in parts.iterdir()}
    with patch.multiple(engine, PLAYLIST=playlist, PARTS=parts,
                        MANIFEST=parts / "manifest.json", AUTHORIZED=receipt,
                        STATUS_PATH=status), patch("sys.argv", [
                            "engine", "--request", str(command), "--apply"]):
        if fail:
            try:
                engine.run_cli()
            except ValueError:
                if (playlist.read_bytes() != raw or before != {p.name: p.read_bytes() for p in parts.iterdir()}
                        or receipt.exists() or status.exists()):
                    raise AssertionError("Rejected logo command wrote files")
                raise
            raise AssertionError("Expected rejection")
        engine.run_cli()
    return playlist, parts, receipt


class OwnerLogoTests(unittest.TestCase):
    def test_verified_identity_exact_logo_golden_and_existing_gate(self):
        raw = logo_fixture(fixture_22())
        golden = raw.replace(b'tvg-logo="' + OLD.encode() + b'"',
                             b'tvg-logo="' + NEW.encode() + b'"', 1)
        request = bound(raw)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.object(engine, "LOGO_IDENTITY_REGISTRY", registry(root, raw)), \
                    patch("socket.getaddrinfo", side_effect=AssertionError("network forbidden")), \
                    patch("socket.create_connection", side_effect=AssertionError("network forbidden")):
                result, statuses, report = engine.operate(raw, request, {"fixture": "unchanged"})
                self.assertEqual(result, golden)
                self.assertEqual(statuses, {"fixture": "unchanged"})
                self.assertEqual(report["before_total"], report["after_total"])
                self.assertNotIn(b"\r", result)
                playlist, parts, receipt = cli_fixture(root, raw, request)
                reconstructed, manifest = verified_parts(parts)
                self.assertEqual(playlist.read_bytes(), golden)
                self.assertEqual(reconstructed, golden)
                self.assertEqual(len(manifest["entries"]), 22)
                self.assertEqual(manifest["source_sha256"], checksum(raw))
                self.assertEqual(manifest["total_records"], len(split_records(raw)[1]))
                spec = json.loads(receipt.read_text())
                self.assertEqual(spec["operation"], "metadata")
                self.assertTrue(gate.safe_owner_command_replay(raw, golden, spec))
                self.assertFalse(gate.safe_owner_command_replay(raw, golden + b"\n", spec))
                self.assertFalse(gate.safe_owner_command_replay(raw, golden,
                    {**spec, "command": {**spec["command"], "expected_record_sha256": "0"*64}}))
                self.assertEqual(spec["result_sha256"], checksum(golden))

    def test_missing_identity_even_in_active_category_no_write(self):
        raw = logo_fixture(fixture_22())
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.object(engine, "LOGO_IDENTITY_REGISTRY", registry(root, raw, empty=True)):
                with self.assertRaisesRegex(ValueError, "Doğrulanmış kanal kimliği kanıtı yok"):
                    cli_fixture(root, raw, bound(raw), fail=True)

    def test_foreign_claim_and_foreign_registry_rejected(self):
        raw = logo_fixture().replace(b'tvg-id="fixture-1"', b'tvg-id="fixture-1" tvg-country="US" tvg-language="eng"', 1)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.object(engine, "LOGO_IDENTITY_REGISTRY", registry(root, raw)):
                with self.assertRaisesRegex(ValueError, "Doğrulanmış kanal kimliği kanıtı yok"):
                    engine.operate(raw, bound(raw))
            raw = logo_fixture()
            with patch.object(engine, "LOGO_IDENTITY_REGISTRY", registry(root, raw, country="US", languages=["eng"])):
                with self.assertRaisesRegex(ValueError, "Doğrulanmış kanal kimliği kanıtı yok"):
                    engine.operate(raw, bound(raw))

    def test_invalid_urls_rejected_without_fetch_or_writes(self):
        raw = logo_fixture()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.object(engine, "LOGO_IDENTITY_REGISTRY", registry(root, raw)):
                for value in (None, "", "http://publisher.test/a", "https://", "https://publisher.test/a https://other.test/b",
                              "https://publisher.test/a,https://other.test/b", "https://publisher.test/a\n",
                              "https://publisher.test/a\t", "https://publisher.test/a\u200b",
                              "https://publisher.test/a%0d", "https://user:pass@publisher.test/a",
                              "https://publisher.test/a\\b", 'https://publisher.test/a"',
                              "https://publisher.test/a|https://other.test/b", "https://bad..test/a",
                              "https://publisher.test:123/a"):
                    with self.subTest(value=value), self.assertRaisesRegex(ValueError, "one valid HTTPS"):
                        engine.operate(raw, bound(raw, logo_request(raw, new_logo=value)))

    def test_idempotent_stale_and_fresh_repeat(self):
        raw = logo_fixture()
        with tempfile.TemporaryDirectory() as d:
            with patch.object(engine, "LOGO_IDENTITY_REGISTRY", registry(Path(d), raw)):
                request = bound(raw)
                one, _, _ = engine.operate(raw, request)
                self.assertEqual(engine.operate(raw, request)[0], one)
                with self.assertRaises(ValueError):
                    engine.operate(one, request)
                self.assertEqual(engine.operate(one, bound(one))[0], one)

    def test_exact_favorite_copy_and_blank_logo_only(self):
        raw = logo_fixture()
        copied, _, _ = engine.operate(raw, {**copy_step(), "expected_sha256": checksum(raw)})
        with tempfile.TemporaryDirectory() as d:
            with patch.object(engine, "LOGO_IDENTITY_REGISTRY", registry(Path(d), raw)):
                result, _, _ = engine.operate(copied, bound(copied, logo_request(copied, "FAVORİLER 1", 2)))
                _, before, _ = engine.grouped(copied)
                _, after, _ = engine.grouped(result)
                self.assertEqual(before[engine.key("HABER")], after[engine.key("HABER")])
                self.assertEqual(before[engine.key("FAVORİLER 1")][0], after[engine.key("FAVORİLER 1")][0])
                self.assertIn(b'tvg-logo="' + NEW.encode() + b'"', after[engine.key("FAVORİLER 1")][1])
                blank = raw.replace(b'tvg-logo="' + OLD.encode() + b'"', b'tvg-logo=""', 1)
                self.assertEqual(engine.operate(blank, bound(blank))[0],
                                 blank.replace(b'tvg-logo=""', b'tvg-logo="' + NEW.encode() + b'"', 1))

    def test_protected_scope_and_missing_record_proof(self):
        raw = logo_fixture()
        with tempfile.TemporaryDirectory() as d:
            with patch.object(engine, "LOGO_IDENTITY_REGISTRY", registry(Path(d), raw)):
                for group in ("YEDEKLER", "ANA ARŞİV", "TÜRK ARŞİVİ", "YABANCI ARŞİVİ"):
                    with self.subTest(group=group), self.assertRaises(ValueError):
                        engine.operate(raw, bound(raw, logo_request(raw, group)))
                for request in ({**bound(raw), "expected_record_sha256": "0"*64},
                                {**bound(raw), "expected_name": "wrong"},
                                {**bound(raw), "owner_override": False}):
                    with self.assertRaises(ValueError):
                        engine.operate(raw, request)

    def test_chat_authorization_schedule_missing_proof_and_no_direct_publish(self):
        raw = logo_fixture()
        request = logo_request(raw)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "playlist.m3u8"
            path.write_bytes(raw)
            payload = event(raw, request)
            payload["comment"]["body"] = "/owner-preview " + json.dumps(request)
            with patch.object(chat, "PLAYLIST", path), patch.object(
                    engine, "LOGO_IDENTITY_REGISTRY", registry(Path(d), raw)):
                result = chat.handle(payload)
                self.assertEqual(result["status"], "PREVIEW")
                self.assertEqual(path.read_bytes(), raw)
            with patch.object(chat, "PLAYLIST", path), patch.object(
                    engine, "LOGO_IDENTITY_REGISTRY", registry(Path(d), raw, empty=True)):
                with self.assertRaisesRegex(ValueError, "Doğrulanmış kanal kimliği kanıtı yok"):
                    chat.handle(payload)
        with patch.object(chat, "make_proposal", return_value={"status": "BRANCH_PUSHED"}) as push:
            chat.handle(event(raw, request), propose=True)
            push.assert_called_once_with(chat.ROOT, {**request, "owner_override": True},
                                         proposal_branch="owner/ibo-chat-123")
        for field in ("sender", "schedule", "proof", "injected_proof"):
            payload = event(raw, request)
            if field == "sender":
                payload["sender"]["login"] = "not-owner"
            elif field == "schedule":
                payload["action"] = "schedule"
            elif field == "proof":
                payload["comment"]["body"] = "/owner-propose " + json.dumps({**request, "expected_record_sha256": None})
            else:
                payload["comment"]["body"] = "/owner-propose " + json.dumps({**request, "identity_verified": True})
            with patch.object(chat, "make_proposal") as push:
                with self.assertRaises(ValueError):
                    chat.handle(payload, propose=True)
                push.assert_not_called()
        with patch.object(proposal, "run") as git:
            with self.assertRaisesRegex(ValueError, "isolated chat"):
                proposal.make_proposal(".", bound(raw), submit=True)
            git.assert_not_called()


if __name__ == "__main__":
    unittest.main()
