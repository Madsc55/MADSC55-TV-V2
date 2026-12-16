import unittest
from v2.paket4_archive_exclusion_contract import (
    LOCKS, REQUIRED_INDEXES, review_pool, exclusion_contract)
from v2.shared_url_identity import url_hashes
from v2.mpts_program_evidence import program_key

class TestArchiveExclusionContract(unittest.TestCase):
    def setUp(self):
        self.indexes = {k:set() for k in REQUIRED_INDEXES}
        self.historical = "https://example.com/historical"
        self.indexes["historical"] = set(url_hashes(self.historical))
        self.receipt = dict(restored_rows=28844, checkpoint_rows=28844, authenticated=True)
        self.common = dict(source_authorized=True, channel_identity_verified=True,
            two_sample_av_verified=True, target_scope_verified=True, tv_clear_stream_verified=True)

    def review(self, rows, programs=None):
        result = review_pool(rows, self.indexes, programs or set(), self.receipt, LOCKS.copy())
        for key in ("discovery_started", "publication_allowed", "production_accepted",
                    "scheduler_enabled", "playlist_modified", "automatic_restore_allowed"):
            self.assertIs(result[key], False)
        return result["outcomes"]

    def test_missing_or_untrusted_inputs_fail_closed(self):
        for key in REQUIRED_INDEXES:
            with self.assertRaises(ValueError):
                exclusion_contract({k:v for k,v in self.indexes.items() if k != key},
                                   set(), self.receipt, LOCKS)
        for receipt in (dict(self.receipt, restored_rows=28843),
                        dict(self.receipt, authenticated=False)):
            with self.assertRaises(ValueError):
                exclusion_contract(self.indexes, set(), receipt, LOCKS)
        with self.assertRaises(ValueError):
            exclusion_contract(self.indexes, set(), self.receipt, dict(LOCKS, records=18413))

    def test_all_url_exclusions_and_history(self):
        for key in REQUIRED_INDEXES - {"historical"}:
            url = "https://example.com/" + key
            self.indexes[key].update(url_hashes(url))
            self.assertEqual(self.review([dict(self.common, kind="direct", url=url+"#hint")]),
                             ["EXCLUDED"])
        self.assertEqual(self.review([dict(self.common, kind="direct", url=self.historical)]),
                         ["HISTORICAL_REVERIFY"])
        fresh = dict(self.common, kind="direct", url="https://example.com/fresh")
        self.assertEqual(self.review([fresh, fresh]), ["DIAGNOSTIC_REVIEW_ONLY", "DUPLICATE_CANDIDATE"])
        self.assertEqual(self.review([dict(fresh, two_sample_av_verified=False)]),
                         ["COMMON_EVIDENCE_REQUIRED"])

    def test_mpts_scope_and_whole_url_precedence(self):
        url = "https://example.com/mux"
        def row(n):
            return dict(self.common, kind="mpts", url=url, program_number=n,
                program_identity_verified=True, isolated_program_av_verified=True,
                program_evidence_key=program_key(url,n))
        self.assertEqual(self.review([row(1), row(2), row(2)], {program_key(url,1)}),
                         ["EXCLUDED_PROGRAM", "DIAGNOSTIC_REVIEW_ONLY", "DUPLICATE_CANDIDATE"])
        self.assertEqual(self.review([dict(row(1), program_evidence_key=program_key(url,2))]),
                         ["PROGRAM_EVIDENCE_REQUIRED"])
        self.indexes["deleted"].update(url_hashes(url))
        self.assertEqual(self.review([row(1), row(2)]), ["EXCLUDED", "EXCLUDED"])

    def test_program_specific_legacy_block_never_escapes_into_sibling(self):
        url = "https://example.com/mux"
        def program(n):
            return dict(self.common, kind="mpts", url=url, program_number=n,
                program_identity_verified=True, isolated_program_av_verified=True,
                program_evidence_key=program_key(url,n))
        candidates = [program(1), program(2), dict(self.common,kind="direct",url=url)]
        result = review_pool(candidates,self.indexes,{program_key(url,1)},
            self.receipt,LOCKS,unscoped_archive_blocks=set(url_hashes(url)))
        self.assertEqual(result["outcomes"],
            ["EXCLUDED_PROGRAM","DIAGNOSTIC_REVIEW_ONLY","EXCLUDED"])
        self.assertFalse(result["publication_allowed"])
        self.indexes["dedup"].update(url_hashes(url))
        self.assertEqual(review_pool(candidates,self.indexes,{program_key(url,1)},
            self.receipt,LOCKS,unscoped_archive_blocks=set(url_hashes(url)))["outcomes"],
            ["EXCLUDED","EXCLUDED","EXCLUDED"])

    def test_youtube_relay_requires_authorization_and_excludes_both_urls(self):
        row = dict(self.common, kind="youtube_relay", url="https://example.com/relay",
            publisher_page="https://www.youtube.com/watch?v=abcdefghijk",
            official_publisher_verified=True, relay_authorized=True,
            platform_terms_compliant=True, live_metadata_verified=True,
            relay_av_verified=True, stable_relay_endpoint_verified=True,
            access_controls_respected=True)
        self.assertEqual(self.review([row]), ["DIAGNOSTIC_REVIEW_ONLY"])
        second = dict(row,publisher_page="https://www.youtube.com/watch?v=zyxwvutsrqp",
                      url=row["url"]+"#different")
        direct = dict(self.common,kind="direct",url=row["url"])
        self.assertEqual(self.review([row,second,direct]),
            ["DIAGNOSTIC_REVIEW_ONLY","DUPLICATE_CANDIDATE","DUPLICATE_CANDIDATE"])
        self.assertEqual(self.review([direct,row]),
            ["DIAGNOSTIC_REVIEW_ONLY","DUPLICATE_CANDIDATE"])
        for flag in ("official_publisher_verified", "relay_authorized",
                     "platform_terms_compliant", "live_metadata_verified",
                     "relay_av_verified", "stable_relay_endpoint_verified",
                     "access_controls_respected"):
            self.assertEqual(self.review([dict(row, **{flag:False})]), ["RELAY_EVIDENCE_REQUIRED"])
        self.assertEqual(self.review([dict(row, url=row["publisher_page"])]),
                         ["RELAY_EVIDENCE_REQUIRED"])
        self.indexes["dedup"].update(url_hashes(row["publisher_page"]))
        self.assertEqual(self.review([row]), ["EXCLUDED"])
        self.indexes["dedup"].clear()
        self.indexes["backup"].update(url_hashes(row["url"]))
        self.assertEqual(self.review([row]), ["EXCLUDED"])

if __name__ == "__main__":
    unittest.main()
