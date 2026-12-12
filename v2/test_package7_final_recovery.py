"""Offline recovery fault injection and pinned MAIN inventory acceptance."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from cryptography.exceptions import InvalidTag
from v2.package6_setup_security import save_recovery, recover_to_isolated_file, playlist_integrity
from v2.playlist_parts_manager import ROOT, checksum

class Package7FinalRecovery(unittest.TestCase):
    def setUp(self):
        for target in ("socket.socket.connect", "socket.getaddrinfo"):
            guard = patch(target, side_effect=AssertionError("Network forbidden"))
            guard.start()
            self.addCleanup(guard.stop)

    def test_interrupted_restore_retry_and_no_clobber(self):
        raw = b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/a\n"
        secret = "package7-isolated-fixture-only"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "setup-recovery.enc"
            destination = root / "setup-recovered.m3u8"
            receipt = save_recovery(raw, source, secret, checksum(raw))
            original = source.read_bytes()
            with patch("v2.secure_archive.os.link", side_effect=OSError("simulated interruption")):
                with self.assertRaises(OSError):
                    recover_to_isolated_file(source, destination, secret, receipt)
            self.assertFalse(destination.exists())
            self.assertEqual(list(root.glob(".v2-archive-*")), [])
            self.assertEqual(source.read_bytes(), original)
            with self.assertRaises(InvalidTag):
                recover_to_isolated_file(source, destination, "incorrect-fixture-secret", receipt)
            self.assertFalse(destination.exists())
            source.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
            with self.assertRaises(ValueError):
                recover_to_isolated_file(source, destination, secret, receipt)
            self.assertFalse(destination.exists())
            source.write_bytes(original)
            result = recover_to_isolated_file(source, destination, secret, receipt)
            self.assertEqual(result["restored_sha256"], checksum(raw))
            self.assertFalse(result["live_playlist_modified"])
            self.assertEqual(destination.read_bytes(), raw)
            with self.assertRaises(FileExistsError):
                recover_to_isolated_file(source, destination, secret, receipt)
            self.assertEqual(destination.read_bytes(), raw)
            self.assertEqual(source.read_bytes(), original)

    def test_current_main_inventory(self):
        report = playlist_integrity(ROOT)
        self.assertEqual(report["parts"], 22)
        self.assertFalse(report["playlist_modified"])
        # Historical baseline is checked when the checkout still has its digest;
        # later authorized playlist revisions retain the general integrity check.
        if report["playlist_sha256"] == "f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf":
            self.assertEqual(report["records"], 18157)

if __name__ == "__main__":
    unittest.main()
