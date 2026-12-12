
"""Package 5: serial OWNER command lifecycle in temporary storage only."""
import json
import secrets
import tempfile
import unittest
from pathlib import Path
from v2.block2_owner_integration import parse_command, bind_exact_selectors, bind_category_swap, proposal
from v2.block2_metadata_commands import prepare_edit
from v2.block2_archive_proposal import archive_selection, exclusion_index
from v2.block2_category_archive import transform
from v2.playlist_parts_manager import checksum, split_records
from v2.shared_url_identity import url_hashes
from v2.secure_archive import decrypt
from v2.owner_physical_pr import build_proposal, verify_payloads, PLAYLIST, AUTH
from v2.test_block3_turkic_admission import candidate
from unittest.mock import patch


class Package5IsolatedAcceptance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "fixture.m3u"
        self.original = b"#EXTM3U\n" + b"".join(
            f'#EXTINF:-1 group-title="{g} (1)",{g}\nhttps://example.invalid/{g.lower()}\n'.encode()
            for g in ("A", "B", "C", "YEDEKLER"))
        self.path.write_bytes(self.original)
        self.secret = secrets.token_hex(32)

    def spec(self, text):
        raw = self.path.read_bytes()
        return bind_exact_selectors(raw, bind_category_swap(raw, parse_command(text, checksum(raw))))

    def persist(self, result, parts, manifest):
        self.assertEqual(manifest["source_sha256"], checksum(self.path.read_bytes()))
        self.assertEqual(bytes.fromhex(manifest["header_hex"]) +
                         b"".join(parts[e["file"]] for e in manifest["entries"]), result)
        self.path.write_bytes(result)
        self.assertEqual(self.path.read_bytes(), result)

    def edit(self, command):
        self.persist(*prepare_edit(self.path.read_bytes(), self.spec(command), set()))

    def test_51_channel_add_edit_delete_lifecycle(self):
        self.edit('"NEW" kanalını "https://example.invalid/new" adresiyle "A" kategorisine ekle')
        self.edit('"A" kategorisinin 2. sırasındaki kanalın adını "RENAMED" olarak değiştir')
        raw = self.path.read_bytes()
        self.assertIn(b",RENAMED\n", raw)
        spec = self.spec('"A" kategorisinin 2. sırasındaki kanalı sil')
        spec["positions"] = [2]
        result, parts, manifest, archive = archive_selection(raw, spec, self.secret)
        self.persist(result, parts, manifest)
        self.assertEqual(self.path.read_bytes(), self.original)
        self.assertTrue(url_hashes("https://example.invalid/new") <= exclusion_index(archive, self.secret, all_records=True))

    def test_52_move_copy_membership(self):
        raw = self.path.read_bytes()
        forbidden = '"A" kategorisinin 1. sırasındaki kanalı "YEDEKLER" kategorisinin sonuna kopyala'
        with self.assertRaisesRegex(ValueError, "Copy requires FAVORİLER or ULUSAL-HEPSİ"):
            proposal(raw, self.spec(forbidden))
        self.assertEqual(self.path.read_bytes(), raw)

        move = '"B" kategorisinin 1. sırasındaki kanalı "YEDEKLER" kategorisinin başına taşı'
        with self.assertRaisesRegex(ValueError, "Empty categories are forbidden"):
            proposal(raw, self.spec(move))
        self.assertEqual(self.path.read_bytes(), raw)

        original_b = b'#EXTINF:-1 group-title="B (1)",B\nhttps://example.invalid/b\n'
        kept_b = b'#EXTINF:-1 group-title="B (2)",B KEEP\nhttps://example.invalid/b-keep\n'
        self.assertIn(original_b, raw)
        raw = raw.replace(original_b, original_b.replace(b"B (1)", b"B (2)") + kept_b)
        self.path.write_bytes(raw + (
            '#EXTINF:-1 group-title="FAVORİLER (1)",SEED\n'
            'https://example.invalid/favorite\n'
        ).encode())
        command = '"A" kategorisinin 1. sırasındaki kanalı "FAVORİLER" kategorisinin sonuna kopyala'
        result, parts, manifest, _, _ = proposal(self.path.read_bytes(), self.spec(command))
        self.persist(result, parts, manifest)
        self.assertEqual(result.count(b"https://example.invalid/a\n"), 2)
        self.assertIn(b'group-title="FAVOR\xc4\xb0LER (2)",A', result)
        result, parts, manifest, _, _ = proposal(self.path.read_bytes(), self.spec(move))
        self.persist(result, parts, manifest)
        self.assertEqual(result.count(b"https://example.invalid/b\n"), 1)
        self.assertIn(b'group-title="B (1)",B KEEP', result)
        self.assertEqual(len(split_records(result)[1]), 7)

    def test_53_category_create_and_order(self):
        self.edit('"NEW" kanalını "https://example.invalid/new" adresiyle yeni "D" kategorisine ekle')
        self.edit('Kategorileri "D", "C", "B", "A", "YEDEKLER" sırasına göre düzenle')
        self.assertIn(b'group-title="D (1)"', split_records(self.path.read_bytes())[1][0])
        self.assertEqual(len(split_records(self.path.read_bytes())[1]), 5)

    def test_54_category_hide_remove_and_recover(self):
        for verb in ("gizle", "kaldır"):
            result, parts, manifest, archive = transform(
                self.path.read_bytes(), self.spec(f'"B" kategorisini {verb}'), self.secret)
            self.persist(result, parts, manifest)
            backup = self.root / (verb + ".enc")
            backup.write_bytes(archive)
            self.assertNotIn(b"https://example.invalid/b\n", result)
            result, parts, manifest, _ = transform(
                self.path.read_bytes(), self.spec('"B" kategorisini geri yükle'),
                self.secret, backup.read_bytes())
            self.persist(result, parts, manifest)
            self.assertEqual(result, self.original)

    def test_55_chat_command_to_physical_proposal_and_stale_rejection(self):
        raw = self.path.read_bytes()
        command = '"A" kategorisinin 1. sırasındaki kanalın adını "NEW" olarak değiştir'
        observations = [candidate("https://example.invalid/" + g) for g in ("a", "b", "c", "yedekler")]
        out = self.root / "proposal"
        with patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()), patch(
                "v2.package_a_transaction.mandatory_category_blocks", return_value=set()):
            files = build_proposal(raw, command, checksum(raw), b"fixture", observations, {}, "", out)
            receipt = json.loads(files[AUTH])
            self.assertEqual(receipt["request"], command)
            self.assertEqual(verify_payloads(files, checksum(raw)), checksum((out / PLAYLIST).read_bytes()))
            with self.assertRaises(ValueError):
                build_proposal(raw, command, "0" * 64, b"fixture", observations, {}, "", self.root / "rejected")
        self.assertFalse((self.root / "rejected").exists())
        self.assertEqual(self.path.read_bytes(), self.original)
