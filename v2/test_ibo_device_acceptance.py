import copy
import hashlib
import unittest

from ibo_device_acceptance import validate_category_report, validate_report

def fixture():
    return {
        "schema_version": 1,
        "session_id": "manual-session-001",
        "tested_at": "2026-11-21T09:00:00+01:00",
        "device_model": "user-reported-device",
        "player_app_version": "user-reported-version",
        "playlist_url": "https://raw.githubusercontent.com/Madsc55/MADSC55-TV-V2/main/MADSC55_TV_IBO_CALISANLAR_TEST.m3u8",
        "playlist_sha256": "a" * 64,
        "ui_checks": {
            "playlist_loaded": True,
            "categories_visible": True,
            "yedekler_visible": True,
            "favorites_visible": True,
            "epg_visible": True,
        },
        "channel_results": [{
            "channel_id": "user-confirmed-exact-channel-id",
            "entry_sha256": "b" * 64,
            "video_observed": True,
            "audio_observed": True,
            "observed_seconds": 30,
            "evidence_refs": ["user-provided-evidence-1"],
        }],
        "errors": [],
        "evidence_refs": ["user-provided-session-evidence"],
    }

class DeviceEvidenceTests(unittest.TestCase):
    def test_complete_evidence_never_auto_accepts_production(self):
        result = validate_report(fixture())
        self.assertEqual(result["status"], "EVIDENCE_COMPLETE_REQUIRES_HUMAN_REVIEW")
        self.assertFalse(result["production_accepted"])
        self.assertFalse(result["device_playback_certified"])

    def test_failures_are_recorded_not_hidden(self):
        report = fixture()
        report["channel_results"][0]["audio_observed"] = False
        report["errors"] = ["No audio on tested channel"]
        result = validate_report(report)
        self.assertEqual(result["status"], "EVIDENCE_RECORDED_WITH_FAILURES")
        self.assertEqual(result["errors_recorded"], 1)
        self.assertFalse(result["production_accepted"])

    def test_rejects_wrong_playlist_and_invalid_digest(self):
        for key, value in (("playlist_url", "https://example.invalid/list.m3u"),
                           ("playlist_sha256", "not-a-digest")):
            report = fixture()
            report[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_report(report)

    def test_requires_timezone_aware_timestamp(self):
        report = fixture()
        report["tested_at"] = "2026-11-21T09:00:00"
        with self.assertRaisesRegex(ValueError, "timezone"):
            validate_report(report)

    def test_rejects_duplicate_channel_identity(self):
        report = fixture()
        report["channel_results"].append(copy.deepcopy(report["channel_results"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_report(report)

    def test_requires_exact_ui_checks(self):
        report = fixture()
        del report["ui_checks"]["epg_visible"]
        with self.assertRaisesRegex(ValueError, "UI/category/EPG"):
            validate_report(report)

    def test_rejects_truthy_non_boolean_observations(self):
        report = fixture()
        report["channel_results"][0]["video_observed"] = "yes"
        with self.assertRaisesRegex(ValueError, "explicit booleans"):
            validate_report(report)

    def test_rejects_unexpected_fields_that_could_smuggle_raw_streams(self):
        report = fixture()
        report["stream_url"] = "https://example.invalid/live"
        with self.assertRaisesRegex(ValueError, "unexpected"):
            validate_report(report)

class CategoryReadbackTests(unittest.TestCase):
    def setUp(self):
        self.raw = (b'#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER (1)",One\nhttps://example.invalid/1\n'
                    b'#EXTINF:-1 group-title="HABER (1)",Two\nhttps://example.invalid/2\n')
        self.report = fixture()
        del self.report["channel_results"]
        del self.report["ui_checks"]["favorites_visible"]
        del self.report["ui_checks"]["epg_visible"]
        self.report.update(schema_version=2, playlist_sha256=hashlib.sha256(self.raw).hexdigest(),
                           category_counts={"YEDEKLER": 1, "HABER": 1})

    def test_complete_readback_needs_neither_playback_nor_epg_and_cannot_accept_production(self):
        result = validate_category_report(self.report, self.raw)
        self.assertEqual(result["status"], "CATEGORY_COUNTS_MATCH_REQUIRES_HUMAN_REVIEW")
        self.assertEqual(result["category_observation"]["status"], "FULL_INVENTORY_COUNT_MATCH")
        for key in ("production_accepted", "device_payload_digest_verified", "device_playback_certified",
                    "epg_tested", "favorites_interaction_tested", "player_cache_cause_verified"):
            self.assertFalse(result[key], key)

    def test_partial_and_stale_observations_do_not_pass(self):
        del self.report["category_counts"]["HABER"]
        self.assertEqual(validate_category_report(self.report, self.raw)["status"], "PARTIAL_CATEGORY_MATCH")
        self.assertEqual(validate_category_report(self.report, self.raw + b"\n")["status"],
                         "STALE_PLAYLIST_SHA256")

    def test_errors_and_invisible_categories_do_not_pass(self):
        self.report["ui_checks"]["categories_visible"] = False
        self.assertEqual(validate_category_report(self.report, self.raw)["status"],
                         "CATEGORY_READBACK_RECORDED_WITH_FAILURES")

    def test_schema_cannot_mix_legacy_playback_data_into_category_only_report(self):
        self.report["channel_results"] = fixture()["channel_results"]
        with self.assertRaisesRegex(ValueError, "unexpected"):
            validate_category_report(self.report, self.raw)


if __name__ == "__main__":
    unittest.main()


class FavoriteReadbackTests(unittest.TestCase):
    def test_revision_and_collision_bindings(self):
        from v2.ibo_device_acceptance import validate_favorite_evidence
        from v2.package_d_ibo_acceptance import inventory
        raw = (b'#EXTM3U\n#EXTINF:-1 tvg-id="same" group-title="A (2)",ONE\nhttps://example.invalid/1\n'
               b'#EXTINF:-1 tvg-id="same" group-title="A (2)",TWO\nhttps://example.invalid/2\n')
        group, = inventory(raw)["item53"]["collision_review"]
        evidence = b"synthetic observation"
        ref = hashlib.sha256(evidence).hexdigest()
        report = fixture()
        del report["channel_results"]
        del report["ui_checks"]
        report.update(schema_version=3, playlist_sha256=hashlib.sha256(raw).hexdigest(),
                      evidence_refs=[ref], collision_observations=[{
                          "group_sha256": group["tvg_id_sha256"],
                          "records": [{k: row[k] for k in ("ordinal", "record_sha256")} for row in group["records"]],
                          "distinct_favorites_observed": True, "persisted_after_reload": True,
                          "evidence_refs": [ref]}])
        result = validate_favorite_evidence(report, raw, read_evidence=lambda _: evidence)
        self.assertTrue(result["coverage_complete"])
        self.assertFalse(result["production_accepted"])
        self.assertFalse(result["epg_tested"])
        with self.assertRaises(ValueError):
            validate_favorite_evidence(report, raw+b"\n", read_evidence=lambda _: evidence)
        with self.assertRaises(ValueError):
            validate_favorite_evidence(report, raw, read_evidence=lambda _: b"wrong")
        report["collision_observations"][0]["records"].pop()
        with self.assertRaises(ValueError):
            validate_favorite_evidence(report, raw, read_evidence=lambda _: evidence)
