#!/usr/bin/env python3
"""Offline fixtures for V2 discovery regressions. No network or playlist writes."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from discover import entries, discover, turkish_candidate

def playlist(*items):
    return "#EXTM3U\n" + "".join(
        f'#EXTINF:-1 tvg-id="{tvg}" group-title="{group}",{name}\n{url}\n'
        for tvg, group, name, url in items
    )

class DiscoveryOfflineRegression(unittest.TestCase):
    def test_offline_snapshot_and_comparison_fail_closed(self):
        import sys
        from unittest.mock import patch
        import discover as module
        for flags in (["--offline", "--snapshot-output"], ["--offline", "--previous-report", "old.json"], ["--limit", "-1"]):
            with self.subTest(flags=flags), patch.object(sys, "argv", ["discover.py", *flags]):
                with self.assertRaises(SystemExit) as raised:
                    module.main()
                self.assertEqual(raised.exception.code, 2)

    def test_source_loss_audit_integration_contract(self):
        import inspect
        import discover as module
        body = inspect.getsource(module.main)
        self.assertIn("--previous-report", body)
        self.assertIn("source_loss_audit", body)
        self.assertIn("compare(previous, result)", body)

    def test_snapshot_gate_checks_source_loss_before_writing(self):
        import inspect
        import discover as module
        body = inspect.getsource(module.main)
        gate = body.index('if args.snapshot_output and args.previous_report:')
        write = body.index('private.write_text(')
        self.assertLess(gate, write)
        self.assertIn('Snapshot blocked: source-loss regression requires review', body)

    def test_permanent_source_failures_do_not_retry(self):
        import socket
        from urllib.error import HTTPError, URLError
        from unittest.mock import patch
        import discover as module

        url = "https://example.invalid/list.m3u"
        for error in (HTTPError(url, 403, "Forbidden", {}, None),
                      URLError(socket.gaierror(socket.EAI_NONAME, "No host")),
                      ValueError("Source too large")):
            with self.subTest(error=type(error)), patch.object(
                    module, "fetch", side_effect=error) as request, patch.object(module.time, "sleep") as sleep:
                with self.assertRaises(type(error)):
                    module.read_source(url)
                request.assert_called_once_with(url)
                sleep.assert_not_called()

    def test_transient_source_failure_honours_wait_and_preserves_rows(self):
        from urllib.error import HTTPError
        from unittest.mock import patch
        import discover as module

        url = "https://example.invalid/list.m3u"
        data = playlist(("tr.fixture", "TR", "Fixture", "https://example.invalid/tv.m3u8"))
        with patch.object(module, "fetch", side_effect=[
                HTTPError(url, 503, "Unavailable", {"Retry-After": "9"}, None),
                data]) as request, patch.object(module.time, "sleep") as sleep:
            content, rows = module.read_source(url)
            self.assertEqual(content, data)
            self.assertEqual(len(rows), 1)
            self.assertEqual(request.call_count, 2)
            sleep.assert_called_once_with(9)

    def test_transient_failure_has_bounded_attempts(self):
        from unittest.mock import patch, call
        import discover as module

        with patch.object(module, "fetch", side_effect=TimeoutError) as request, patch.object(module.time, "sleep") as sleep:
            with self.assertRaises(TimeoutError):
                module.read_source("https://example.invalid/list.m3u")
            self.assertEqual(request.call_count, 3)
            self.assertEqual(sleep.call_args_list, [call(1), call(2)])

    def test_http_success_without_inventory_is_not_retried_or_counted(self):
        import discover as module

        url = "https://example.invalid/list.m3u"
        for body in ("<html>Unavailable</html>", "#EXTM3U\n",
                     "#EXTM3U\n#EXT-X-TARGETDURATION:5\n#EXTINF:5,segment\nhttps://example.invalid/media.ts\n",
                     "#EXTINF:-1,Empty host\nhttps:///stream\n"):
            with (self.subTest(body=body),
                  patch.object(module, "fetch", return_value=body) as fetch,
                  patch.object(module.time, "sleep") as sleep):
                with self.assertRaises(module.NoChannelInventory):
                    module.read_source(url)
                fetch.assert_called_once_with(url)
                sleep.assert_not_called()

    def test_source_error_and_recovery_keep_saved_baseline(self):
        import discover as module

        url = "https://example.invalid/list.m3u"
        data = playlist(("example.tr", "TR", "Fixture", "https://example.invalid/live.m3u8"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            live, config, baseline, output = (root / f for f in ("live.m3u", "sources.json", "prior.json", "current.json"))
            live.write_text("#EXTM3U\n")
            config.write_text(json.dumps({"sources": [{"url": url, "id": "fixture", "scope": "TR"}]}))
            old = json.dumps({"source_audit": [{"source": "fixture", "distinct_stream_urls": 1}]})
            baseline.write_text(old)
            with (patch.object(module, "LIVE", live), patch.object(module, "SOURCES", config),
                  patch.object(module, "DYNAMIC", root / "not-present.json"), patch.object(module, "OUTPUT", output),
                  patch.object(sys, "argv", ["discover.py", "--previous-report", str(baseline)])):
                with patch.object(module, "fetch", return_value="<html>Proxy error</html>"):
                    with self.assertRaisesRegex(SystemExit, "Source-loss regression"):
                        module.main()
                failed = json.loads(output.read_text())
                self.assertEqual(failed["source_count"], 0)
                self.assertEqual(failed["source_audit"][0]["error"], "NoChannelInventory")
                self.assertEqual(failed["source_loss_audit"]["findings"][0]["reason"], "FETCH_FAILED")
                self.assertEqual(baseline.read_text(), old)
                with patch.object(module, "fetch", return_value=data):
                    module.main()
                recovered = json.loads(output.read_text())
                self.assertEqual(recovered["source_loss_audit"]["status"], "NO_LARGE_REGRESSION")
                self.assertEqual(recovered["source_count"], 1)
                self.assertEqual(baseline.read_text(), old)
                with (patch.object(sys, "argv", ["discover.py", "--previous-report", str(output)]),
                      patch.object(module, "fetch") as fetch, self.assertRaises(SystemExit) as exc):
                    module.main()
                self.assertEqual(exc.exception.code, 2)
                fetch.assert_not_called()
                self.assertEqual(json.loads(output.read_text()), recovered)

    def test_display_comma_does_not_change_identity_or_read_name_as_metadata(self):
        data = '#EXTM3U\n#EXTINF:-1 tvg-name="News, Local" group-title="TR",News, Local tvg-id="fake"\nhttps://example.invalid/news\n'
        [row] = list(entries(data))
        self.assertEqual(row["name"], 'News, Local tvg-id="fake"')
        self.assertEqual(row["group"], "TR")
        self.assertEqual(row["tvg_id"], "")

    def test_world_turkey_metadata(self):
        self.assertTrue(turkish_candidate({"name":"Turkey Live TV", "group":"World", "tvg_id":""}, "world"))
        self.assertTrue(turkish_candidate({"name":"TRT Haber", "group":"News", "tvg_id":""}, "world"))
        self.assertTrue(turkish_candidate({"name":"Azərbaycan TV", "group":"World", "tvg_id":""}, "world"))
        self.assertFalse(turkish_candidate({"name":"English News", "group":"World", "tvg_id":""}, "world"))

    def test_country_candidate_is_not_language_proof(self):
        self.assertTrue(turkish_candidate({"name":"Unknown", "group":"", "tvg_id":""}, "AZ"))

    def test_provenance_and_dedup(self):
        u="https://example.invalid/live.m3u8"
        data=playlist(("tr.example", "TR", "TRT Haber", u))
        result=discover([("first",data),("second",data)],"#EXTM3U\n",{"first":"TR","second":"TR"})
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["source_ids"],["first","second"])
        self.assertEqual(result[0]["url_sha256"],hashlib.sha256(u.encode()).hexdigest())
        self.assertNotIn("url",result[0])

    def test_live_stream_exclusion(self):
        u="https://example.invalid/live.m3u8"
        data=playlist(("tr.example","TR","TRT Haber",u))
        self.assertEqual(discover([("first",data)],data,{"first":"TR"}),[])

    def test_turkish_url_not_language_proof(self):
        self.assertFalse(turkish_candidate({"name":"English News","group":"World","tvg_id":""},"world"))

    def test_multiple_urls_same_name_retained(self):
        a=playlist(("same.id","TR","Same","https://example.invalid/a.m3u8"))
        b=playlist(("same.id","TR","Same","https://example.invalid/b.m3u8"))
        result=discover([("a",a),("b",b)],"#EXTM3U\n",{"a":"TR","b":"TR"})
        self.assertEqual(len(result),2)

    def test_non_http_stream_ignored(self):
        data='#EXTM3U\n#EXTINF:-1,TRT Haber\nfile:///tmp/stream\n'
        self.assertEqual(list(entries(data)),[])

    def test_malformed_and_non_stream_lines(self):
        data='#EXTM3U\n#EXTINF:-1,TRT Haber\n#EXTVLCOPT:http-user-agent=Foo\nhttps://example.invalid/a.m3u8\n'
        self.assertEqual(len(list(entries(data))),1)

if __name__=="__main__":
    unittest.main()
