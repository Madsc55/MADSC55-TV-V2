"""Read-only fixtures for exact OWNER transfer proposal conservation."""
import unittest
from unittest.mock import patch

from v2 import block2_owner_integration as integration
from playlist_parts_manager import checksum, split_records


def row(category, name, url, *, tag=""):
    return (f'#EXTINF:-1 {tag}group-title="{category}",{name}\r\n'
            f'#EXTVLCOPT:program=1\r\n{url}\r\n').encode()


class OwnerTransferMembershipTests(unittest.TestCase):
    def setUp(self):
        self.shared = "https://fixture.invalid/a"
        self.raw = b"#EXTM3U\r\n" + b"".join([
            row("HABER (3)", "One", self.shared),
            row("HABER (3)", "One Regional", self.shared, tag='tvg-id="regional" '),
            row("HABER (3)", "Two", "https://fixture.invalid/b"),
            row("ULUSAL-HEPSİ (1)", "National", "https://fixture.invalid/n"),
            row("FAVORİLER (1)", "Favorite", "https://fixture.invalid/f"),
            row("TÜRK ARŞİVİ (1)", "Archive", "https://fixture.invalid/t"),
            row("YABANCI ARŞİVİ (1)", "Foreign", "https://fixture.invalid/w"),
        ])

    def spec(self, action, target, *, position=1, raw=None):
        return dict(authority="OWNER_DIRECT_COMMAND", request="Explicit fixture command",
                    expected_sha256=checksum(self.raw if raw is None else raw),
                    action=action, source="HABER", target=target, channels=[{"position": position}])

    def test_move_keeps_same_url_variant_and_unrelated_archives(self):
        result, parts, m, _, _ = integration.proposal(self.raw, self.spec("move", "TÜRK ARŞİVİ"))
        self.assertIn(b'tvg-id="regional" group-title="HABER (2)",One Regional', result)
        self.assertIn('group-title="TÜRK ARŞİVİ (2)",One'.encode(), result)
        self.assertEqual(split_records(result)[1][-1], split_records(self.raw)[1][-1])
        self.assertEqual(bytes.fromhex(m["header_hex"]) + b"".join(parts[e["file"]] for e in m["entries"]), result)

    def test_archive_default_still_moves_to_existing_main_archive(self):
        raw = self.raw.replace("TÜRK ARŞİVİ".encode(), "ANA ARŞİV".encode())
        spec = self.spec("archive", "ANA ARŞİV", raw=raw)
        spec.pop("target")
        result, *_ = integration.proposal(raw, spec)
        self.assertIn('group-title="ANA ARŞİV (2)",One'.encode(), result)

    def test_copy_preserves_source_and_does_not_duplicate_exact_favorite(self):
        first, *_ = integration.proposal(self.raw, self.spec("copy", "FAVORİLER"))
        second, *_ = integration.proposal(first, self.spec("copy", "FAVORİLER", raw=first))
        self.assertEqual(first, second)
        self.assertEqual(len(split_records(first)[1]), len(split_records(self.raw)[1]) + 1)

    def test_copy_to_national_still_requires_a_missing_exact_url(self):
        result, *_ = integration.proposal(self.raw, self.spec("copy", "ULUSAL-HEPSİ"))
        with self.assertRaisesRegex(ValueError, "missing URLs"):
            integration.proposal(result, self.spec("copy", "ULUSAL-HEPSİ", position=2, raw=result))

    def test_same_url_tvg_id_or_player_option_changes_are_rejected(self):
        spec = self.spec("move", "TÜRK ARŞİVİ")
        moved, _, _, status, report = integration.proposal(self.raw, spec)
        for old, new in ((b'tvg-id="regional"', b'tvg-id="different"'),
                         (b'#EXTVLCOPT:program=1', b'#EXTVLCOPT:program=2')):
            with self.subTest(old=old):
                with patch.object(integration, "operate", return_value=(moved.replace(old, new, 1), status, report)):
                    with self.assertRaisesRegex(ValueError, "unselected record"):
                        integration.proposal(self.raw, spec)

    def test_rejects_copying_the_wrong_variant_of_the_same_url(self):
        spec = self.spec("copy", "FAVORİLER")
        correct, _, _, status, report = integration.proposal(self.raw, spec)
        wrong = correct.replace('group-title="FAVORİLER (2)",One\r\n'.encode(),
                                'group-title="FAVORİLER (2)",One Regional\r\n'.encode(), 1)
        self.assertNotEqual(correct, wrong)
        with patch.object(integration, "operate", return_value=(wrong, status, report)):
            with self.assertRaisesRegex(ValueError, "category membership"):
                integration.proposal(self.raw, spec)
