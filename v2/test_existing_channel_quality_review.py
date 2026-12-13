import unittest
from unittest.mock import Mock, patch

from v2.active_target_tv_audit import select
from v2.channel_command_engine import key, set_label
from v2.existing_channel_quality_review import review
from v2.playlist_parts_manager import category, checksum, split_records
from v2.shared_url_identity import normalized_url

RAW = ('#EXTM3U\n#EXTINF:-1 tvg-id="TRT1.tr" group-title="HABER (1)",TRT 1\n'
       'https://example.org/live\n').encode()


class QualityReviewTests(unittest.TestCase):
    def setUp(self):
        row = select(RAW, owner_category_review=True)[0][0]
        self.identity = checksum(normalized_url(row["url"]).encode())
        self.old = dict(row, program_sample_status="INTERMITTENT")
        self.audit = dict(results=[dict(url_sha256=self.identity, records=[self.old])])
        record = split_records(RAW)[1][0]
        self.logo = dict(record_sha256=checksum(record), channel="TRT1.tr",
                         membership_sha256=checksum(set_label(record, key(category(record)))),
                         catalogue_logo="https://example.org/logo.png")
        p = patch("v2.existing_channel_quality_review.reconcile_scope",
                  return_value={"full_list_any_category_groups": 0})
        p.start()
        self.addCleanup(p.stop)

    def call(self, raw=RAW, **kwargs):
        return review(raw, checksum(raw), self.audit, [self.logo], **kwargs)

    def test_count_change_rebinds_without_approving_logo(self):
        result = self.call(RAW.replace(b"(1)", b"(3)"))
        self.assertEqual(result["retries"][0]["status"], "MATCHED_PENDING_RETEST")
        self.assertEqual(result["logos"][0]["status"], "PUBLISHER_PROOF_REQUIRED")
        self.assertFalse(result["playlist_modified"])

    def test_duplicate_occurrences_do_not_inherit_results(self):
        result = self.call(RAW + split_records(RAW)[1][0])
        self.assertEqual(result["retries"][0]["status"], "UNRESOLVED")
        self.assertEqual(result["logos"][0]["status"], "UNRESOLVED")

    def test_foreign_membership_is_never_probed(self):
        probe = Mock()
        result = self.call(RAW.replace(b"HABER", b"FOREIGN"), probe=probe,
                           approved_urls={self.identity}, blocked=set())
        self.assertEqual(result["retries"][0]["status"], "UNRESOLVED")
        probe.assert_not_called()

    def test_retest_needs_both_scope_and_exclusions(self):
        probe = Mock(return_value=dict(status="OK", decoded_video=True, decoded_audio=True))
        with self.assertRaises(ValueError):
            self.call(probe=probe)
        self.call(probe=probe, approved_urls={self.identity}, blocked={self.identity})
        self.call(probe=probe, blocked=set())
        probe.assert_not_called()
        result = self.call(probe=probe, approved_urls={self.identity}, blocked=set())
        self.assertEqual(result["retries"][0]["status"], "WORKING_SAMPLE")
        self.assertEqual(probe.call_count, 2)
        self.assertFalse(result["automatic_removal_allowed"])
