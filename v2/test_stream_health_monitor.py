import json
import unittest
from v2 import stream_health_monitor as m

TODAY = "2026-12-16"
DATES = ("2026-12-14", "2026-12-15", TODAY)
H = "a" * 64
U = "b" * 64

def raw_history(history):
    return json.dumps(history, sort_keys=True).encode()

def history(status=m.DEAD, reason="http_404", dates=DATES):
    doc = {"version": 1, "records": {}}
    for date in dates:
        m.append_observation(doc, U, date, m.outcome(status, reason))
    return doc

def row(n=1, category="🇹🇷 ULUSAL-HEPSİ (365)", alternative=True):
    return dict(record_sha256=f"{n:064x}", url_sha256=U, host="tv.example",
                channel="TV HD", category=category, alternative_verified=alternative)

def report(rows, doc=None, trusted=True):
    raw = raw_history(history() if doc is None else doc)
    return m.dry_run_report(rows, today=TODAY, playlist_sha256=H, history_raw=raw,
                            expected_history_sha256=m.digest(raw), trusted_history=trusted)

class HealthPolicyTests(unittest.TestCase):
    def test_mixed_ok_and_dead_is_not_restore_evidence(self):
        samples = [m.outcome(m.OK,"decoded_av"),m.outcome(m.DEAD,"http_404")]
        self.assertEqual(m.aggregate(samples)["status"],m.UNCERTAIN)

    def test_uri_tag_manifest_is_not_empty(self):
        body=b'#EXTM3U\n#EXT-X-PART:DURATION=0.3,URI="part.ts"\n'
        self.assertEqual(m.classify_manifest(body,manifest_expected=True,complete=True)["status"],m.UNCERTAIN)

    def test_channel_24_7_label_is_not_url_path(self):
        self.assertEqual(m.safe_label("TV [NOT 24/7]"),"TV [NOT 24/7]")
        with self.assertRaises(ValueError):
            m.safe_label("TV https://example.com/24/7")

    def test_only_exact_http_errors(self):
        for status in (404, 410):
            self.assertEqual(m.classify_http(status)["status"], m.DEAD)
        for status in (401, 403, 429, 451, 500, 301):
            self.assertEqual(m.classify_http(status)["status"], m.UNCERTAIN)

    def test_exceptions_never_dead(self):
        for reason in ("dns", "connection", "ssl", "timeout", "redirect_loop"):
            self.assertEqual(m.classify_exception(reason)["status"], m.UNCERTAIN)
        with self.assertRaises(ValueError):
            m.outcome(m.DEAD, "dns")

    def test_only_complete_confirmed_manifest(self):
        for body in (b"", b"<html>login</html>", b"#EXTM3U\n#EXT-X-VERSION:3\n"):
            self.assertEqual(m.classify_manifest(body, manifest_expected=True, complete=True)["status"], m.DEAD)
            self.assertEqual(m.classify_manifest(body, manifest_expected=True, complete=False)["status"], m.UNCERTAIN)
            self.assertEqual(m.classify_manifest(body, manifest_expected=False, complete=True)["status"], m.UNCERTAIN)
        self.assertEqual(m.classify_manifest(b"#EXTM3U\n#EXTINF:4,\nx.ts\n", manifest_expected=True, complete=True)["status"], m.UNCERTAIN)

    def test_gaps_and_conflicts_reset(self):
        self.assertEqual(report([row()], history(dates=("2026-12-12","2026-12-14",TODAY)))["candidate_count"], 0)
        for outcome in (m.outcome(m.OK,"decoded_av"), m.outcome(m.UNCERTAIN,"dns"), m.outcome(m.DEAD,"http_410")):
            doc = history()
            m.append_observation(doc,U,DATES[1],outcome)
            self.assertEqual(report([row()],doc)["candidate_count"],0)

    def test_homogeneous_uncertain_reasons_preserved(self):
        for reason in ("dns", "connection", "ssl", "timeout"):
            obs = m.outcome(m.UNCERTAIN, reason)
            self.assertEqual(m.aggregate([obs]), obs)
            self.assertEqual(m.aggregate([obs, obs]), obs)

    def test_distinct_confirmed_daily_reasons_keep_three_day_streak(self):
        doc = {"version": 1, "records": {}}
        for date, reason in zip(DATES, ("http_404", "http_410", "empty_manifest")):
            for _ in range(3):
                m.append_observation(doc, U, date, m.outcome(m.DEAD, reason))
        self.assertEqual(m.streak(doc["records"][U], TODAY, m.DEAD), 3)
        self.assertEqual(report([row()], doc)["candidate_count"], 1)

    def test_duplicate_day_does_not_count_and_history_is_retained(self):
        doc = history(dates=(TODAY,TODAY,TODAY))
        m.append_observation(doc,U,"2025-01-01",m.outcome(m.DEAD,"http_404"))
        self.assertEqual(report([row()],doc)["candidate_count"],0)
        self.assertEqual(len(doc["records"][U][TODAY]),3)
        self.assertIn("2025-01-01",doc["records"][U])

    def test_history_integrity_and_authentication_fail_closed(self):
        raw = raw_history(history())
        with self.assertRaises(ValueError):
            m.load_history(raw,"c"*64)
        self.assertEqual(report([row()],trusted=False)["candidate_count"],0)
        self.assertFalse(report([row()],trusted=False)["automatic_move_allowed"])
        bad = b'{"version":1,"version":1,"records":{}}'
        with self.assertRaises(ValueError):
            m.load_history(bad,m.digest(bad))

    def test_favorites_foreign_last_alternative(self):
        rows=[row(1),row(2,"⭐ FAVORİLER (1)"),row(3,"FAVORİLER 1"),
              row(4,"FAVORİLER 2"),row(5,"YABANCI ARŞİVİ (15872)"),
              row(6,alternative=False),row(7,"⚠️ ÇALIŞMAYANLAR (139)")]
        out=report(rows)
        self.assertEqual(out["candidate_count"],1)
        self.assertEqual(len(out["manual_decisions"]),4)
        self.assertTrue(out["dry_run"])
        self.assertFalse(out["automatic_merge_allowed"])

    def test_limit_applies_to_records_not_urls(self):
        self.assertEqual(len(report([row(i) for i in range(1,11)])["candidates"]),10)
        out=report([row(i) for i in range(1,12)])
        self.assertTrue(out["unusual_candidate_count"])
        self.assertEqual(out["candidate_count"],11)
        self.assertEqual(out["candidates"],[])

    def test_recovery_report_only(self):
        out=report([row(1,"⚠️ ÇALIŞMAYANLAR (139)")],history(m.OK,"decoded_av"))
        self.assertEqual(out["candidate_count"],0)
        self.assertEqual(out["restore_report"][0]["action"],"REPORT_ONLY")

    def test_host_only_and_hashes(self):
        out=report([row()])
        self.assertIn("tv.example",json.dumps(out))
        self.assertNotIn("://",json.dumps(out))
        bad=row(); bad["host"]="tv.example/secret"
        with self.assertRaises(ValueError):
            report([bad])
        bad=row(); bad["channel"]="https://example.com/secret"
        with self.assertRaises(ValueError):
            report([bad])

    def test_no_future_or_duplicate_records(self):
        with self.assertRaises(ValueError):
            report([row(),row()])
        doc=history()
        m.append_observation(doc,U,"2026-12-17",m.outcome(m.DEAD,"http_404"))
        with self.assertRaises(ValueError):
            report([row()],doc)

if __name__ == "__main__":
    unittest.main()
