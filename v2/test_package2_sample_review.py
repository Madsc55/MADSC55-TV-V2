import copy
import unittest

from v2.package2_sample_review import audit, sample_review
from v2.test_package_a_receipt_comparison import receipt


def measured(height=1080, bitrate=900000, fps=25):
    row = receipt()
    for i, attempt in enumerate(row["results"][0]["attempts"]):
        attempt["media_observation"] = {"status": "SAMPLE_OBSERVED", "sample": {
            "sample_sha256": str(i + 1) * 64,
            "sample_quality": {"full_sample": True, "audio": True, "video": True,
                               "decoder_returncode": 0, "quality_flags": []},
            "measurements": {"width": 1920, "height": height, "video_bitrate": bitrate,
                             "bitrate_method": "video_packet_bytes_per_observed_second",
                             "fps": fps},
        }}
    return row


class SampleReviewTests(unittest.TestCase):
    def test_defects_disqualify_even_partial_samples(self):
        for flag in ("BLACK_INTERVAL", "FREEZE_INTERVAL", "SILENCE_INTERVAL"):
            with self.subTest(flag=flag):
                result = measured()["results"][0]
                quality = result["attempts"][1]["media_observation"]["sample"]["sample_quality"]
                quality.update(full_sample=False, quality_flags=[flag])
                self.assertEqual(sample_review(result["records"][0], result["attempts"]),
                                 ("DEFECT_OBSERVED", (flag,), None))

    def test_missing_quality_measurements_do_not_rank(self):
        for field in ("duplicate", "partial", "fps", "bitrate"):
            with self.subTest(field=field):
                result = measured()["results"][0]
                sample = result["attempts"][1]["media_observation"]["sample"]
                if field == "duplicate":
                    sample["sample_sha256"] = "1" * 64
                elif field == "partial":
                    sample["sample_quality"]["full_sample"] = False
                elif field == "fps":
                    sample["measurements"]["fps"] = float("nan")
                else:
                    sample["measurements"]["bitrate_method"] = "reported"
                self.assertEqual(sample_review(result["records"][0], result["attempts"])[0],
                                 "INSUFFICIENT_QUALITY_EVIDENCE")

    def test_conservative_measured_sample(self):
        result = measured(1080, 900000, 30)["results"][0]
        m = result["attempts"][1]["media_observation"]["sample"]["measurements"]
        m.update(height=720, video_bitrate=800000, fps=25)
        self.assertEqual(sample_review(result["records"][0], result["attempts"]),
                         ("MEASURED_CANDIDATE", (), (2, 800000, 25)))

    def test_reuses_prior_av_and_rejects_rebinding(self):
        old = receipt(audio=False)
        new = measured()
        result = audit([old, new])
        self.assertEqual(result["decisions"]["ACTIVE"], {"PRIOR_AV_UNCONFIRMED": 1})
        self.assertFalse(result["publication_authorized"])
        wrong = copy.deepcopy(new)
        wrong["results"][0]["url_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "identities"):
            audit([old, wrong])

    def test_mpts_excluded_even_with_full_samples(self):
        result = measured()["results"][0]
        result["records"][0]["program_number"] = 2
        self.assertEqual(sample_review(result["records"][0], result["attempts"]),
                         ("PROGRAM_OUT_OF_SCOPE", (), None))
