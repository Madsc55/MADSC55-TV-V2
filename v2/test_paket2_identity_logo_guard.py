import unittest

from v2.paket2_identity_logo_guard import review, name_hint, sha

def row(name, group="HABER", ident="", logo="https://example.invalid/logo.png", url="https://example.invalid/feed"):
    return (f'#EXTINF:-1 tvg-id="{ident}" tvg-logo="{logo}" group-title="{group}",{name}\n{url}\n').encode()

class IdentityLogoGuardTests(unittest.TestCase):
    def test_quality_alternatives_and_distinct_names(self):
        raw = b"#EXTM3U\n" + row("DMAX FULL HD") + row("DMAX 2 720P HD") + row("DMAX YEDEK")
        self.assertEqual(review(raw, sha(raw))["shared_logo_candidates"], [])
        raw += row("TLC SD")
        result = review(raw, sha(raw))
        self.assertEqual(len(result["shared_logo_candidates"]), 1)
        self.assertFalse(result["shared_logo_candidates"][0]["publisher_verified"])
        self.assertEqual(name_hint("TRT 1 1080P FHD"), "TRT 1")
        self.assertEqual(name_hint("KANAL 7 HD"), "KANAL 7")

    def test_unique_deterministic_ids_and_reserved_collision(self):
        r = row("ONE", ident="same")
        raw = b"#EXTM3U\n" + r + r + row("ONE HD", ident="same", url="https://example.invalid/alt")
        first = review(raw, sha(raw))
        self.assertEqual(first, review(raw, sha(raw)))
        ids = [r["proposed_tvg_id"] for r in first["proposed_ids"]]
        self.assertEqual(len(set(ids)), 3)
        protected = row("FOREIGN", group="YABANCI ARŞİVİ", ident=ids[0].upper())
        new = raw + protected
        second = review(new, sha(new))
        new_ids = [r["proposed_tvg_id"] for r in second["proposed_ids"]]
        self.assertEqual(len(new_ids), 3)
        self.assertNotIn(ids[0], new_ids)
        self.assertEqual(len(set(new_ids)), 3)
        self.assertFalse(second["publication_allowed"])
        self.assertFalse(second["playlist_modified"])
        self.assertFalse(second["epg_enabled"])

    def test_protected_and_stale(self):
        raw = b"#EXTM3U\n" + row("ONE") + row("FOREIGN", group="YABANCI ARŞİVİ") + row("BROKEN", group="⚠️ ÇALIŞMAYANLAR")
        result = review(raw, sha(raw))
        self.assertEqual(len(result["proposed_ids"]), 1)
        self.assertEqual(result["shared_logo_candidates"], [])
        with self.assertRaises(ValueError):
            review(raw, "0" * 64)

if __name__ == "__main__":
    unittest.main()
