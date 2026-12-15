"""No-network tests for the read-only stream health monitor (sample data only)."""
import json
import os
import tempfile
import unittest

import stream_health_monitor as m
from stream_health_monitor import DEAD, OK, UNCERTAIN, result


class FakeConnectionError(Exception):
    pass


FakeConnectionError.__name__ = "ConnectionError"


class SSLError(Exception):
    pass


class ReadTimeout(Exception):
    pass


def getter(table):
    """get(url, deadline, cap) backed by {url: (status, data)} or an exception."""
    def get(url, deadline, cap):
        v = table[url]
        if isinstance(v, Exception):
            raise v
        return v[0], url, v[1]
    return get


def probe_av(data):
    return {"video", "audio"}


def probe_none(data):
    return set()


GOOD = b"#EXTM3U\n#EXT-X-TARGETDURATION:4\n#EXTINF:4,\nseg1.ts\n"
SEG = b"\x47" + b"\x00" * 300


class Classification(unittest.TestCase):
    def test_http_dead_only_for_404_and_410(self):
        self.assertEqual(m.classify_http(404)["cls"], DEAD)
        self.assertEqual(m.classify_http(410)["cls"], DEAD)
        self.assertIsNone(m.classify_http(200))

    def test_ambiguous_http_is_uncertain_never_dead(self):
        for code in (400, 401, 403, 405, 429, 451, 500, 502, 503):
            self.assertEqual(m.classify_http(code)["cls"], UNCERTAIN, code)

    def test_exceptions(self):
        self.assertEqual(m.classify_exception(SSLError("x")), result(UNCERTAIN, "ssl_error"))
        self.assertEqual(m.classify_exception(ReadTimeout("x")), result(UNCERTAIN, "timeout"))
        self.assertEqual(m.classify_exception(TimeoutError()), result(UNCERTAIN, "timeout"))
        dns = m.classify_exception(FakeConnectionError("getaddrinfo failed"))
        self.assertEqual(dns, result(DEAD, "dns_error"))
        refused = m.classify_exception(FakeConnectionError("[WinError 10061] refused"))
        self.assertEqual(refused, result(DEAD, "connection_refused"))
        reset = m.classify_exception(FakeConnectionError("Connection reset by peer"))
        self.assertEqual(reset["cls"], UNCERTAIN)
        self.assertEqual(m.classify_exception(ValueError("odd"))["cls"], UNCERTAIN)

    def test_full_flow_ok_dead_uncertain(self):
        base = "http://good.example/live.m3u8"
        table = {base: (200, GOOD), "http://good.example/seg1.ts": (200, SEG)}
        self.assertEqual(m.check_once(base, getter(table), probe_av), result(OK, "ok"))
        self.assertEqual(m.check_once(base, getter(table), probe_none), result(UNCERTAIN, "ffprobe_no_streams"))
        self.assertEqual(m.check_once(base, getter(table), lambda d: None), result(UNCERTAIN, "ffprobe_unavailable"))
        gone = {"http://h.example/a": (404, b"")}
        self.assertEqual(m.check_once("http://h.example/a", getter(gone), probe_av), result(DEAD, "http_404"))
        forb = {"http://h.example/a": (403, b"")}
        self.assertEqual(m.check_once("http://h.example/a", getter(forb), probe_av)["cls"], UNCERTAIN)
        slow = {"http://h.example/a": ReadTimeout("t")}
        self.assertEqual(m.check_once("http://h.example/a", getter(slow), probe_av), result(UNCERTAIN, "timeout"))

    def test_empty_or_invalid_manifests_are_dead(self):
        u = "http://h.example/a"
        cases = {
            b"#EXTM3U\n#EXT-X-TARGETDURATION:4\n": "empty_manifest",
            b"<html>login</html>": "not_media_html",
            b"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1\n": "empty_manifest",
        }
        for body, reason in cases.items():
            self.assertEqual(m.check_once(u, getter({u: (200, body)}), probe_av), result(DEAD, reason))
        self.assertEqual(m.check_once(u, getter({u: (200, b"")}), probe_av), result(DEAD, "empty_body"))
        table = {u: (200, GOOD), "http://h.example/seg1.ts": (404, b"")}
        self.assertEqual(m.check_once(u, getter(table), probe_av), result(DEAD, "segment_error"))
        table = {u: (200, GOOD), "http://h.example/seg1.ts": (200, b"<html>x</html>")}
        self.assertEqual(m.check_once(u, getter(table), probe_av), result(DEAD, "segment_is_html"))

    def test_final_of_run(self):
        self.assertEqual(m.final_of([result(DEAD, "dns_error"), result(OK, "ok")])["cls"], OK)
        self.assertEqual(m.final_of([result(DEAD, "dns_error")] * 3), result(DEAD, "dns_error"))
        self.assertEqual(m.final_of([result(DEAD, "dns_error"), result(DEAD, "http_404")])["cls"], UNCERTAIN)
        self.assertEqual(m.final_of([result(DEAD, "dns_error"), result(UNCERTAIN, "timeout")])["cls"], UNCERTAIN)


def hist(**days):
    """{'d1': ('DEAD','dns_error')} -> days mapping."""
    return {d: {"cls": c, "reason": r} for d, (c, r) in days.items()}


class Streak(unittest.TestCase):
    def test_three_distinct_days_same_error(self):
        d = hist(**{"2026-12-01": (DEAD, "dns_error"), "2026-12-08": (DEAD, "dns_error"),
                    "2026-12-15": (DEAD, "dns_error")})
        self.assertEqual(m.streak(d, DEAD), 3)

    def test_uncertain_or_ok_in_between_resets(self):
        d = hist(**{"2026-12-01": (DEAD, "dns_error"), "2026-12-08": (UNCERTAIN, "timeout"),
                    "2026-12-15": (DEAD, "dns_error")})
        self.assertEqual(m.streak(d, DEAD), 1)
        d = hist(**{"2026-12-01": (DEAD, "dns_error"), "2026-12-08": (OK, "ok"),
                    "2026-12-15": (DEAD, "dns_error")})
        self.assertEqual(m.streak(d, DEAD), 1)

    def test_different_error_resets(self):
        d = hist(**{"2026-12-01": (DEAD, "http_404"), "2026-12-08": (DEAD, "dns_error"),
                    "2026-12-15": (DEAD, "dns_error")})
        self.assertEqual(m.streak(d, DEAD), 2)

    def test_latest_not_matching_is_zero(self):
        d = hist(**{"2026-12-01": (DEAD, "dns_error"), "2026-12-15": (OK, "ok")})
        self.assertEqual(m.streak(d, DEAD), 0)
        self.assertEqual(m.streak(d, OK), 1)

    def test_same_day_twice_counts_once(self):
        h = {}
        m.record_day(h, "k", "h.example", "2026-12-15", result(DEAD, "dns_error"))
        m.record_day(h, "k", "h.example", "2026-12-15", result(DEAD, "dns_error"))
        self.assertEqual(m.streak(h["records"]["k"]["days"], DEAD), 1)

    def test_prune_old_days(self):
        h = {}
        m.record_day(h, "k", "h", "2026-01-01", result(DEAD, "dns_error"))
        m.record_day(h, "k2", "h", "2026-12-15", result(OK, "ok"))
        m.prune(h, "2026-12-15", keep_days=90)
        self.assertNotIn("k", h["records"])
        self.assertIn("k2", h["records"])


def rec(name, group, url, tvg=""):
    return {"line": 1, "group": group, "tvg_id": tvg, "name": name, "url": url}


U_DEAD, U_OK, U_BAD2, U_UNC, U_BACK = ("http://a.example/1", "http://b.example/2", "http://c.example/3",
                                       "http://d.example/4", "http://e.example/5")
NATIONAL = "🇹🇷 ULUSAL-HEPSİ (3)"
NOTWORK = "⚠️ ÇALIŞMAYANLAR (2)"


class Report(unittest.TestCase):
    def history(self):
        h = {}
        for day in ("2026-12-01", "2026-12-08", "2026-12-15"):
            m.record_day(h, m.url_key(U_DEAD), "a.example", day, result(DEAD, "dns_error"))
            m.record_day(h, m.url_key(U_BAD2), "c.example", day, result(DEAD, "dns_error"))
            m.record_day(h, m.url_key(U_BACK), "e.example", day, result(OK, "ok"))
        for day in ("2026-12-01", "2026-12-08", "2026-12-15"):
            m.record_day(h, m.url_key(U_UNC), "d.example", day, result(UNCERTAIN, "http_403"))
        m.record_day(h, m.url_key(U_OK), "b.example", "2026-12-15", result(OK, "ok"))
        return h

    def build(self, **kw):
        recs = [rec("TV A 1080P", NATIONAL, U_DEAD),
                rec("TV A 720P", NATIONAL, U_OK),
                rec("TV B", NATIONAL, U_BAD2),
                rec("TV C", NATIONAL, U_UNC),
                rec("TV D", NOTWORK, U_BACK)]
        today = {m.url_key(U_DEAD): result(DEAD, "dns_error"), m.url_key(U_OK): result(OK, "ok"),
                 m.url_key(U_BAD2): result(DEAD, "dns_error"), m.url_key(U_UNC): result(UNCERTAIN, "http_403"),
                 m.url_key(U_BACK): result(OK, "ok")}
        return m.build_report(recs, today, self.history(), "2026-12-15", **kw)

    def row(self, report, name):
        return next(r for r in report["records"] if r["channel"] == name)

    def test_candidates_need_three_days_of_the_same_clear_error(self):
        r = self.build()
        self.assertEqual({c["channel"] for c in r["candidates"]}, {"TV A 1080P", "TV B"})
        self.assertEqual(self.row(r, "TV A 1080P")["dead_streak_days"], 3)

    def test_fewer_days_is_not_a_candidate(self):
        r = self.build(candidate_days=4)
        self.assertEqual(r["candidates"], [])

    def test_uncertain_is_never_a_candidate(self):
        r = self.build()
        row = self.row(r, "TV C")
        self.assertFalse(row["candidate"])
        self.assertEqual(row["result"], UNCERTAIN)

    def test_other_working_record_flag(self):
        r = self.build()
        self.assertTrue(self.row(r, "TV A 1080P")["has_other_working_record"])   # TV A 720P is OK
        self.assertFalse(self.row(r, "TV B")["has_other_working_record"])
        self.assertFalse(self.row(r, "TV A 720P")["has_other_working_record"])

    def test_same_tvg_id_links_channels(self):
        recs = [rec("X FHD", NATIONAL, U_DEAD, tvg="x.tr"), rec("Totally Different", NATIONAL, U_OK, tvg="x.tr")]
        today = {m.url_key(U_DEAD): result(DEAD, "dns_error"), m.url_key(U_OK): result(OK, "ok")}
        r = m.build_report(recs, today, self.history(), "2026-12-15")
        self.assertTrue(self.row(r, "X FHD")["has_other_working_record"])

    def test_ok_record_in_not_working_category_does_not_count_as_other_working(self):
        recs = [rec("TV Z", NATIONAL, U_DEAD), rec("TV Z", NOTWORK, U_BACK)]
        today = {m.url_key(U_DEAD): result(DEAD, "dns_error"), m.url_key(U_BACK): result(OK, "ok")}
        r = m.build_report(recs, today, self.history(), "2026-12-15")
        national = next(x for x in r["records"] if x["category"] == NATIONAL)
        self.assertFalse(national["has_other_working_record"])

    def test_rollback_candidates_only_from_not_working_category(self):
        r = self.build()
        self.assertEqual([x["channel"] for x in r["rollback_candidates"]], ["TV D"])
        self.assertEqual(self.build(rollback_days=4)["rollback_candidates"], [])
        self.assertFalse(self.row(r, "TV A 720P")["rollback_candidate"])

    def test_records_in_not_working_are_never_move_candidates(self):
        recs = [rec("TV D", NOTWORK, U_BAD2)]
        today = {m.url_key(U_BAD2): result(DEAD, "dns_error")}
        r = m.build_report(recs, today, self.history(), "2026-12-15")
        self.assertEqual(r["candidates"], [])

    def test_report_and_history_contain_hosts_only(self):
        r = self.build()
        text = json.dumps(r, ensure_ascii=False) + json.dumps(self.history())
        self.assertNotIn("http://", text)
        self.assertIn("a.example", text)


class Safety(unittest.TestCase):
    def test_run_checks_respects_concurrency_cap_and_retries(self):
        import threading
        live, peak, calls = [0], [0], {}
        lock = threading.Lock()

        def check(u):
            with lock:
                live[0] += 1
                peak[0] = max(peak[0], live[0])
                calls[u] = calls.get(u, 0) + 1
            import time
            time.sleep(0.01)
            with lock:
                live[0] -= 1
            return result(DEAD, "dns_error") if u.endswith("dead") else result(OK, "ok")

        urls = [f"http://h{i}.example/{'dead' if i % 2 else 'ok'}" for i in range(40)]
        sleeps = []
        out = m.run_checks(urls, 3, 30, 99, check=check, sleep=sleeps.append)
        self.assertLessEqual(peak[0], 10)
        self.assertEqual(sleeps, [30, 30])
        self.assertTrue(all(calls[u] == 3 for u in urls if u.endswith("dead")))
        self.assertTrue(all(calls[u] == 1 for u in urls if u.endswith("ok")))
        self.assertEqual(out[urls[1]], result(DEAD, "dns_error"))

    def test_refuses_repo_path_that_git_does_not_ignore(self):
        root = tempfile.mkdtemp()
        with self.assertRaises(SystemExit):
            m.ensure_untracked_output(os.path.join(root, "x.json"), root, check=lambda p: False)
        m.ensure_untracked_output(os.path.join(root, "x.json"), root, check=lambda p: True)
        m.ensure_untracked_output(os.path.join(tempfile.gettempdir(), "elsewhere.json"), root, check=lambda p: False)

    def test_main_never_touches_playlist_and_saves_hosts_only(self):
        tmp = tempfile.mkdtemp()
        pl = os.path.join(tmp, "p.m3u8")
        body = ('#EXTM3U\n#EXTINF:-1 group-title="🇹🇷 ULUSAL-HEPSİ (1)",TV A\nhttp://secret.example/token123/live.m3u8\n')
        with open(pl, "wb") as f:
            f.write(body.encode("utf-8"))
        before = m.sha256_file(pl)
        orig = m.run_checks
        m.run_checks = lambda urls, *a, **k: {u: result(DEAD, "dns_error") for u in urls}
        try:
            code = m.main(["--playlist", pl, "--history", os.path.join(tmp, "h.json"),
                           "--report-dir", tmp, "--date", "2026-12-15"])
        finally:
            m.run_checks = orig
        self.assertEqual(code, 0)
        self.assertEqual(m.sha256_file(pl), before)
        saved = ""
        for name in ("h.json", "stream_health_report_2026-12-15.json"):
            with open(os.path.join(tmp, name), encoding="utf-8") as f:
                saved += f.read()
        self.assertNotIn("token123", saved)
        self.assertNotIn("http://", saved)
        self.assertIn("secret.example", saved)

    def test_main_aborts_and_saves_nothing_if_playlist_changes(self):
        tmp = tempfile.mkdtemp()
        pl = os.path.join(tmp, "p.m3u8")
        with open(pl, "wb") as f:
            f.write('#EXTM3U\n#EXTINF:-1 group-title="📺 HABER (1)",TV\nhttp://h.example/a\n'.encode("utf-8"))

        def mutate(urls, *a, **k):
            with open(pl, "ab") as f:
                f.write(b"#changed\n")
            return {u: result(OK, "ok") for u in urls}
        orig = m.run_checks
        m.run_checks = mutate
        try:
            code = m.main(["--playlist", pl, "--history", os.path.join(tmp, "h.json"),
                           "--report-dir", tmp, "--date", "2026-12-15"])
        finally:
            m.run_checks = orig
        self.assertEqual(code, 3)
        self.assertFalse(os.path.exists(os.path.join(tmp, "h.json")))


if __name__ == "__main__":
    unittest.main()
