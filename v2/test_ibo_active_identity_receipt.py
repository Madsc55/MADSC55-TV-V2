"""Verify the exact, proposed IBO identity changes against their base revision."""

import json
import subprocess
import unittest

from v2.active_target_tv_audit import ACTIVE, select
from v2.channel_command_engine import record_url
from v2.final_ibo_identity_audit import reconcile_scope, sha
from v2.ibo_import_visibility_audit import record_fields
from v2.package_b_physical_publish import edit_record
from v2.playlist_parts_manager import PARTS, PLAYLIST, ROOT, split_records, verified_parts
from v2.shared_url_identity import normalized_url


class ActiveIdentityReceiptTests(unittest.TestCase):
    def test_production_gate_rejects_altered_candidate_or_scope(self):
        from v2.main_actions_security_gate import safe_exact_active_ibo_ids

        manifest = json.loads((ROOT / "v2/ibo_authorized_change.json").read_text())
        raw = PLAYLIST.read_bytes()
        self.assertTrue(safe_exact_active_ibo_ids(ROOT, raw, manifest))
        self.assertFalse(safe_exact_active_ibo_ids(ROOT, raw + b"\n", manifest))
        self.assertFalse(safe_exact_active_ibo_ids(ROOT, raw, {**manifest, "owner_override": True}))
        self.assertFalse(safe_exact_active_ibo_ids(ROOT, raw, {**manifest, "channels": ["OTHER"]}))

    def test_exact_proposal(self):
        receipt = json.loads((ROOT / "v2/reports/ibo-active-identity-review.json").read_text())
        before = subprocess.check_output(
            ["git", "show", f"{receipt['base_commit']}:{PLAYLIST.name}"], cwd=ROOT
        )
        after = PLAYLIST.read_bytes()
        self.assertEqual(sha(before), receipt["base_sha256"])
        self.assertEqual(sha(after), receipt["result_sha256"])
        header, original = split_records(before)
        new_header, candidate = split_records(after)
        self.assertEqual(header, new_header)
        self.assertEqual(len(original), len(candidate))
        rebuilt, manifest = verified_parts(PARTS)
        self.assertEqual(rebuilt, after)
        self.assertEqual(len(manifest["entries"]), 22)

        rows, _ = select(before, owner_category_review=True)
        active_positions = {row["position"] for row in rows if row["category"] in ACTIVE}
        expected = list(original)
        changed = set()
        for group in (*receipt["accepted"], *receipt["partial"]):
            urls_by_id = {}
            ids_by_url = {}
            for claim in group["occurrences"]:
                pos = claim["position"]
                self.assertIn(pos, active_positions)
                record = original[pos - 1]
                self.assertEqual(sha(record), claim["record_sha256"])
                url = record_url(record)
                self.assertEqual(sha(url.encode()), claim["url_sha256"])
                self.assertEqual(claim["http_head"], 200)
                old_id = record_fields(record)[0][b"tvg-id"][0].decode()
                self.assertEqual(old_id.casefold(), group["original_id"])
                new_id = claim["tvg_id"]
                normalized = normalized_url(url)
                self.assertEqual(urls_by_id.setdefault(new_id, normalized), normalized)
                self.assertEqual(ids_by_url.setdefault(normalized, new_id), new_id)
                if pos == group["canonical_position"]:
                    self.assertEqual(new_id, group["original_id"])
                    self.assertTrue(url.startswith("https://"))
                if new_id != group["original_id"]:
                    self.assertNotIn(pos, changed)
                    changed.add(pos)
                    expected[pos - 1] = edit_record(record, {"tvg-id": new_id})
            for pos in group.get("unverified_positions", []):
                self.assertIn(pos, active_positions)
                self.assertNotIn(pos, changed)
                self.assertEqual(candidate[pos - 1], original[pos - 1])
        self.assertEqual(sorted(changed), receipt["changed_positions"])
        self.assertEqual(expected, candidate)
        remaining = reconcile_scope(after, sha(after))["selected_active_only_groups"]
        self.assertEqual(remaining, receipt["active_groups_after"])
        self.assertEqual(remaining, len(receipt["pending"]))


if __name__ == "__main__":
    unittest.main()
