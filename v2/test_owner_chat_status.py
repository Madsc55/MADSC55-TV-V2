"""Exercise the read-only OWNER status entry point on an isolated checkout."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import owner_chat_preview as chat
from playlist_parts_manager import checksum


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
            "header_hex": self.header.hex(), "total_records": 2, "entries": entries
        }), encoding="utf-8")
        ledger = self.root / "v2/tasks/state.json"
        ledger.parent.mkdir(parents=True)
        ledger.write_text(json.dumps({
            "current_main_playlist": {"records": 999, "parts": 99},
            chat.STATUS_LEDGER: {"tasks": [{"status": "pending"}]},
        }), encoding="utf-8")
        self.event = {
            "action": "created", "repository": {"full_name": chat.REPO},
            "issue": {"number": chat.ISSUE}, "sender": {"login": "Madsc55"},
            "comment": {"user": {"login": "Madsc55"}, "author_association": "OWNER",
                        "body": "/owner-status"},
        }

    def test_status_uses_actual_files_not_historical_totals(self):
        with patch.object(chat, "ROOT", self.root):
            result = chat.handle(self.event)
        self.assertEqual(result["tasks_by_status"], {"pending": 1})
        self.assertEqual(result["task_ledger"], chat.STATUS_LEDGER)
        self.assertEqual(result["playlist"], {
            "sha256": checksum(self.playlist), "records": 2, "parts": 2,
            "category_records": {"YEDEKLER": 1, "ANA ARŞİV": 1}, "device_verified": False,
        })
        self.assertEqual(self.playlist_path.read_bytes(), self.playlist)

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

