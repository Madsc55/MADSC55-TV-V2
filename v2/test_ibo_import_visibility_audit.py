#!/usr/bin/env python3
"""Offline tests for lossless IBO Player count visibility diagnostics."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from ibo_import_visibility_audit import audit, compare_observation, load_observation, main


def row(group, name, url):
    return ('#EXTINF:-1 group-title="' + group + '",' + name +
            '\n' + url + '\n').encode("utf-8")


class IboImportVisibilityTests(unittest.TestCase):
    def test_issue_693_counts_are_bound_to_the_snapshot_bytes(self):
        data = b"#EXTM3U\n" + b"".join(
            row("🌍 BELGESEL (19)", f"Channel {i}", f"https://example.org/{i}/a")
            for i in range(19)
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.m3u8"
            with patch("ibo_import_visibility_audit.NOV23_PLAYLIST_SHA256",
                       hashlib.sha256(data).hexdigest()), patch.object(
                    sys, "argv", ["audit", "--playlist", str(path), "--issue-693"]):
                for payload, expected in [(data, 18), (data.replace(b"/a\n", b"/b\n", 1), None)]:
                    with self.subTest(expected=expected):
                        path.write_bytes(payload)
                        output = io.StringIO()
                        with redirect_stdout(output):
                            main()
                        result = json.loads(output.getvalue())
                        group = result["categories"]["belgesel"]
                        self.assertEqual(group["reported_in_player"], expected)
                        self.assertEqual(group["unaccounted_player_records"],
                                         None if expected is None else 19 - expected)
                        self.assertEqual(result["issue_693"]["compared_to_this_file"],
                                         expected is not None)
                        self.assertEqual(path.read_bytes(), payload)

    def test_sha_bound_counts_cannot_be_reused_after_channel_move(self):
        old = b"#EXTM3U\n" + row("YEDEKLER (1)", "A", "https://example.org/a")
        new = (b"#EXTM3U\n" + row("YEDEKLER (2)", "A", "https://example.org/a") +
               row("YEDEKLER (2)", "B", "https://example.org/b"))
        observation = {"playlist_sha256": hashlib.sha256(old).hexdigest(),
                       "counts": {"YEDEKLER": 1}}
        self.assertTrue(compare_observation(old, observation)["device_observation"]["counts_match"])
        result = compare_observation(new, observation)
        self.assertEqual(result["device_observation"]["status"], "STALE_PLAYLIST_SHA256")
        self.assertEqual(result["device_observation"]["count_mismatches"], {})
        self.assertFalse(result["device_observation"]["compared_to_this_file"])
        self.assertIsNone(result["device_observation"]["counts_match"])
        self.assertIsNone(result["categories"]["yedekler"]["reported_in_player"])
        observation["playlist_sha256"] = hashlib.sha256(new).hexdigest()
        self.assertFalse(compare_observation(new, observation)["device_observation"]["counts_match"])

    def test_malformed_record_is_counted_and_isolated_by_hash(self):
        good = row("YEDEKLER (2)", "A", "https://example.org/a")
        bad = row("YEDEKLER (2)", "B", "https://example.org/b").replace(b",B", b",\xff")
        data = b"#EXTM3U\n" + good + bad
        result = audit(data)
        self.assertEqual(result["malformed_records"], [{
            "position": 2, "record_sha256": hashlib.sha256(bad).hexdigest(),
            "error": "INVALID_CHANNEL_RECORD",
        }])
        group = result["categories"]["yedekler"]
        self.assertEqual(group["file_records"], 2)
        self.assertTrue(group["header_matches_records"])
        self.assertEqual(group["parseable_records"], 1)
        self.assertEqual(group["malformed_records"], 1)
        self.assertEqual(group["repeated_urls_inside_category"], 0)

    def test_duplicate_json_keys_are_rejected_before_comparison(self):
        for value in ('{"counts": {}, "counts": {}}',
                      '{"counts": {"YEDEKLER": 1, "YEDEKLER": 2}}'):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "duplicate observation"):
                load_observation(value)

    def test_mismatch_reports_expected_and_observed_without_urls(self):
        data = b"#EXTM3U\n" + row("YEDEKLER (1)", "A", "https://example.org/a")
        sha = hashlib.sha256(data).hexdigest()
        result = compare_observation(data, {"playlist_sha256": sha,
                                           "counts": {"YEDEKLER": 0}})["device_observation"]
        self.assertEqual(result["status"], "COUNT_MISMATCH")
        self.assertEqual(result["observed_playlist_sha256"], sha)
        self.assertEqual(result["canonical_playlist_sha256"], sha)
        self.assertEqual(result["count_mismatches"], {
            "YEDEKLER": {"file_records": 1, "reported_in_player": 0, "difference": 1},
        })
        self.assertNotIn("example.org", json.dumps(result))

    def test_audit_rejects_duplicate_normalized_observation_keys(self):
        data = b"#EXTM3U\n" + row("YEDEKLER (1)", "A", "https://example.org/a")
        with self.assertRaises(ValueError):
            audit(data, {"YEDEKLER": 1, "yedekler": 2})

    def test_partial_category_suffix_is_not_header_match(self):
        data = (b"#EXTM3U\n" + row("YEDEKLER (2)", "A", "https://example.org/a")
                + row("YEDEKLER", "B", "https://example.org/b"))
        self.assertFalse(audit(data)["categories"]["yedekler"]["header_matches_records"])

    def test_archived_observation_distinguishes_file_movement_from_device_counts(self):
        old = (b'#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER (2)",One\nhttps://example.invalid/1\n'
               b'#EXTINF:-1 group-title="YEDEKLER (2)",Two\nhttps://example.invalid/2\n'
               b'#EXTINF:-1 group-title="HABER (1)",Three\nhttps://example.invalid/3\n')
        new = (old.replace(b'YEDEKLER (2)",One', b'YEDEKLER (1)",One')
               .replace(b'YEDEKLER (2)",Two', b'HABER (2)",Two')
               .replace(b'HABER (1)",Three', b'HABER (2)",Three'))
        observation = {"playlist_sha256": hashlib.sha256(old).hexdigest(),
                       "counts": {"YEDEKLER": 2, "HABER": 1}}
        result = compare_observation(new, observation, observed_playlist=old)
        self.assertEqual(result["device_observation"]["status"], "STALE_PLAYLIST_SHA256")
        self.assertIsNone(result["device_observation"]["full_inventory_counts_match"])
        comparison = result["observed_revision_comparison"]
        self.assertEqual(comparison["observation_status_against_its_own_file"], "FULL_INVENTORY_COUNT_MATCH")
        self.assertEqual(comparison["file_category_count_changes"], [
            {"category": "HABER", "observed_revision_records": 1, "current_revision_records": 2, "delta": 1},
            {"category": "YEDEKLER", "observed_revision_records": 2, "current_revision_records": 1, "delta": -1},
        ])
        self.assertFalse(comparison["counts_prove_current_device_import"])
        self.assertFalse(comparison["player_cache_cause_verified"])
        self.assertNotIn("example.invalid", json.dumps(comparison))
        with self.assertRaisesRegex(ValueError, "does not match the observation SHA-256"):
            compare_observation(new, observation, observed_playlist=new)

    def test_equal_counts_on_different_playlist_bytes_do_not_prove_device_import(self):
        old = b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/1\n'
        new = old.replace(b",One", b",ONE")
        observation = {"playlist_sha256": hashlib.sha256(old).hexdigest(), "counts": {"A": 1}}
        result = compare_observation(new, observation, observed_playlist=old)
        self.assertEqual(result["observed_revision_comparison"]["file_category_count_changes"], [])
        self.assertEqual(result["device_observation"]["status"], "STALE_PLAYLIST_SHA256")
        self.assertFalse(result["device_observation"]["device_payload_digest_verified"])

    def test_partial_device_counts_do_not_certify_full_inventory(self):
        data = (b"#EXTM3U\n" + row("YEDEKLER (1)", "A", "https://example.org/a") +
                row("BELGESEL (1)", "B", "https://example.org/b"))
        observation = {"playlist_sha256": hashlib.sha256(data).hexdigest(),
                       "counts": {"YEDEKLER": 1}}
        result = compare_observation(data, observation)["device_observation"]
        self.assertTrue(result["counts_match"])
        self.assertFalse(result["full_inventory_counts_match"])
        self.assertEqual(result["unreported_categories"], ["belgesel"])
        self.assertEqual(result["status"], "PARTIAL_CATEGORY_MATCH")
        observation["counts"]["BELGESEL"] = 1
        result = compare_observation(data, observation)["device_observation"]
        self.assertTrue(result["full_inventory_counts_match"])
        self.assertFalse(result["device_playback_certified"])

    def test_unknown_observed_category_does_not_pass_comparison(self):
        data = b"#EXTM3U\n" + row("YEDEKLER (1)", "A", "https://example.org/a")
        observation = {"playlist_sha256": hashlib.sha256(data).hexdigest(),
                       "counts": {"MISSING": 0}}
        result = compare_observation(data, observation)["device_observation"]
        self.assertEqual(result["unknown_categories"], ["missing"])
        self.assertFalse(result["counts_match"])


    def test_reports_player_mismatch_without_removing_any_record(self):
        data = (b"#EXTM3U\n"
                + row("⭐ FAVORİLER (1)", "Favourite", "https://example.org/one.m3u8")
                + row("🌍 BELGESEL (2)", "Documentary A", "https://example.org/one.m3u8")
                + row("🌍 BELGESEL (2)", "Documentary B", "https://example.org/two.m3u8")
                + row("🗂️ YEDEKLER (1)", "Backup", "https://example.org/three.m3u8"))
        before = data[:]
        report = audit(data, {"BELGESEL": 1, "YEDEKLER": 1})
        self.assertEqual(data, before)
        self.assertEqual(report["total_file_records"], 4)
        documentary = report["categories"]["belgesel"]
        self.assertEqual(documentary["file_records"], 2)
        self.assertEqual(documentary["distinct_urls_inside_category"], 2)
        self.assertEqual(documentary["unaccounted_player_records"], 1)
        self.assertTrue(documentary["header_matches_records"])
        self.assertEqual(report["cross_category_url_groups"], 1)
        self.assertFalse(report["player_count_cause_verified"])
        self.assertEqual(report["malformed_records"], [])

    def test_wrong_header_count_is_separate_from_player_difference(self):
        data = b"#EXTM3U\n" + row("🌍 BELGESEL (19)", "Only one", "https://example.org/1")
        result = audit(data, {"BELGESEL": 0})["categories"]["belgesel"]
        self.assertEqual(result["file_records"], 1)
        self.assertFalse(result["header_matches_records"])
        self.assertEqual(result["unaccounted_player_records"], 1)

    def test_rejects_bad_observed_values(self):
        data = b"#EXTM3U\n" + row("🌍 BELGESEL (1)", "A", "https://example.org/1")
        with self.assertRaises(ValueError):
            audit(data, {"BELGESEL": -1})
        with self.assertRaises(ValueError):
            audit(data, {"BELGESEL": "18"})

    def test_colliding_metadata_identifies_candidates_without_claiming_player_behavior(self):
        data = (b"#EXTM3U\n"
                + ('#EXTINF:-1 tvg-name="TGRT BELGESEL" tvg-id="3915" '
                   'group-title="🌍 BELGESEL (2)",TGRT BELGESEL HD\n'
                   'https://example.org/hd.m3u8\n').encode("utf-8")
                + ('#EXTINF:-1 tvg-name="TGRT BELGESEL" tvg-id="3915" '
                   'group-title="🌍 BELGESEL (2)",TGRT BELGESEL SD\n'
                   'https://example.org/sd.m3u8\n').encode("utf-8"))
        report = audit(data)
        item = report["categories"]["belgesel"]
        self.assertEqual(item["file_records"], 2)
        self.assertEqual(item["distinct_urls_inside_category"], 2)
        self.assertEqual(item["metadata_repeated_tvg_name"]["groups"], 1)
        self.assertEqual(item["metadata_repeated_tvg_name"]["extra_records"], 1)
        self.assertEqual(item["metadata_repeated_tvg_id"]["groups"], 1)
        self.assertEqual(item["metadata_repeated_tvg_name"]["examples"],
                         [["TGRT BELGESEL HD", "TGRT BELGESEL SD"]])
        self.assertFalse(report["player_count_cause_verified"])
        self.assertFalse(report["metadata_repeats_are_ibo_parser_proof"])

    def test_cross_category_ids_distinguish_same_and_different_streams(self):
        def identified(group, name, url, tvg_id):
            attrs = f'tvg-id="{tvg_id}" group-title='.encode()
            return row(group, name, url).replace(b"group-title=", attrs, 1)
        records = [
            identified("HABER (2)", "A", "https://example.org/a", "shared"),
            identified("HABER (2)", "B", "https://example.org/b", "copied"),
            identified("YEDEKLER (2)", "C", "https://example.org/c", "SHARED"),
            identified("YEDEKLER (2)", "B", "https://example.org/b", "copied"),
        ]
        result = audit(b"#EXTM3U\n" + b"".join(records))
        review = result["cross_category_tvg_id_review"]
        self.assertEqual(review["groups"], 2)
        self.assertEqual(review["groups_same_stream_url"], 1)
        self.assertEqual(review["groups_distinct_stream_urls"], 1)
        examples = review["examples"]
        self.assertEqual([x["position"] for x in examples[0]["records"]], [1, 3])
        self.assertEqual(examples[0]["records"][1]["record_sha256"], hashlib.sha256(records[2]).hexdigest())
        self.assertNotIn("https://", json.dumps(review))
        self.assertFalse(result["player_count_cause_verified"])

    def test_report_preserves_commas_and_ignores_attributes_in_display_text(self):
        def identified(name, address):
            return row("YEDEKLER (2)", name, address).replace(
                b"group-title=", b'tvg-name="Fixture, title" tvg-id="same" group-title=', 1)
        data = (b"#EXTM3U\n" + identified('Fixture, Morning tvg-id="display"', "https://example.org/a") +
                identified("Fixture, Evening", "https://example.org/b"))
        result = audit(data)
        group = result["categories"]["yedekler"]
        self.assertEqual(group["metadata_repeated_tvg_id"]["examples"],
                         [['Fixture, Morning tvg-id="display"', "Fixture, Evening"]])
        self.assertEqual(group["metadata_repeated_tvg_name"]["groups"], 1)
        self.assertEqual(result["format_findings"], [])

    def test_countable_format_defects_do_not_supply_collision_evidence(self):
        repeated = row("YEDEKLER (2)", "A", "https://example.org/a").replace(
            b"group-title=", b'tvg-id="one" TVG-ID="two" group-title=', 1)
        adjacent = row("YEDEKLER (2)", "B", "https://example.org/b").replace(
            b"group-title=", b'tvg-id="one"group-title=', 1)
        data = b"#EXTM3U\n" + repeated + adjacent
        report = compare_observation(data, {"playlist_sha256": hashlib.sha256(data).hexdigest(),
                                            "counts": {"YEDEKLER": 2}})
        self.assertEqual(report["malformed_records"], [])
        self.assertEqual(report["format_findings"], [
            {"position": 1, "record_sha256": hashlib.sha256(repeated).hexdigest(),
             "findings": ["REPEATED_IDENTITY_ATTRIBUTE"]},
            {"position": 2, "record_sha256": hashlib.sha256(adjacent).hexdigest(),
             "findings": ["ADJACENT_ATTRIBUTES"]},
        ])
        self.assertEqual(report["categories"]["yedekler"]["metadata_repeated_tvg_id"]["groups"], 0)
        self.assertTrue(report["device_observation"]["full_inventory_counts_match"])
        self.assertFalse(report["device_observation"]["canonical_playlist_format_clean"])
        self.assertFalse(report["device_observation"]["device_payload_digest_verified"])
        self.assertNotIn("https://", json.dumps(report["format_findings"]))

    def test_header_count_warning_is_distinct_from_device_count_match(self):
        data = b"#EXTM3U\n" + row("YEDEKLER (7)", "A", "https://example.org/a")
        result = compare_observation(data, {"playlist_sha256": hashlib.sha256(data).hexdigest(),
                                            "counts": {"YEDEKLER": 1}})["device_observation"]
        self.assertEqual(result["status"], "CATEGORY_HEADER_COUNT_MISMATCH")
        self.assertEqual(result["category_header_mismatches"], ["YEDEKLER"])
        self.assertTrue(result["counts_match"])
        self.assertFalse(result["full_inventory_counts_match"])

    def test_bad_stream_url_keeps_record_position_but_is_unparseable(self):
        invalid = row("YEDEKLER (1)", "A", "https://example.org:99999/a")
        result = audit(b"#EXTM3U\n" + invalid)
        self.assertEqual(result["malformed_records"], [
            {"position": 1, "record_sha256": hashlib.sha256(invalid).hexdigest(),
             "error": "INVALID_CHANNEL_RECORD"}])
        self.assertEqual(result["categories"]["yedekler"]["parseable_records"], 0)

    def test_blank_metadata_is_not_flagged_as_duplicate(self):
        data = (b"#EXTM3U\n"
                + row("🌍 BELGESEL (2)", "A", "https://example.org/a")
                + row("🌍 BELGESEL (2)", "B", "https://example.org/b"))
        info = audit(data)["categories"]["belgesel"]
        self.assertEqual(info["metadata_repeated_tvg_name"]["groups"], 0)
        self.assertEqual(info["metadata_repeated_tvg_id"]["groups"], 0)

    def test_identical_urls_inside_category_reported_but_never_removed(self):
        data = (b"#EXTM3U\n" +
                row("🌍 BELGESEL (2)", "A", "https://example.org/1") +
                row("🌍 BELGESEL (2)", "B", "https://example.org/1"))
        report = audit(data)["categories"]["belgesel"]
        self.assertEqual(report["file_records"], 2)
        self.assertEqual(report["repeated_urls_inside_category"], 1)


if __name__ == "__main__":
    unittest.main()
