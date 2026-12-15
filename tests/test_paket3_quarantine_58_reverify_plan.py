import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "v2/paket3_quarantine_58_reverify_plan.json"

class TestQuarantineReverifyPlan(unittest.TestCase):
    def test_scope_and_read_only_contract(self):
        p = json.loads(PLAN.read_text(encoding="utf-8"))
        self.assertEqual(p["mode"], "plan_only")
        self.assertEqual(p["deferred_artifact"], 16780848193)
        self.assertEqual(p["expected"], dict(records=18412, parts=22,
            foreign_archive=15872, quarantine=139, deletions=0, additions=0,
            security_gate_unchanged=True, epg_xmltv_unchanged=True, archives_unchanged=True))
        self.assertEqual(p["scope"], dict(quarantine_records=139, quarantine_distinct_urls=102,
            prior_working_records=1006, prioritized_records=58, prioritized_distinct_urls=43,
            channel_keys=29, deferred_records=81))
        self.assertEqual(p["policy"], dict(name_match_is_live_proof=False, automatic_restore=False,
            publication_allowed=False, require_two_fresh_audio_video_samples=True,
            require_publisher_channel_identity=True, require_authorized_source=True,
            require_measured_quality=True, retain_all_original_urls=True, abort_on_inventory_change=True))
        raw = (ROOT / "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
        self.assertEqual(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\x00" + raw).hexdigest(),
                         p["playlist_blob"])
        rows = []
        for record in re.split(r"^#EXTINF:", raw.decode("utf-8"), flags=re.M)[1:]:
            header, *lines = record.splitlines()
            rows.append(dict(position=len(rows)+1, name=header[header.rfind('",')+2:],
                category=re.search(r'group-title="([^"]*)"', header)[1],
                url=next(line for line in lines if line and not line.startswith("#"))))
        self.assertEqual(len(rows), 18412)
        q = {r["position"] for r in rows if "ÇALIŞMAYANLAR" in r["category"]}
        self.assertEqual(len(q), 139)
        self.assertEqual(len({rows[i-1]["url"] for i in q}), 102)
        pool = set(p["prior_working_positions"])
        self.assertEqual(len(pool), 1006)
        self.assertFalse(pool & q)
        self.assertTrue(all(1 <= i <= len(rows) for i in pool))
        records = [r for g in p["groups"] for r in g["records"]]
        self.assertEqual(len({g["channel_key"] for g in p["groups"]}), 29)
        self.assertEqual(len(records), 58)
        self.assertEqual(len({r["url"] for r in records}), 43)
        selected = {r["position"] for r in records}
        deferred = set(p["deferred_positions"])
        self.assertEqual(len(selected), 58)
        self.assertEqual(len(deferred), 81)
        self.assertFalse(selected & deferred)
        self.assertEqual(selected | deferred, q)
        for r in records:
            self.assertEqual(rows[r["position"]-1], {k:v for k,v in r.items() if k != "candidate_positions"})
            self.assertTrue(r["candidate_positions"])
            self.assertTrue(set(r["candidate_positions"]) <= pool)
            for i in r["candidate_positions"]:
                self.assertNotEqual(rows[i-1]["url"].split("#")[0], r["url"].split("#")[0])

if __name__ == "__main__":
    unittest.main()
