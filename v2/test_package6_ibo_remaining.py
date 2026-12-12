import hashlib
import unittest
from unittest.mock import patch
from v2.ibo_package_acceptance import parse
from v2.ibo_import_visibility_audit import audit, compare_observation
from v2.package_d_ibo_acceptance import physical_inventory, prepare_bound_packages, TARGETS
from v2.playlist_parts_manager import PLAYLIST, PARTS
from v2.test_ibo_package_acceptance import fixture


class PackageSixTests(unittest.TestCase):
    def test_comma_in_name(self):
        raw = '#EXTM3U\n#EXTINF:-1 tvg-name="News, morning",NEWS,\nhttps://example.invalid/a\n'
        self.assertEqual(len(parse(raw)), 1)
        with self.assertRaises(ValueError):
            parse(raw.replace('NEWS,\n', ' \n'))

    def test_693_ambiguous_metadata(self):
        raw = (b'#EXTM3U\n#EXTINF:-1 tvg-id="same" group-title="HABER (1)",A\nhttps://example.invalid/a\n'
               b'#EXTINF:-1 tvg-id="same"group-title="BELGESEL (1)",B\nhttps://example.invalid/b\n')
        report = audit(raw)
        self.assertEqual(report["cross_category_tvg_id_review"]["groups"], 0)
        self.assertEqual(len(report["format_findings"]), 1)
        obs = compare_observation(raw, {"playlist_sha256": hashlib.sha256(raw).hexdigest(),
                                        "counts": {"HABER": 1, "BELGESEL": 0}})
        self.assertEqual(obs["device_observation"]["status"], "COUNT_MISMATCH")
        self.assertFalse(obs["player_count_cause_verified"])

    def test_three_package_handoff(self):
        text, evidence = fixture(2500)
        proof = b"synthetic AV evidence"
        digest = hashlib.sha256(proof).hexdigest()
        for row in evidence.values():
            row.update(video_sha256=digest, audio_sha256=digest)
        outputs = prepare_bound_packages(text.encode(), evidence, lambda _: proof)
        self.assertEqual(set(outputs), set(TARGETS))
        for target, result in outputs.items():
            self.assertEqual(result["receipt"]["records"], target)
            self.assertFalse(result["receipt"]["device_import_verified"])
            self.assertEqual(result["manifest"]["sha256"], hashlib.sha256(result["output"]).hexdigest())
        with self.assertRaises(ValueError):
            prepare_bound_packages(text.encode(), evidence, lambda _: b"bad proof")

    def test_physical_readonly(self):
        before = PLAYLIST.read_bytes()
        with patch("socket.getaddrinfo", side_effect=AssertionError("network forbidden")):
            result = physical_inventory(before, PARTS)
        self.assertEqual(result["item52"]["physical_records"],
                         sum(result["item52"]["physical_category_counts"].values()) +
                         result["item52"]["uncounted_records"])
        for target in TARGETS:
            self.assertTrue(result["item54"][str(target)]["exact_target"])
            self.assertFalse(result["item54"][str(target)]["device_import_verified"])
        self.assertFalse(result["production_accepted"])
        self.assertEqual(PLAYLIST.read_bytes(), before)
        with self.assertRaises(ValueError):
            physical_inventory(before + b"\n", PARTS)
