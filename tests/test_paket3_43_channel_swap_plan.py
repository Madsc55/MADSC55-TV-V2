import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "v2" / "paket3_43_channel_swap_plan.json"

class TestPaket3SwapPlan(unittest.TestCase):
    def test_scope_and_exact_backup_contract(self):
        plan = json.loads(PLAN.read_text(encoding="utf-8"))
        self.assertEqual(plan["mode"], "plan_only")
        self.assertEqual(plan["deferred_artifact"], 16780848193)
        self.assertEqual(plan["expected"], dict(records=18412, parts=22,
            foreign_archive=15872, quarantine=139, deletions=0,
            security_gate_unchanged=True, epg_xmltv_unchanged=True,
            archives_unchanged=True))
        expected = {"A HABER": (11, "720P HD"), "A SPOR": (7, "1080P FHD"),
                    "ATV": (5, "1080P FHD"), "HABERTÜRK": (6, "1080P FHD"),
                    "TJK TV": (10, "1080P FHD"), "TV8.5": (4, "1080P FHD")}
        positions = []
        for group in plan["groups"]:
            count, label = expected.pop(group["channel"])
            self.assertEqual((len(group["targets"]), group["label"]), (count, label))
            self.assertEqual(set(group["required_exact_backup_urls"]),
                             {r["url"] for r in group["targets"]})
            self.assertNotIn(group["primary_url"], group["required_exact_backup_urls"])
            self.assertEqual({r["url"] for r in group["existing_exact_backup_positions"]},
                             set(group["required_exact_backup_urls"]))
            positions.extend(r["position"] for r in group["targets"])
            if group["channel"] in {"ATV", "HABERTÜRK"}:
                self.assertTrue(any(not r["positions"] for r in group["existing_exact_backup_positions"]))
        self.assertFalse(expected)
        self.assertEqual(len(positions), 43)
        self.assertEqual(len(set(positions)), 43)
        self.assertEqual(plan["scope_records"], 43)
        self.assertEqual({g["channel"]: len(g["records"]) for g in plan["untouched"]},
                         {"NOW": 5, "BABYFİRST": 2})
        self.assertFalse(set(positions) & {r["position"] for g in plan["untouched"] for r in g["records"]})

if __name__ == "__main__":
    unittest.main()
