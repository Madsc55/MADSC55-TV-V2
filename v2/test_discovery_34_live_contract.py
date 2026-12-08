#!/usr/bin/env python3
"""Offline regression for bounded #34 live metadata retries."""
import unittest
import urllib.error
from discovery_34_live_contract import probe, probe_queries

def http_error(code):
    return urllib.error.HTTPError("https://codeberg.org/api/v1/repos/search", code, "test", {}, None)

class LiveContractRetryTests(unittest.TestCase):
    def test_diagnostic_query_budget_rejects_unknown_duplicates_and_oversized_plan(self):
        for queries in (("unapproved",), ("tr.m3u8", "tr.m3u8"),
                        ("tr.m3u8",) * 7, ([],), ({},), (None,)):
            with self.subTest(queries=queries), self.assertRaises(ValueError):
                probe_queries("codeberg", queries=queries,
                              fetch=lambda _: self.fail("No request allowed for invalid plan"))

    def test_transient_recovery(self):
        calls = []
        sleeps = []
        def fetch(_url):
            calls.append(1)
            if len(calls) < 3:
                raise http_error(503)
            return {"data": [{"html_url": "https://codeberg.org/a/b"}]}
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["candidates"], 1)
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(sleeps, [1, 2])

    def test_http_200_error_objects_fail_closed(self):
        for source, payload in (("github", {"message": "rate limited"}),
                                ("gitlab", {"message": "forbidden"}),
                                ("codeberg", {"message": "error"}),
                                ("codeberg", {"ok": False, "data": []}),
                                ("codeberg", {"message": "API error", "data": []}),
                                ("codeberg", {"error": "throttled", "data": []})):
            with self.subTest(source=source):
                result = probe(source, fetch=lambda _, p=payload: p,
                               sleep=lambda _: self.fail("unexpected retry"))
                self.assertEqual(result["status"], "error")
                self.assertEqual(result["reason"],
                                 "provider_throttled_response" if source == "github"
                                 else "ValueError")
                self.assertEqual(result["attempts"], 1)

    def test_http_200_throttle_envelope_opens_provider_circuit(self):
        cases = (("github", {"message": "secondary rate limit", "items": []}),
                 ("codeberg", {"error": "too many requests", "data": []}),
                 ("gitlab", {"message": "Rate limit exceeded"}))
        for source, payload in cases:
            calls = []
            def fetch(url):
                calls.append(url)
                return payload
            with self.subTest(source=source):
                result = probe_queries(source, queries=("turkiye.m3u", "tr.m3u8"),
                                       fetch=fetch,
                                       sleep=lambda _: self.fail("No retry"))
                self.assertEqual(result["status"], "error")
                self.assertTrue(result["rate_limited"])
                self.assertEqual(result["queries_checked"], 1)
                self.assertEqual(result["queries_skipped"], 1)
                self.assertEqual(len(calls), 1)
                self.assertEqual(result["query_results"][0]["reason"], "provider_throttled_response")
                self.assertNotIn("secondary rate limit", str(result))
                self.assertNotIn("too many requests", str(result))

    def test_empty_valid_repository_lists_are_allowed(self):
        for source, payload in (("github", {"items": []}),
                                ("gitlab", []), ("codeberg", {"data": []})):
            with self.subTest(source=source):
                result = probe(source, fetch=lambda _, p=payload: p,
                               sleep=lambda _: self.fail("unexpected retry"))
                self.assertEqual(result["status"], "ok")
                self.assertEqual(result["candidates"], 0)

    def test_non_retryable_failure(self):
        calls = []
        def fetch(_url):
            calls.append(1)
            raise http_error(403)
        result = probe("codeberg", fetch=fetch, sleep=lambda _: self.fail("unexpected sleep"))
        self.assertEqual(result["reason"], "HTTP_403")
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(len(calls), 1)

    def test_connection_error_recovers(self):
        attempts = []
        sleeps = []
        def fetch(_url):
            attempts.append(1)
            if len(attempts) == 1:
                raise urllib.error.URLError("temporary network failure")
            return {"data": []}
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(sleeps, [1])

    def test_connection_error_exhaustion_fails_closed(self):
        result = probe("codeberg", fetch=lambda _: (_ for _ in ()).throw(urllib.error.URLError("offline")), sleep=lambda _: None)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["reason"], "URLError")
        self.assertEqual(result["attempts"], 3)

    def test_codeberg_404_fails_without_retry(self):
        calls = []
        def fetch(_url):
            calls.append(1)
            raise http_error(404)
        result = probe("codeberg", fetch=fetch, sleep=lambda _: self.fail("unexpected retry"))
        self.assertEqual(result["reason"], "HTTP_404")
        self.assertFalse(result["retryable"])
        self.assertEqual(result["provider"], "codeberg")
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(len(calls), 1)

    def test_http_408_recovers_within_retry_budget(self):
        calls, sleeps = [], []
        def fetch(_url):
            calls.append(1)
            if len(calls) == 1:
                raise http_error(408)
            return {"data": []}
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(sleeps, [1])

    def test_codeberg_500_exhausts_retry_budget(self):
        calls, sleeps = [], []
        def fetch(_url):
            calls.append(1)
            raise http_error(500)
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["reason"], "HTTP_500")
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(len(calls), 3)
        self.assertEqual(sleeps, [1, 2])

    def test_timeout_recovers(self):
        calls, sleeps = [], []
        def fetch(_url):
            calls.append(1)
            if len(calls) == 1:
                raise TimeoutError("timed out")
            return {"data": []}
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(sleeps, [1])

    def test_connection_reset_exhaustion_fails_closed(self):
        result = probe("codeberg",
                       fetch=lambda _: (_ for _ in ()).throw(ConnectionResetError("reset")),
                       sleep=lambda _: None)
        self.assertEqual(result["reason"], "ConnectionResetError")
        self.assertEqual(result["attempts"], 3)
        self.assertTrue(result["retryable"])

    def test_exhaustion_fails_closed(self):
        result = probe("codeberg", fetch=lambda _: (_ for _ in ()).throw(http_error(429)), sleep=lambda _: None)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["attempts"], 3)
        self.assertTrue(result["retryable"])

    def test_http_408_retry(self):
        calls = []
        def fetch(_url):
            calls.append(1)
            if len(calls) == 1:
                raise http_error(408)
            return {"data": []}
        result = probe("codeberg", fetch=fetch, sleep=lambda _: None)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["attempts"], 2)

    def test_error_endpoint_host(self):
        result = probe("codeberg", fetch=lambda _: (_ for _ in ()).throw(http_error(403)), sleep=lambda _: None)
        self.assertEqual(result["reason"], "HTTP_403")
        self.assertEqual(result["endpoint_host"], "codeberg.org")

    def test_successive_provider_queries_have_mandatory_three_second_pause(self):
        calls, sleeps = [], []
        def fetch(url):
            calls.append(url)
            return {"data": []}
        result = probe_queries("codeberg", queries=("turkiye.m3u", "tr.m3u8", "canli-tv"),
                               fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(calls), 3)
        self.assertEqual(sleeps, [3, 3])

    def test_all_discovery_queries_are_checked(self):
        from urllib.parse import urlsplit, parse_qs
        seen = []
        def fetch(url):
            query = parse_qs(urlsplit(url).query).get("q", [""])[0]
            seen.append(query)
            return {"items": []}
        terms = ("turkiye.m3u", "tr.m3u8", "turkish-iptv")
        result = probe_queries("github", queries=terms, fetch=fetch,
                               sleep=lambda seconds: self.assertEqual(seconds, 3))
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["queries_checked"], 3)
        self.assertEqual(result["queries_ok"], 3)
        self.assertEqual(seen, list(terms))

    def test_query_matrix_preserves_provider_failures(self):
        calls = []
        def fetch(url):
            calls.append(url)
            if "tr.m3u8" in url:
                raise http_error(403)
            return {"data": []}
        result = probe_queries("codeberg", queries=("turkiye.m3u", "tr.m3u8", "canli-tv"),
                               fetch=fetch, sleep=lambda seconds: self.assertEqual(seconds, 3))
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["queries_checked"], 3)
        self.assertEqual(result["queries_failed"], 1)
        self.assertEqual(result["query_results"][1]["http_status"], 403)
        self.assertEqual(result["query_results"][1]["endpoint_host"], "codeberg.org")
        self.assertEqual(len(calls), 3)

    def test_rate_limit_stops_remaining_provider_queries(self):
        calls, sleeps = [], []
        def fetch(url):
            calls.append(url)
            raise http_error(429)
        terms = ("turkiye.m3u", "tr.m3u8", "turkish-iptv", "canli-tv")
        result = probe_queries("codeberg", queries=terms, fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["queries_checked"], 1)
        self.assertTrue(result["rate_limited"])
        self.assertEqual(result["queries_failed"], 1)
        self.assertEqual(result["queries_skipped"], 3)
        self.assertEqual(len(calls), 3)
        self.assertEqual(sleeps, [30, 60])
        self.assertEqual([x["status"] for x in result["query_results"]],
                         ["error", "skipped", "skipped", "skipped"])

    def test_http_error_exposes_safe_rate_limit_diagnostics(self):
        exc = urllib.error.HTTPError("https://codeberg.org/api/v1/repos/search", 403,
                                     "Forbidden", {"X-RateLimit-Remaining": "0"}, None)
        result = probe("codeberg", fetch=lambda _: (_ for _ in ()).throw(exc),
                       sleep=lambda _: self.fail("unexpected retry"))
        self.assertEqual(result["http_status"], 403)
        self.assertEqual(result["http_reason"], "Forbidden")
        self.assertEqual(result["rate_limit_remaining"], "0")

    def test_http_429_honors_bounded_retry_after(self):
        calls, sleeps = [], []
        def fetch(_url):
            calls.append(1)
            if len(calls) == 1:
                raise urllib.error.HTTPError("https://codeberg.org/api/v1/repos/search", 429,
                                             "rate limited", {"Retry-After": "17"}, None)
            return {"data": []}
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(sleeps, [30])

    def test_http_429_honors_http_date_retry_after(self):
        from datetime import datetime, timedelta, timezone
        from email.utils import format_datetime
        retry_at = datetime.now(timezone.utc) + timedelta(seconds=35)
        header = format_datetime(retry_at, usegmt=True)
        sleeps = []
        def fetch(_url):
            raise urllib.error.HTTPError("https://codeberg.org/api/v1/repos/search", 429,
                                         "rate limited", {"Retry-After": header}, None)
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["reason"], "HTTP_429")
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(len(sleeps), 2)
        self.assertTrue(30 <= sleeps[0] <= 35)
        self.assertEqual(sleeps[1], 60)

    def test_retry_after_beyond_budget_opens_circuit_without_early_retry(self):
        calls, sleeps = [], []
        def fetch(_url):
            calls.append(1)
            raise urllib.error.HTTPError("https://gitlab.com/api/v4/projects", 429,
                                         "rate limited", {"Retry-After": "9999"}, None)
        result = probe_queries("gitlab", queries=("turkiye.m3u", "tr.m3u8"), fetch=fetch, sleep=sleeps.append)
        self.assertTrue(result["rate_limited"])
        self.assertEqual(len(calls), 1)
        self.assertEqual(sleeps, [])
        self.assertEqual(result["query_results"][0]["reason"], "HTTP_429")
        self.assertEqual(result["query_results"][0]["attempts"], 1)
        self.assertEqual(result["queries_skipped"], 1)

    def test_query_matrix_opens_circuit_after_provider_429(self):
        calls, sleeps = [], []
        def fetch(url):
            calls.append(url)
            raise http_error(429)
        terms = ("turkiye.m3u", "tr.m3u8", "turkish-iptv", "canli-tv")
        result = probe_queries("codeberg", queries=terms, fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["queries_total"], 4)
        self.assertEqual(result["queries_checked"], 1)
        self.assertEqual(result["queries_failed"], 1)
        self.assertEqual(result["queries_skipped"], 3)
        self.assertTrue(result["rate_limited"])
        self.assertEqual(len(calls), 3)  # only the first term's bounded retry budget
        self.assertEqual([row["status"] for row in result["query_results"]],
                         ["error", "skipped", "skipped", "skipped"])
        self.assertTrue(all(row.get("reason") == "provider_rate_limit_circuit_open"
                            for row in result["query_results"][1:]))

    def test_http_429_uses_rate_limit_reset_header(self):
        import time
        calls, sleeps = [], []
        reset = str(int(time.time()) + 75)
        def fetch(_url):
            calls.append(1)
            if len(calls) == 1:
                raise urllib.error.HTTPError("https://codeberg.org/api/v1/repos/search", 429,
                                             "rate limited", {"X-RateLimit-Reset": reset}, None)
            return {"data": []}
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(len(calls), 2)
        self.assertTrue(70 <= sleeps[0] <= 75)

    def test_http_429_without_header_uses_exponential_backoff(self):
        calls, sleeps = [], []
        def fetch(_url):
            calls.append(1)
            raise http_error(429)
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["reason"], "HTTP_429")
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(sleeps, [30, 60])


    def test_http_date_beyond_budget_leaves_query_incomplete(self):
        from datetime import datetime, timedelta, timezone
        from email.utils import format_datetime
        calls, sleeps = [], []
        future = format_datetime(datetime.now(timezone.utc) + timedelta(seconds=180), usegmt=True)
        def fetch(_url):
            calls.append(1)
            if len(calls) == 1:
                raise urllib.error.HTTPError("https://codeberg.org/api/v1/repos/search", 429,
                                             "rate limited", {"Retry-After": future}, None)
            return {"data": []}
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(sleeps, [])

    def test_past_http_date_retry_after_obeys_minimum_backoff(self):
        from datetime import datetime, timedelta, timezone
        from email.utils import format_datetime
        calls, sleeps = [], []
        past = format_datetime(datetime.now(timezone.utc) - timedelta(seconds=30), usegmt=True)
        def fetch(_url):
            calls.append(1)
            if len(calls) == 1:
                raise urllib.error.HTTPError("https://codeberg.org/api/v1/repos/search", 429,
                                             "rate limited", {"Retry-After": past}, None)
            return {"data": []}
        result = probe("codeberg", fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(sleeps, [30])

    def test_github_403_rate_limit_opens_provider_circuit(self):
        calls, sleeps = [], []
        def fetch(url):
            calls.append(url)
            raise urllib.error.HTTPError(
                "https://api.github.com/search/repositories", 403, "rate limit exceeded",
                {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1794586200"}, None)
        terms = ("turkiye.m3u", "tr.m3u8", "turkish-iptv", "canli-tv")
        result = probe_queries("github", queries=terms, fetch=fetch, sleep=sleeps.append)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["queries_total"], 4)
        self.assertEqual(result["queries_checked"], 1)
        self.assertEqual(result["queries_failed"], 1)
        self.assertEqual(result["queries_skipped"], 3)
        self.assertTrue(result["rate_limited"])
        self.assertEqual(len(calls), 1)
        self.assertEqual(sleeps, [])

    def test_secondary_403_abuse_detection_opens_provider_circuit(self):
        calls = []
        def fetch(url):
            calls.append(url)
            raise urllib.error.HTTPError(
                url, 403, "Abuse detection mechanism triggered", {}, None)
        result = probe_queries("github", queries=("turkiye.m3u", "tr.m3u8", "turkish-iptv"),
                               fetch=fetch, sleep=lambda _: self.fail("403 must not retry"))
        self.assertEqual(result["status"], "error")
        self.assertTrue(result["rate_limited"])
        self.assertEqual(result["queries_checked"], 1)
        self.assertEqual(result["queries_skipped"], 2)
        self.assertEqual(len(calls), 1)

    def test_generic_403_checks_the_api_message_without_disclosing_it(self):
        from io import BytesIO
        calls = []
        def fetch(url):
            calls.append(url)
            raise urllib.error.HTTPError(
                url, 403, "Forbidden", {},
                BytesIO(b'{"message":"You exceeded a secondary rate limit. Internal response detail."}'))
        result = probe_queries("github", queries=("turkiye.m3u", "tr.m3u8"), fetch=fetch,
                               sleep=lambda _: self.fail("403 must not retry"))
        self.assertTrue(result["rate_limited"])
        self.assertEqual(len(calls), 1)
        self.assertEqual(result["queries_skipped"], 1)
        self.assertNotIn("Internal response detail", str(result))

    def test_incomplete_github_search_retains_partial_count_and_fails(self):
        result = probe("github", fetch=lambda _: {
            "incomplete_results": True,
            "items": [{"html_url": "https://github.com/example/channels"}],
        })
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["reason"], "incomplete_repository_response")
        self.assertEqual(result["candidates"], 1)

    def test_github_fetch_uses_readonly_token_when_available(self):
        import os
        from unittest.mock import patch
        from discovery_34 import fetch_json
        class Response:
            url = "https://api.github.com/search/repositories?q=turkish"
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, limit):
                return b'{"items":[]}'
        with patch.dict(os.environ, {"GITHUB_TOKEN": "read-only-test-token"}), \
             patch("discovery_34.urllib.request.build_opener") as build:
            build.return_value.open.return_value = Response()
            fetch_json("https://api.github.com/search/repositories?q=turkish")
            request = build.return_value.open.call_args.args[0]
            self.assertEqual(request.get_header("Authorization"), "Bearer read-only-test-token")

    def test_github_token_is_not_sent_to_other_hosts(self):
        import os
        from unittest.mock import patch
        from discovery_34 import fetch_json
        class Response:
            url = "https://gitlab.com/api/v4/projects?search=turkish"
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, limit):
                return b'[]'
        with patch.dict(os.environ, {"GITHUB_TOKEN": "read-only-test-token"}), \
             patch("discovery_34.urllib.request.build_opener") as build:
            build.return_value.open.return_value = Response()
            fetch_json("https://gitlab.com/api/v4/projects?search=turkish")
            request = build.return_value.open.call_args.args[0]
            self.assertIsNone(request.get_header("Authorization"))

class ProviderScopedDiagnosticTests(unittest.TestCase):
    def test_codeberg_only_does_not_probe_other_providers(self):
        import tempfile
        import json
        from pathlib import Path
        from unittest.mock import patch
        import discovery_34_live_contract as module
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "codeberg.json"
            def fake_probe(source):
                self.assertEqual(source, "codeberg")
                return {"status": "ok", "queries_total": 6, "queries_checked": 6,
                        "queries_ok": 6, "queries_failed": 0, "queries_skipped": 0,
                        "query_results": []}
            with patch("v2.package7_manual_discovery.require_owner_context"), patch.object(module, "probe_queries", side_effect=fake_probe) as probe_calls, \
                 patch("sys.argv", ["probe", "--provider", "codeberg", "--output", str(output)]):
                module.main()
            self.assertEqual(probe_calls.call_count, 1)
            report = json.loads(output.read_text())
            self.assertEqual(set(report["providers"]), {"codeberg"})
            self.assertEqual(report["verified_av"], 0)

    def test_unknown_provider_is_rejected_before_network(self):
        from unittest.mock import patch
        import discovery_34_live_contract as module
        with patch("v2.package7_manual_discovery.require_owner_context"), patch.object(module, "probe_queries") as probe_calls, \
             patch("sys.argv", ["probe", "--provider", "unknown"]):
            with self.assertRaises(SystemExit) as error:
                module.main()
        self.assertEqual(error.exception.code, 2)
        probe_calls.assert_not_called()


class LiveDiagnosticReportTests(unittest.TestCase):
    def test_report_written_exclusively_and_fail_closed(self):
        import tempfile
        import json
        from pathlib import Path
        from unittest.mock import patch
        import discovery_34_live_contract as module
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "diagnostic.json"
            failing = {"status": "error", "query_results": []}
            with patch("v2.package7_manual_discovery.require_owner_context"), patch.object(module, "probe_queries", return_value=failing), patch("sys.argv", ["probe", "--output", str(output)]):
                with self.assertRaises(SystemExit) as error:
                    module.main()
            self.assertEqual(error.exception.code, 1)
            report = json.loads(output.read_text())
            self.assertEqual(report["verified_av"], 0)
            self.assertEqual(set(report["providers"]), {"github", "gitlab", "codeberg"})
            original = output.read_bytes()
            with patch("v2.package7_manual_discovery.require_owner_context"), patch.object(module, "probe_queries", return_value=failing), patch("sys.argv", ["probe", "--output", str(output)]):
                with self.assertRaises(FileExistsError):
                    module.main()
            self.assertEqual(output.read_bytes(), original)

if __name__ == "__main__":
    unittest.main()
