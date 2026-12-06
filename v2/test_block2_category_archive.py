import json
import unittest
from v2.block2_category_archive import transform
from v2.playlist_parts_manager import checksum, split_records
from v2.secure_archive import encrypt, decrypt

class CategoryArchiveTests(unittest.TestCase):
    def test_roundtrip(self):
        raw=b"#EXTM3U\n"+b"".join(f'#EXTINF:-1 group-title="{g} (1)",{g}\nhttps://example.invalid/{i}\n'.encode() for i,g in enumerate(["A","B","C"]))
        spec=dict(authority="OWNER_DIRECT_COMMAND",request="Hide category B",expected_sha256=checksum(raw),category="B",action="hide_category")
        hidden,_,m,cipher=transform(raw,spec,"test-only-fixture-key")
        self.assertEqual(m["total_records"],2)
        restore=dict(spec,expected_sha256=checksum(hidden),action="restore_category")
        restored,_,m,_=transform(hidden,restore,"test-only-fixture-key",cipher)
        self.assertEqual(raw, restored)
        self.assertEqual(m["total_records"],3)
        with self.assertRaises(Exception): transform(hidden,restore,"wrong",cipher)

        # Existing encrypted archives without an ordinal must remain readable.
        archive = json.loads(decrypt(cipher, "test-only-fixture-key"))
        entry = next(iter(archive["categories"].values()))
        entry.pop("position")
        entry.pop("following")
        legacy = encrypt(json.dumps(archive).encode(), "test-only-fixture-key")
        restored, _, _, _ = transform(hidden, restore, "test-only-fixture-key", legacy)
        original_records = split_records(raw)[1]
        self.assertEqual(split_records(restored)[1], [original_records[i] for i in (0, 2, 1)])

        entry["position"] = -1
        invalid = encrypt(json.dumps(archive).encode(), "test-only-fixture-key")
        with self.assertRaisesRegex(ValueError, "Invalid archived category position"):
            transform(hidden, restore, "test-only-fixture-key", invalid)

    def test_multiple_hidden_categories_restore_before_surviving_successors(self):
        raw = b"#EXTM3U\n" + b"".join(
            f'#EXTINF:-1 group-title="{name} (1)",{name}\nhttps://example.invalid/{name}\n'.encode()
            for name in "ABCD"
        )
        current, encrypted = raw, None
        for action, category in (("hide_category", "B"), ("hide_category", "C"),
                                 ("restore_category", "B"), ("restore_category", "C")):
            spec = dict(authority="OWNER_DIRECT_COMMAND", request=f"{action}: {category}",
                        expected_sha256=checksum(current), category=category, action=action)
            current, _, _, encrypted = transform(current, spec, "test-only-fixture-key", encrypted)
        self.assertEqual(current, raw)
