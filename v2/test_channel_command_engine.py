"""No-network acceptance tests: named/ordinal commands never delete channel URLs."""
import unittest
import hashlib
from collections import Counter

from channel_command_engine import (
    alphabetize_managed_archives, archive_sort_key, operate, record_url, record_name, grouped, parts_for, key, bind_git_blob_revision,
)
from playlist_parts_manager import split_records, category, checksum, logical


SAMPLE = (
    '#EXTM3U\n'
    '#EXTINF:-1 group-title="⭐ FAVORİLER 1 (62)",Existing favorite\nhttps://sample.test/f\n'
    '#EXTINF:-1 group-title="📺 HABER (73)",News A\nhttps://sample.test/n1\n'
    '#EXTINF:-1 group-title="📺 HABER (73)",News B\nhttps://sample.test/n2\n'
    '#EXTINF:-1 group-title="🗂️ YEDEKLER (1107)",TRT 1\nhttps://sample.test/1\n'
    '#EXTINF:-1 group-title="🗂️ YEDEKLER (1107)",TRT 2\nhttps://sample.test/2\n'
    '#EXTINF:-1 group-title="🗂️ YEDEKLER (1107)",TRT 3\nhttps://sample.test/3\n'
    '#EXTINF:-1 group-title="🗂️ YEDEKLER (1107)",Sözlü TV\nhttps://sample.test/4\n'
    '#EXTINF:-1 group-title="ANA ARŞİV (15703)",Archived A\nhttps://sample.test/a\n'
    '#EXTINF:-1 group-title="TÜRK ARŞİVİ (424)",Turkish A\nhttps://sample.test/t\n'
    '#EXTINF:-1 group-title="YABANCI ARŞİVİ (284)",Turkish abroad\nhttps://sample.test/x\n'
).encode("utf-8")


def run(raw, action, **kw):
    return operate(raw, {"action": action, "expected_sha256": checksum(raw), **kw})


def names_in(raw, group):
    _, buckets, labels = grouped(raw)
    return [record_name(r) for r in buckets[key(group)]]


class ChannelCommandEngineTests(unittest.TestCase):
    def test_exact_four_backup_duplicate_removal(self):
        from channel_command_engine import OWNER_FOUR_DUPLICATES_REQUEST, OWNER_FOUR_DUPLICATES_NAMES
        from main_actions_security_gate import safe_exact_four_backup_duplicates
        label = "🗂️ YEDEKLER (1379)"
        def row(name, suffix):
            return f'#EXTINF:-1 group-title="{label}",{name}\nhttps://sample.test/{suffix}\n'.encode()
        rows = [row(name, i) for i, name in enumerate(OWNER_FOUR_DUPLICATES_NAMES)]
        unique = [row(f"Unique {i}", i+10) for i in range(1371)]
        other = split_records(SAMPLE)[1][0]
        raw = b"#EXTM3U\n" + other + b"".join(rows + rows + unique)
        out, statuses, report = run(raw, "recount", remove_four_exact_backup_duplicates=True,
                                    request=OWNER_FOUR_DUPLICATES_REQUEST)
        before, after = split_records(raw)[1], split_records(out)[1]
        spec = {"request": OWNER_FOUR_DUPLICATES_REQUEST, "channels": OWNER_FOUR_DUPLICATES_NAMES}
        self.assertEqual(report["deleted"], 4)
        self.assertEqual(len(after), 1376)
        self.assertEqual(after[0], other)
        self.assertEqual(set(map(record_url, before)), set(map(record_url, after)))
        self.assertTrue(safe_exact_four_backup_duplicates(before, after, spec))
        self.assertFalse(safe_exact_four_backup_duplicates(before, after[:-1], spec))
        self.assertFalse(safe_exact_four_backup_duplicates(before, after, {**spec, "request": "other"}))
        with self.assertRaises(ValueError):
            run(raw, "recount", remove_four_exact_backup_duplicates=True, request="other")
        with self.assertRaises(ValueError):
            run(out, "recount", remove_four_exact_backup_duplicates=True, request=OWNER_FOUR_DUPLICATES_REQUEST)

    def test_owner_copy_and_sort_one_transaction(self):
        raw = SAMPLE.replace(b'#EXTM3U\n', '#EXTM3U\n#EXTINF:-1 group-title="ULUSAL-HEPSİ (1)",Z Existing\nhttps://sample.test/national\n'.encode())
        out, _, report = run(raw, "copy", source="HABER", target="ULUSAL-HEPSİ",
                             channels=["News B", "News A"], sort_after=True,
                             request="OWNER_DIRECT_COMMAND: copy and sort")
        self.assertEqual(names_in(out,"ULUSAL-HEPSİ"), ["News A","News B","Z Existing"])
        self.assertEqual(names_in(out,"HABER"), ["News A","News B"])
        self.assertEqual(report["after_total"], report["before_total"]+2)
        with self.assertRaises(ValueError):
            run(raw,"copy",source="HABER",target="ULUSAL-HEPSİ",channels=["News A"],sort_after=True)

    def test_national_copy_preserves_source_and_appends_only_missing(self):
        raw = SAMPLE.replace(b'#EXTM3U\n', '#EXTM3U\n#EXTINF:-1 group-title="ULUSAL-HEPSİ (1)",Existing\nhttps://sample.test/national\n'.encode())
        out, _, report = run(raw, "copy", source="HABER", target="ULUSAL-HEPSİ", channels=["News A", "News B"])
        self.assertEqual(names_in(out,"ULUSAL-HEPSİ"), ["Existing","News A","News B"])
        self.assertEqual(names_in(out,"HABER"), ["News A","News B"])
        self.assertEqual(report["after_total"], report["before_total"]+2)
        with self.assertRaisesRegex(ValueError,"missing URLs"):
            run(out,"copy",source="HABER",target="ULUSAL-HEPSİ",channels=["News A"])
        with self.assertRaisesRegex(ValueError,"active category"):
            run(raw,"copy",source="YEDEKLER",target="ULUSAL-HEPSİ",channels=["TRT 1"])

    def test_owner_add_existing_and_restore_preserve_inventory(self):
        out, _, report = run(SAMPLE, "add", source="YEDEKLER", target="HABER", channels=["TRT 1"])
        self.assertIn("TRT 1", names_in(out, "HABER"))
        self.assertEqual(report["before_total"], report["after_total"])
        moved, _, _ = run(out, "move", source="YEDEKLER", target="TÜRK ARŞİVİ", channels=["TRT 2"])
        restored, _, _ = run(moved, "restore", source="TÜRK ARŞİVİ", target="YEDEKLER", channels=["TRT 2"])
        self.assertIn("TRT 2", names_in(restored, "YEDEKLER"))
        self.assertEqual(Counter(map(record_url, split_records(SAMPLE)[1])), Counter(map(record_url, split_records(restored)[1])))
        with self.assertRaisesRegex(ValueError, "approved ingestion"):
            run(SAMPLE, "add", source="YEDEKLER", target="HABER", url="https://sample.test/new")
        with self.assertRaisesRegex(ValueError, "managed archive"):
            run(SAMPLE, "restore", source="YEDEKLER", target="HABER", channels=["TRT 1"])

    def test_prepare_owner_command_locks_current_bytes_and_previews_exact_result(self):
        from channel_command_engine import prepare_owner_command
        request = {"action": "move", "source": "HABER", "target": "TÜRK ARŞİVİ",
                   "channels": [{"position": 2}], "request": "OWNER_DIRECT_COMMAND: move News B"}
        bound, report, result_sha = prepare_owner_command(SAMPLE, request)
        self.assertEqual(bound["expected_sha256"], checksum(SAMPLE))
        self.assertEqual(bind_git_blob_revision(SAMPLE, bound), bound)
        actual, _, expected_report = operate(SAMPLE, bound)
        self.assertEqual(report, expected_report)
        self.assertEqual(result_sha, checksum(actual))
        self.assertEqual(report["selected"], ["News B"])
        with self.assertRaisesRegex(ValueError, "disagree"):
            prepare_owner_command(SAMPLE, {**request, "expected_sha256": "0"*64})
        with self.assertRaisesRegex(ValueError, "main playlist changed"):
            prepare_owner_command(SAMPLE, {**request, "expected_git_blob_sha": "0"*40})
        with self.assertRaisesRegex(ValueError, "authorization"):
            prepare_owner_command(SAMPLE, {**request, "request": ""})

    def test_turkish_collation_uses_full_display_name_and_stable_duplicates(self):
        names = ["TR: 10 TV", "TR: 2 TV", "Işık", "İleri", "Çağrı", "Candan", "A, Z", "B, A", "tr: 2 tv"]
        rows = [f'#EXTINF:-1 tvg-name="x,y",{name}\nhttps://sample.test/{i}\n'.encode()
                for i, name in enumerate(names)]
        self.assertEqual(sorted(range(len(rows)), key=lambda i: archive_sort_key(rows[i])),
                         [6, 7, 5, 4, 2, 3, 1, 8, 0])

    def test_status_markers_do_not_affect_order_or_record_bytes(self):
        from channel_command_engine import foreign_archive_sort_key
        names = ["❌ Zulu", "🟠 Alpha", "🔵 Beta", "Alpha", "🟡 9 Test"]
        records = [f'#EXTINF:-1 group-title="YEDEKLER (5)",{name}\nhttps://sample.test/m{i}\n'.encode() for i, name in enumerate(names)]
        self.assertEqual(sorted(range(4), key=lambda i: archive_sort_key(records[i])), [1, 3, 2, 0])
        self.assertEqual(sorted(range(5), key=lambda i: foreign_archive_sort_key(records[i])), [4, 1, 3, 2, 0])
        raw = SAMPLE.replace(b"https://sample.test/4\n", b"https://sample.test/4\n" + b"".join(records))
        out, _, _ = run(raw, "reorder", source="YEDEKLER", sort_alphabetical=True)
        self.assertEqual(Counter(split_records(raw)[1]), Counter(split_records(out)[1]))
        self.assertEqual(grouped(out)[1][key("YEDEKLER")], sorted(grouped(raw)[1][key("YEDEKLER")], key=archive_sort_key))
        for group in ("ANA ARŞİV", "TÜRK ARŞİVİ", "YABANCI ARŞİVİ"):
            result, _, _ = run(raw, "reorder", source=group, sort_alphabetical=True)
            self.assertEqual(Counter(split_records(raw)[1]), Counter(split_records(result)[1]))

    def test_owner_status_cleanup_preserves_metadata_and_sorts_all_archives(self):
        from main_actions_security_gate import safe_archive_status_cleanup
        from channel_command_engine import clean_and_sort_archive_records
        raw = SAMPLE.replace(b",TRT 1", ",❌ TRT 1".encode()).replace(b",TRT 2", ",🟠 TRT 2".encode()).replace(b",TRT 3", ",🔵 TRT 3".encode())
        raw = raw.replace(b",Turkish abroad", ",🟡 9 Test".encode())
        out, statuses, report = run(raw, "reorder", clean_archive_status_prefixes=True,
                                   request="OWNER_DIRECT_COMMAND: remove colored status prefixes")
        self.assertEqual(names_in(out, "YEDEKLER"), ["Sözlü TV", "TRT 1", "TRT 2", "TRT 3"])
        self.assertEqual(names_in(out, "YABANCI ARŞİVİ"), ["9 Test"])
        before, after = split_records(raw)[1], split_records(out)[1]
        spec = {"request": "OWNER_DIRECT_COMMAND: cleanup", "channels": report["selected"]}
        self.assertTrue(safe_archive_status_cleanup(before, after, spec))
        self.assertFalse(safe_archive_status_cleanup(before, after[:-1], spec))
        self.assertFalse(safe_archive_status_cleanup(before, after, {**spec, "request": "other"}))
        self.assertEqual(clean_and_sort_archive_records(after), after)
        self.assertEqual(Counter(map(record_url, before)), Counter(map(record_url, after)))
        self.assertEqual(statuses, {})
        with self.assertRaises(ValueError):
            run(raw, "reorder", clean_archive_status_prefixes=True)

    def test_sorting_repairs_only_managed_archive_order(self):
        extra = '#EXTINF:-1 group-title="TÜRK ARŞİVİ (424)",A Kanal\nhttps://sample.test/z\n'.encode()
        raw = SAMPLE.replace(b"https://sample.test/t\n", b"https://sample.test/t\n"+extra)
        out = alphabetize_managed_archives(raw)
        self.assertEqual(names_in(out, "TÜRK ARŞİVİ"), ["A Kanal", "Turkish A"])
        self.assertEqual(alphabetize_managed_archives(out), out)
        for group, records in grouped(raw)[1].items():
            if group != key("TÜRK ARŞİVİ"):
                self.assertEqual(grouped(out)[1][group], records)
        self.assertEqual(Counter(split_records(raw)[1]), Counter(split_records(out)[1]))

    def test_archive_insertion_and_removal_keep_name_order(self):
        out, _, _ = run(SAMPLE, "move", source="YEDEKLER", target="TÜRK ARŞİVİ",
                        channels=["TRT 3", "TRT 1"], position=1)
        self.assertEqual(names_in(out, "TÜRK ARŞİVİ"), ["TRT 1", "TRT 3", "Turkish A"])
        out, _, _ = run(out, "move", source="TÜRK ARŞİVİ", target="YEDEKLER", channels=[{"position": 2}])
        self.assertEqual(names_in(out, "TÜRK ARŞİVİ"), ["TRT 1", "Turkish A"])

    def test_favorite_copy_and_user_chosen_order(self):
        out, statuses, report = run(SAMPLE, "copy", source="YEDEKLER",
            target="FAVORİLER 1", channels=["TRT 1", "TRT 2", "TRT 3"],
            position=1)
        self.assertEqual(names_in(out, "FAVORİLER 1")[:4],
                         ["TRT 1", "TRT 2", "TRT 3", "Existing favorite"])
        self.assertEqual(names_in(out, "YEDEKLER"),
                         ["TRT 1", "TRT 2", "TRT 3", "Sözlü TV"])
        self.assertEqual(report["before_total"], 10)
        self.assertEqual(report["after_total"], 13)
        self.assertEqual(report["deleted"], 0)
        self.assertEqual(out.count(b"https://sample.test/1"), 2)
        self.assertIn('FAVORİLER 1 (4)', out.decode())
        self.assertEqual(statuses, {})

    def test_copy_favorite_again_moves_existing_without_duplication(self):
        out, _, _ = run(SAMPLE, "copy", source="YEDEKLER",
                        target="FAVORİLER 1", channels=["TRT 1"], position=1)
        out2, _, report = run(out, "copy", source="YEDEKLER",
                              target="FAVORİLER 1", channels=["TRT 1"], position=2)
        self.assertEqual(report["after_total"], report["before_total"])
        self.assertEqual(names_in(out2, "FAVORİLER 1"), ["Existing favorite", "TRT 1"])

    def test_copy_never_substitutes_a_different_favorite_on_same_url(self):
        raw = SAMPLE.replace(b"https://sample.test/f\n", b"https://sample.test/1\n")
        with self.assertRaisesRegex(ValueError, "belongs to a different record"):
            run(raw, "copy", source="YEDEKLER", target="FAVORİLER 1",
                channels=[{"position": 1}], position=1)
        self.assertEqual(names_in(raw, "FAVORİLER 1"), ["Existing favorite"])

    def test_batch_copy_rejects_two_selections_with_one_shared_url(self):
        raw = SAMPLE.replace(b"https://sample.test/2\n", b"https://sample.test/1\n")
        with self.assertRaisesRegex(ValueError, "same stream URL"):
            run(raw, "copy", source="YEDEKLER", target="FAVORİLER 1",
                channels=[{"position": 1}, {"position": 2}], position=1)

    def test_reorder_exact_positions(self):
        favorite, _, _ = run(SAMPLE, "copy", source="YEDEKLER",
                             target="FAVORİLER 1", channels=["TRT 1", "TRT 2", "TRT 3"],
                             position=1)
        ordered, _, _ = run(favorite, "reorder", source="FAVORİLER 1",
                            channels=["TRT 3", "TRT 1", "TRT 2"], position=1)
        self.assertEqual(names_in(ordered, "FAVORİLER 1")[:3],
                         ["TRT 3", "TRT 1", "TRT 2"])
        self.assertEqual(len(split_records(ordered)[1]), len(split_records(favorite)[1]))

    def test_reorder_preserves_both_selected_and_unrelated_record_bytes(self):
        raw = SAMPLE.replace(b"YEDEKLER (1107)", b"YEDEKLER")
        _, before, _ = grouped(raw)
        out, _, _ = run(raw, "reorder", source="YEDEKLER",
                        channels=[{"position": 4}], position=1)
        _, after, _ = grouped(out)
        group = key("YEDEKLER")
        self.assertEqual(after[group], before[group][-1:] + before[group][:-1])
        self.assertEqual({k: v for k, v in after.items() if k != group},
                         {k: v for k, v in before.items() if k != group})

    def test_move_backup_ordinal_to_news_without_deleting(self):
        out, _, report = run(SAMPLE, "move", source="YEDEKLER",
                             target="HABER", channels=[{"position": 4}], position=1)
        self.assertEqual(names_in(out, "HABER"), ["Sözlü TV", "News A", "News B"])
        self.assertEqual(names_in(out, "YEDEKLER"), ["TRT 1", "TRT 2", "TRT 3"])
        self.assertEqual(report["before_total"], report["after_total"])
        self.assertEqual(report["deleted"], 0)
        self.assertIn('YEDEKLER (3)', out.decode())
        self.assertIn('HABER (3)', out.decode())
        self.assertEqual(grouped(out)[1][key("YABANCI ARŞİVİ")],
                         grouped(SAMPLE)[1][key("YABANCI ARŞİVİ")])

    def test_move_consecutive_backup_range_to_archive_without_loss(self):
        out, _, report = run(SAMPLE, "move", source="YEDEKLER",
                             target="ANA ARŞİV", range={"start": 2, "end": 3})
        self.assertEqual(names_in(out, "YEDEKLER"), ["Sözlü TV", "TRT 1"])
        self.assertEqual(names_in(out, "ANA ARŞİV"), ["Archived A", "TRT 2", "TRT 3"])
        self.assertEqual(report["before_total"], report["after_total"])
        self.assertEqual(report["deleted"], 0)

    def test_remove_command_archives_and_marks_broken_without_deleting(self):
        out, statuses, report = run(SAMPLE, "remove", source="HABER",
                                     target="ANA ARŞİV", channels=["News B"],
                                     status="broken")
        self.assertEqual(names_in(out, "HABER"), ["News A"])
        self.assertEqual(names_in(out, "ANA ARŞİV"), ["Archived A", "News B"])
        self.assertEqual(len(statuses), 1)
        self.assertEqual(next(iter(statuses.values()))["status"], "broken")
        self.assertEqual(report["deleted"], 0)
        self.assertEqual(report["before_total"], report["after_total"])

    def test_invalid_range_rejected_without_changes(self):
        with self.assertRaisesRegex(ValueError, "Range"):
            run(SAMPLE, "move", source="YEDEKLER",
                target="ANA ARŞİV", range={"start": 3, "end": 2})
        with self.assertRaisesRegex(ValueError, "2500"):
            run(SAMPLE, "move", source="YEDEKLER",
                target="ANA ARŞİV", range={"start": 1, "end": 2501})

    def test_foreign_to_turkish_archive(self):
        expanded = SAMPLE + ('#EXTINF:-1 group-title="YABANCI ARŞİVİ (284)",Foreign B\n'
                             'https://sample.test/x2\n').encode()
        out, _, _ = run(expanded, "move", source="YABANCI ARŞİVİ",
                         target="TÜRK ARŞİVİ", channels=["Turkish abroad"])
        self.assertEqual(names_in(out, "TÜRK ARŞİVİ"), ["Turkish A", "Turkish abroad"])
        self.assertEqual(names_in(out, "YABANCI ARŞİVİ"), ["Foreign B"])

    def test_transfer_sorts_backups_and_foreign_in_same_transaction(self):
        raw = SAMPLE + ('#EXTINF:-1 group-title="YABANCI ARŞİVİ (284)",9 Test\nhttps://sample.test/x2\n'
                        '#EXTINF:-1 group-title="YABANCI ARŞİVİ (284)",Alpha\nhttps://sample.test/x3\n').encode()
        out, _, report = run(raw, "move", source="YABANCI ARŞİVİ",
                             target="YEDEKLER", channels=["Turkish abroad"])
        self.assertEqual(names_in(out, "YEDEKLER"), ["Sözlü TV", "TRT 1", "TRT 2", "TRT 3", "Turkish abroad"])
        self.assertEqual(names_in(out, "YABANCI ARŞİVİ"), ["9 Test", "Alpha"])
        self.assertEqual(report["before_total"], report["after_total"])
        self.assertEqual(Counter(map(record_url, split_records(raw)[1])),
                         Counter(map(record_url, split_records(out)[1])))
        self.assertEqual(grouped(raw)[1][key("FAVORİLER 1")], grouped(out)[1][key("FAVORİLER 1")])

    def test_archive_from_news_preserves_url_and_count(self):
        out, _, report = run(SAMPLE, "archive", source="HABER",
                             channels=["News B"], target="ANA ARŞİV")
        self.assertEqual(names_in(out, "HABER"), ["News A"])
        self.assertEqual(names_in(out, "ANA ARŞİV"), ["Archived A", "News B"])
        self.assertEqual(report["after_total"], report["before_total"])
        self.assertEqual(report["deleted"], 0)

    def test_mark_broken_keeps_archive_record(self):
        out, statuses, report = run(SAMPLE, "mark", source="YABANCI ARŞİVİ",
                                     channels=["Turkish abroad"], status="broken")
        self.assertEqual(out, SAMPLE)
        self.assertEqual(len(statuses), 1)
        self.assertEqual(next(iter(statuses.values()))["status"], "broken")
        self.assertEqual(report["deleted"], 0)

    def test_format_backup_names_preserves_urls_and_other_categories(self):
        raw = SAMPLE.replace(
            b",S\xc3\xb6zl\xc3\xbc TV\n",
            ",Sözlü TV (1080p) [TEKNIK TEST - KANAL KIMLIGI DOGRULANMADI]\n".encode("utf-8"))
        out, statuses, report = run(raw, "recount", format_backup_names=True)
        self.assertEqual(statuses, {})
        self.assertEqual(report["before_total"], report["after_total"])
        self.assertEqual(names_in(out, "YEDEKLER")[-1], "SÖZLÜ TV 1080P")
        self.assertEqual(names_in(out, "HABER"), ["News A", "News B"])
        self.assertEqual(Counter(map(record_url, split_records(out)[1])),
                         Counter(map(record_url, split_records(raw)[1])))
        with self.assertRaisesRegex(ValueError, "explicitly authorized"):
            run(raw, "move", format_backup_names=True, source="YEDEKLER",
                target="ANA ARŞİV", channels=[{"position": 1}])

    def test_resolution_formatting_does_not_invent_quality(self):
        from channel_command_engine import format_backup_display
        for source, expected in (
            ("TRT 1 (1080p)", "TRT 1 1080P"),
            ("TRT 1 900p", "TRT 1 900P"),
            ("TRT 1 576i", "TRT 1 576I"),
            ("TRT 1 2160p", "TRT 1 2160P"),
            ("TRT 1 720p HD", "TRT 1 720P HD"),
            ("TRT 1", "TRT 1"),
        ):
            with self.subTest(source=source):
                self.assertEqual(format_backup_display(source), expected)
                self.assertEqual(format_backup_display(expected), expected)

    def test_recount_only_corrects_stale_category_labels(self):
        out, _, _ = run(SAMPLE, "recount")
        self.assertIn('FAVORİLER 1 (1)', out.decode())
        self.assertIn('HABER (2)', out.decode())
        self.assertIn('YEDEKLER (4)', out.decode())
        self.assertIn('TÜRK ARŞİVİ (1)', out.decode())
        self.assertEqual(Counter(map(record_url, split_records(out)[1])),
                         Counter(map(record_url, split_records(SAMPLE)[1])))
        before = [x.split(b'group-title="')[0] for x in split_records(SAMPLE)[1]]
        after = [x.split(b'group-title="')[0] for x in split_records(out)[1]]
        self.assertEqual(before, after)

    def test_chat_request_git_blob_lock_rejects_stale_main(self):
        blob = hashlib.sha1(b"blob " + str(len(SAMPLE)).encode("ascii") +
                            bytes([0]) + SAMPLE).hexdigest()
        request = {"action": "recount", "expected_git_blob_sha": blob}
        bound = bind_git_blob_revision(SAMPLE, request)
        self.assertEqual(bound["expected_sha256"], checksum(SAMPLE))
        result, statuses, report = operate(SAMPLE, bound)
        self.assertEqual(len(split_records(result)[1]), len(split_records(SAMPLE)[1]))
        with self.assertRaisesRegex(ValueError, "Git blob SHA mismatch"):
            bind_git_blob_revision(SAMPLE + b"\\n", request)
        with self.assertRaisesRegex(ValueError, "disagree"):
            bind_git_blob_revision(SAMPLE, {**request, "expected_sha256": "0" * 64})

    def test_rejects_stale_sha_and_ambiguous_selector(self):
        with self.assertRaisesRegex(ValueError, "SHA"):
            operate(SAMPLE, {"action": "recount", "expected_sha256": "0" * 64})
        duplicate = SAMPLE.replace(b",Turkish A", b",TRT 1")
        with self.assertRaisesRegex(ValueError, "exactly one"):
            run(duplicate, "copy", target="FAVORİLER 1", channels=["TRT 1"])

    def test_cannot_empty_last_category_or_create_unknown_category(self):
        with self.assertRaisesRegex(ValueError, "Empty categories"):
            run(SAMPLE, "move", source="YABANCI ARŞİVİ",
                target="TÜRK ARŞİVİ", channels=["Turkish abroad"])
        with self.assertRaisesRegex(ValueError, "Unknown category"):
            run(SAMPLE, "copy", source="YEDEKLER",
                target="Invented category", channels=["TRT 1"])

    def test_renamed_parts_reassemble_exactly(self):
        out, _, _ = run(SAMPLE, "recount")
        parts, manifest = parts_for(out, checksum(SAMPLE))
        self.assertEqual(manifest["total_records"], 10)
        self.assertEqual(manifest["source_sha256"], checksum(SAMPLE))
        self.assertEqual(b''.join(parts.values()), out[len(split_records(out)[0]):])
        self.assertTrue(all(logical(category(value)) == entry["group"]
                            for entry in manifest["entries"]
                            for value in split_records(parts[entry["file"]])[1]))


if __name__ == "__main__":
    unittest.main()
