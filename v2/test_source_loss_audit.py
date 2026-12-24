#!/usr/bin/env python3
"""Source loss audit fixtures; no network and no playlist mutation."""
import unittest
from source_loss_audit import compare

def report(*rows):
    return {"source_audit": [{"source": name, "status": status, "distinct_stream_urls": count}
                             for name, status, count in rows]}

class SourceLossTests(unittest.TestCase):
    def test_malformed_audit_schema_rejected(self):
        for malformed in (None, [], {}, {"source_audit": None},
                          {"source_audit": {}}, {"source_audit": [None]},
                          {"source_audit": [{"source": ["invalid"]}]},
                          {"source_audit": [{"source": "  "}]}):
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                compare(malformed, report())

    def test_historical_large_source_drop(self):
        before = report(("iptv-org", "PARSED_NOT_PLAYBACK_VERIFIED", 11204),
                        ("free-tv", "PARSED_NOT_PLAYBACK_VERIFIED", 1347))
        after = report(("iptv-org", "PARSED_NOT_PLAYBACK_VERIFIED", 9),
                       ("free-tv", "PARSED_NOT_PLAYBACK_VERIFIED", 5))
        self.assertEqual([x["reason"] for x in compare(before, after)["findings"]],
                         ["SOURCE_DROP", "SOURCE_DROP"])

    def test_missing_and_failed_not_silenced(self):
        before = report(("old", "PARSED_NOT_PLAYBACK_VERIFIED", 100),
                        ("failed", "PARSED_NOT_PLAYBACK_VERIFIED", 30))
        after = report(("failed", "FETCH_FAILED", 0))
        self.assertEqual([x["reason"] for x in compare(before, after)["findings"]],
                         ["FETCH_FAILED", "SOURCE_MISSING"])

    def test_source_drop_at_boundary(self):
        before = report(("a", "PARSED_NOT_PLAYBACK_VERIFIED", 100))
        exact_half = report(("a", "PARSED_NOT_PLAYBACK_VERIFIED", 50))
        below_half = report(("a", "PARSED_NOT_PLAYBACK_VERIFIED", 49))
        self.assertEqual(compare(before, exact_half)["status"], "NO_LARGE_REGRESSION")
        self.assertEqual(compare(before, below_half)["findings"][0]["reason"], "SOURCE_DROP")

    def test_normal_change(self):
        before = report(("a", "PARSED_NOT_PLAYBACK_VERIFIED", 100))
        after = report(("a", "PARSED_NOT_PLAYBACK_VERIFIED", 70))
        self.assertEqual(compare(before, after)["status"], "NO_LARGE_REGRESSION")

    def test_duplicate_source_rejected(self):
        with self.assertRaises(ValueError):
            compare(report(("a", "ok", 10), ("a", "ok", 20)), report())

    def test_invalid_previous_count_rejected(self):
        with self.assertRaises(ValueError):
            compare(report(("a", "ok", -1)), report())

    def test_invalid_current_count_rejected(self):
        with self.assertRaises(ValueError):
            compare(report(("a", "ok", 10)), report(("a", "ok", True)))

    def test_nonfinite_thresholds_rejected(self):
        for value in (float("nan"), float("inf"), -float("inf"), True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                compare(report(("a", "ok", 100)), report(("a", "ok", 0)), value)

    def test_new_source_failure_never_hidden_by_healthy_baseline(self):
        before = report(("old", "PARSED_NOT_PLAYBACK_VERIFIED", 100))
        after = report(("old", "PARSED_NOT_PLAYBACK_VERIFIED", 90),
                       ("new", "FETCH_FAILED", 0))
        result = compare(before, after)
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertEqual(result["findings"], [
            {"source": "new", "reason": "FETCH_FAILED", "previous": None, "current": None}])

    def test_unknown_or_empty_current_source_is_not_success(self):
        before = report(("a", "PARSED_NOT_PLAYBACK_VERIFIED", 10))
        for status in ("UNEXPECTED_RESPONSE", None, {}):
            with self.subTest(status=status):
                result = compare(before, report(("a", status, 10)))
                self.assertEqual(result["findings"][0]["reason"], "UNVERIFIED_SOURCE_STATUS")
        for after in (report(("a", "PARSED_NOT_PLAYBACK_VERIFIED", 0)),
                      {"source_audit": [{"source": "a", "status": "PARSED_NOT_PLAYBACK_VERIFIED"}]}):
            self.assertEqual(compare(before, after, threshold=0)["findings"][0]["reason"],
                             "EMPTY_OR_NO_RECORDS")

    def test_two_empty_inventories_require_review(self):
        for threshold in (0, .5, 1):
            result=compare(report(),report(),threshold)
            self.assertEqual(result["status"],"REVIEW_REQUIRED")
            self.assertEqual(result["findings"],[
                {"source":None,"reason":"NO_SOURCE_COVERAGE","previous":0,"current":0}])

    def test_empty_metadata_checkpoint_selection_stops_before_io(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from unittest.mock import Mock
        from v2.source_metadata_checkpoint import audit
        with TemporaryDirectory() as temp:
            path=Path(temp)/"checkpoint.json"
            reader=Mock(side_effect=AssertionError("no source IO"))
            with self.assertRaises(ValueError):
                audit([],path,reader=reader)
            reader.assert_not_called()
            self.assertFalse(path.exists())

    def test_new_successful_source_is_not_regression(self):
        self.assertEqual(compare(report(), report(("new", "PARSED_NOT_PLAYBACK_VERIFIED", 10)))["status"],
                         "NO_LARGE_REGRESSION")

    def test_threshold_rejected(self):
        with self.assertRaises(ValueError):
            compare(report(), report(), 1.2)

if __name__ == "__main__":
    unittest.main(verbosity=2)
