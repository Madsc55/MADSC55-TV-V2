import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from v2.package_a_receipt_comparison import LOCKS, RECEIPT, compare, load_receipt


def receipt(*, audio=True, video=True):
    return dict.fromkeys(LOCKS, False) | {
        "playlist_sha256": "a" * 64, "selected_records": 1,
        "scope_results": {"active": {"records": 1}, "backups": {"records": 0}},
        "results": [{"url_sha256": "b" * 64,
                     "records": [{"position": 11, "category": "haber",
                                  "record_sha256": "c" * 64, "program_number": None}],
                     "attempts": [{"audio": audio, "video": video} for _ in range(2)]}],
    }


class ReceiptComparisonTests(unittest.TestCase):
    def test_exact_record_recovery_never_authorizes_publication(self):
        old, new = receipt(audio=False, video=False), receipt()
        result = compare(old, new)
        self.assertEqual(result["transitions"]["ACTIVE"], {"NO_AUDIO_OR_VIDEO->AUDIO_VIDEO": 1})
        self.assertFalse(result["publication_authorized"])
        self.assertFalse(result["permanent_failure_verified"])

    def test_rejects_rebind_to_other_revision_or_url(self):
        old = receipt()
        for key in ("playlist_sha256", "url_sha256", "record_sha256"):
            with self.subTest(key=key):
                new = copy.deepcopy(old)
                dest = {"playlist_sha256": new, "url_sha256": new["results"][0],
                        "record_sha256": new["results"][0]["records"][0]}[key]
                dest[key] = "d" * 64
                with self.assertRaises(ValueError):
                    compare(old, new)

    def test_rejects_duplicate_records(self):
        old = receipt()
        old["results"][0]["records"] *= 2
        with self.assertRaisesRegex(ValueError, "repeated"):
            compare(old, receipt())

    def test_locked_scope_required(self):
        old = receipt()
        old["foreign_archive_scanned"] = True
        with self.assertRaisesRegex(ValueError, "outside"):
            compare(old, receipt())

    def test_program_receipt_cannot_borrow_av_from_shared_url(self):
        d = receipt()
        row = d["results"][0]
        row["records"][0]["program_number"] = 2
        for attempt in row["attempts"]:
            attempt["multiprogram"] = True
            attempt["programs"] = [{"program_number": 1, "audio": True, "video": True}]
        self.assertEqual(compare(d, d)["transitions"]["ACTIVE"], {"UNVERIFIED->UNVERIFIED": 1})
        for attempt in row["attempts"]:
            attempt["programs"].append({"program_number": 2, "audio": False, "video": True})
        self.assertEqual(compare(d, d)["transitions"]["ACTIVE"], {"VIDEO_ONLY->VIDEO_ONLY": 1})

    def test_coverage_counts_distinct_samples_and_does_not_claim_uptime(self):
        old, new = receipt(), receipt()
        row = new["results"][0]
        observation = {"status": "SAMPLE_OBSERVED", "sample": {
            "sample_sha256": "e" * 64,
            "measurements": {"width": 1920, "height": 1080, "fps": 25,
                             "video_bitrate": 900000, "bitrate_method": "stream_reported"},
            "sample_quality": {"full_sample": True, "decoder_returncode": 0,
                               "quality_flags": ["FREEZE_INTERVAL"]}}}
        row["verified_turkish_subtitle_tracks"] = [0]
        for attempt in row["attempts"]:
            attempt["media_observation"] = copy.deepcopy(observation)
        coverage = compare(old, new)["latest_sample_coverage"]["ACTIVE"]
        self.assertEqual(coverage["resolution_observed"], 1)
        self.assertEqual(coverage["FREEZE_INTERVAL"], 1)
        self.assertNotIn("packet_bitrate_measured", coverage)
        self.assertNotIn("two_full_quality_samples", coverage)
        self.assertNotIn("turkish_subtitle_verified_in_samples", coverage)
        row["attempts"][1]["media_observation"]["sample"]["sample_sha256"] = "f" * 64
        result = compare(old, new)
        self.assertEqual(result["latest_sample_coverage"]["ACTIVE"]["two_full_quality_samples"], 1)
        self.assertFalse(result["continuous_playback_verified"])

    def test_rejects_publisher_evidence_for_different_record(self):
        old, new = receipt(), receipt()
        new["publisher_review"] = {"records": [{"position": 11, "record_sha256": "d" * 64,
                                                "status": "PUBLISHER_LABEL_AND_STREAM_MATCH"}]}
        with self.assertRaisesRegex(ValueError, "Publisher evidence"):
            compare(old, new)

    def test_zip_digest_and_exact_member_required(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "audit.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr(RECEIPT, json.dumps(receipt()))
            self.assertEqual(load_receipt(path, hashlib.sha256(path.read_bytes()).hexdigest()), receipt())
            with self.assertRaisesRegex(ValueError, "digest"):
                load_receipt(path, "1" * 64)
            with zipfile.ZipFile(path, "a") as archive:
                archive.writestr("other.json", "{}")
            with self.assertRaisesRegex(ValueError, "contents"):
                load_receipt(path, hashlib.sha256(path.read_bytes()).hexdigest())
