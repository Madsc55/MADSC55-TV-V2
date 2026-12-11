import json
import tempfile
import unittest
from pathlib import Path
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.package5_archive_ibo import digest
from v2.priority56_readonly_acceptance import isolated_pair_receipt, ibo_receipt

class Priority56Tests(unittest.TestCase):
    def test_isolated_pair_and_tamper(self):
        secret = "synthetic-fixture-only"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources, copies, expected = {}, {}, {}
            for kind, schema in (("DELETED_BROKEN_ARCHIVE", 1), ("DEDUP_ARCHIVE", SCHEMA)):
                blob = encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), secret)
                sources[kind] = root / (kind + ".source")
                copies[kind] = root / (kind + ".copy")
                sources[kind].write_bytes(blob)
                copies[kind].write_bytes(blob)
                expected[kind] = digest(blob)
            result = isolated_pair_receipt(sources, copies, expected, secret)
            self.assertTrue(result["private_readback_verified"])
            self.assertFalse(result["external_storage_verified"])
            for kind in sources:
                self.assertEqual(digest(sources[kind].read_bytes()), expected[kind])
            copies["DEDUP_ARCHIVE"].write_bytes(b"bad")
            with self.assertRaises(ValueError):
                isolated_pair_receipt(sources, copies, expected, secret)

    def test_ibo_collision_and_favorite_plan_only(self):
        raw = b'#EXTM3U\n#EXTINF:-1 tvg-id="same" group-title="A (2)",ONE\nhttps://example.invalid/1\n#EXTINF:-1 tvg-id="same" group-title="A (2)",TWO\nhttps://example.invalid/2\n'
        first = dict(tvg_id="same", country="TR", channel_identity="fixture",
                     identity_evidence_verified=True, primary=True, url="https://example.invalid/1")
        second = dict(first, primary=False, url="https://example.invalid/2")
        result = ibo_receipt(raw, favorite_rows=[first, second])
        self.assertEqual(result["item52"]["physical_records"], 2)
        self.assertEqual(result["item53"]["distinct_url_id_collision_groups"], 1)
        self.assertEqual(result["favorite_plan_change_count"], 1)
        self.assertFalse(result["favorites_device_verified"])
        self.assertFalse(result["epg_tested"])
        self.assertFalse(result["production_accepted"])
        with self.assertRaises(ValueError):
            ibo_receipt(raw, favorite_rows=[first])
        with self.assertRaises(ValueError):
            ibo_receipt(raw, favorite_rows=[first, dict(second, identity_evidence_verified=False)])
