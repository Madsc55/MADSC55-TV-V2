"""Verify the proposal/delta interface using in-memory fixtures only."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from v2.final_integration import metadata_proposal_delta, prepare_metadata_discovery
from v2.stage1_metadata_refresh import directory_index
from v2.block3_turkic_admission import PROVIDERS
from channel_command_engine import parts_for, record_url
from playlist_parts_manager import checksum, split_records


def fixture():
    raw = ('#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER (1)",Old\nhttps://fixture.invalid/old\n'
           '#EXTINF:-1 group-title="ANA ARŞİV (1)",Archive\nhttps://fixture.invalid/archive\n'
           '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://fixture.invalid/foreign\n').encode()
    urls = ("https://fixture.invalid/one", "https://fixture.invalid/two")
    index = directory_index([dict(id="fixture.tr", name="Fixture", country="TR")],
                            [dict(channel="fixture.tr", url=url) for url in urls], [])
    adapters = {p: lambda: urls for p in PROVIDERS}
    with patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set()), \
         patch("v2.stage1_metadata_refresh.fetch") as fetch:
        out = prepare_metadata_discovery(raw, b"fixture", index=index, adapters=adapters)
    fetch.assert_not_called()
    # Build a historical receipt fixture to keep validating the old decoder
    # without invoking a production metadata-only writer.
    report = out[3]
    assert out[0] == raw and report["added"] == 0 and len(report["review_candidates"]) == 2
    new = [
        f'#EXTINF:-1 group-title="YEDEKLER (3)",FIXTURE\n{url}\n'.encode() for url in urls
    ]
    header, records = split_records(raw)
    result = header + records[0].replace(b"YEDEKLER (1)", b"YEDEKLER (3)") + b"".join(new) + b"".join(records[1:])
    parts, manifest = parts_for(result, checksum(raw))
    historic = dict(report, added=2, result_sha256=checksum(result), candidate_evidence=[
        dict(name="FIXTURE", url_sha256=checksum(url.encode()), record_sha256=checksum(record))
        for url, record in zip(urls, new)
    ])
    return raw, result, parts, manifest, historic


class MetadataProposalDeltaTests(unittest.TestCase):
    def test_extracts_only_the_new_backup_records_in_output_order(self):
        raw, result, parts, manifest, report = fixture()
        delta = [bytes.fromhex(x) for x in metadata_proposal_delta(raw, result, parts, manifest, report)]
        self.assertEqual([record_url(r) for r in delta],
                         ["https://fixture.invalid/one", "https://fixture.invalid/two"])
        self.assertEqual(split_records(result)[1][1:3], delta)
        self.assertFalse(report["published"])
        self.assertFalse(report["live_accepted"])

    def test_rejects_mismatched_hashes_and_missing_or_unreferenced_parts(self):
        raw, result, parts, manifest, report = fixture()
        for bad in (dict(parts, orphan=b""), {}, dict(parts, **{next(iter(parts)): b"corrupt"})):
            with self.subTest(bad=list(bad)), self.assertRaisesRegex(ValueError, "parts"):
                metadata_proposal_delta(raw, result, bad, manifest, report)
        changed = dict(report, result_sha256=checksum(raw))
        with self.assertRaisesRegex(ValueError, "digest"):
            metadata_proposal_delta(raw, result, parts, manifest, changed)

    def test_rejects_reordered_or_missing_evidence(self):
        raw, result, parts, manifest, report = fixture()
        for evidence in (list(reversed(report["candidate_evidence"])), report["candidate_evidence"][:-1]):
            with self.subTest(evidence=evidence), self.assertRaisesRegex(ValueError, "candidate"):
                metadata_proposal_delta(raw, result, parts, manifest, dict(report, candidate_evidence=evidence))

    def test_rejects_change_to_existing_record_even_with_recomputed_parts(self):
        raw, result, _, _, report = fixture()
        altered = result.replace(b",Archive\n", b",Changed\n", 1)
        parts, manifest = parts_for(altered, checksum(raw))
        with self.assertRaisesRegex(ValueError, "existing record"):
            metadata_proposal_delta(raw, altered, parts, manifest, dict(report, result_sha256=checksum(altered)))

    def test_unchanged_proposal_returns_no_records(self):
        raw, _, _, _, report = fixture()
        parts, manifest = parts_for(raw, checksum(raw))
        empty = dict(report, added=0, result_sha256=checksum(raw), candidate_evidence=[])
        self.assertEqual(metadata_proposal_delta(raw, raw, parts, manifest, empty), [])

    def test_url_evidence_must_match_exact_record(self):
        raw, result, parts, manifest, report = fixture()
        changed = deepcopy(report)
        changed["candidate_evidence"][0]["url_sha256"] = checksum(b"https://fixture.invalid/other")
        with self.assertRaisesRegex(ValueError, "evidence"):
            metadata_proposal_delta(raw, result, parts, manifest, changed)


if __name__ == "__main__":
    unittest.main()
