"""Offline regression tests for the pinned OWNER restoration."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from v2.recover_1526 import NAMES, DIRECTORY, read_pinned, require_fresh
from v2.stream_health_job import snapshot_documents


class RecoveryTests(unittest.TestCase):
    def test_pinned_sources(self):
        docs = snapshot_documents(Path(__file__).resolve().parents[1])
        self.assertEqual([docs[k][1] for k in NAMES[:2]], [257, 23])

    def test_no_replacement_even_partial(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            require_fresh(root, {})
            for name in NAMES:
                for suffix in ("_SHA256", "_B64"):
                    with self.assertRaises(ValueError):
                        require_fresh(root, {name + suffix: "partial"})
            (root / DIRECTORY).mkdir(parents=True)
            with self.assertRaises(ValueError):
                require_fresh(root, {})

    def test_pins_and_symlinks(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d).resolve()
            pin = hashlib.sha256(b"record").hexdigest()
            path = folder / "test.enc"
            path.write_bytes(b"record")
            self.assertEqual(read_pinned(folder, path.name, pin), b"record")
            (folder / "link.enc").symlink_to(path)
            with self.assertRaises(ValueError):
                read_pinned(folder, "link.enc", pin)
            path.write_bytes(b"tamper")
            with self.assertRaises(ValueError):
                read_pinned(folder, path.name, pin)
