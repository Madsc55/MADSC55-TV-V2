import json
import unittest
from v2.source_setup_contracts import setup_item, ITEMS
from v2.source_provider_setup import FIXTURES

class SourceSetupContractsTests(unittest.TestCase):
    def test_all_items_registered(self):
        self.assertEqual(set(ITEMS),set(range(13,28)))

    def test_cooldown_no_network(self):
        def blocked(*args,**kwargs):
            self.fail("Network during cooldown")
        result=setup_item(13,reader=blocked,cooldowns={p:200 for p in ITEMS[13]},clock=lambda:100)
        self.assertTrue(all(x["status"]=="COOLDOWN_ACTIVE" for x in result["results"]))
        self.assertFalse(result["channel_search_ran"])

    def test_codeberg_retry_after_stops_second_request_on_same_server(self):
        from urllib.error import HTTPError
        calls = []
        for status, expected in ((429, "RATE_LIMITED"), (503, "SERVICE_COOLDOWN")):
            with self.subTest(status=status):
                calls.clear()
                def reader(url, **kwargs):
                    calls.append(url)
                    raise HTTPError(url, status, "Try again later", {"Retry-After": "120"}, None)

                result = setup_item(15, reader=reader, clock=lambda: 100)
                self.assertEqual(calls, [FIXTURES["codeberg-repository"][0]])
                self.assertEqual([row["status"] for row in result["results"]],
                                 [expected, "COOLDOWN_ACTIVE"])
                self.assertEqual([row["retry_not_before"] for row in result["results"]], [220, 220])

    def test_saved_codeberg_cooldown_covers_both_routes_without_mutation(self):
        for route in ITEMS[15]:
            with self.subTest(route=route):
                cooldowns = {route: 200}
                def blocked(*args, **kwargs):
                    self.fail("Codeberg requested during saved cooldown")
                result = setup_item(15, reader=blocked, cooldowns=cooldowns, clock=lambda: 100)
                self.assertEqual([row["status"] for row in result["results"]],
                                 ["COOLDOWN_ACTIVE", "COOLDOWN_ACTIVE"])
                self.assertEqual(cooldowns, {route: 200})

    def test_codeberg_ordinary_access_error_does_not_invent_a_cooldown(self):
        from urllib.error import HTTPError
        calls = []
        def reader(url, **kwargs):
            calls.append(url)
            raise HTTPError(url, 403, "Forbidden", {}, None)
        result = setup_item(15, reader=reader, clock=lambda: 100)
        self.assertEqual(len(calls), 2)
        self.assertEqual([row["status"] for row in result["results"]],
                         ["HTTP_403", "HTTP_BLOCKED"])

    def test_api_cooldowns_cross_routes_without_blocking_independent_hosts(self):
        from urllib.error import HTTPError
        for item in (13, 16, 27):
            with self.subTest(item=item):
                calls = []
                def limited(url, **kwargs):
                    calls.append(url)
                    raise HTTPError(url, 429, "limited", {"Retry-After": "110"}, None)
                rows = setup_item(item, reader=limited, clock=lambda:100)["results"]
                self.assertEqual(rows[0]["status"], "RATE_LIMITED")
                self.assertEqual(rows[1]["status"], "COOLDOWN_ACTIVE")
                self.assertEqual(rows[1]["retry_not_before"], 210)
                if item == 16:
                    self.assertEqual(rows[2]["status"], "RATE_LIMITED")
                    self.assertEqual(rows[3]["status"], "COOLDOWN_ACTIVE")
                    self.assertEqual(len(calls), 4)
                else:
                    self.assertEqual(len(calls), 1)
        def blocked(*args, **kwargs):
            self.fail("unexpected request during cooldown")
        result = setup_item(27, reader=blocked, clock=lambda:100, cooldowns={"gist": 300})
        self.assertTrue(all(r["status"] == "COOLDOWN_ACTIVE" for r in result["results"]))
        with self.assertRaises(ValueError):
            setup_item(16, reader=blocked, cooldowns={"disroot": True})

    def test_fixed_github_gist(self):
        allowed={FIXTURES[p][0] for p in ITEMS[13]}
        def reader(url,**kwargs):
            self.assertIn(url,allowed)
            if url==FIXTURES["github-api"][0]:
                doc=dict(full_name="github/gitignore",private=False,visibility="public",archived=False,disabled=False,id=1)
            else:
                doc=[dict(id="abc",public=True,files={"neutral.txt":{}})]
            return "application/json",json.dumps(doc).encode()
        out=setup_item(13,reader=reader)
        self.assertEqual([x["status"] for x in out["results"]],["METADATA_IDENTITY_OK","NEUTRAL_FIXTURE_OK"])
        for flag in ("full_provider_acceptance","channel_search_ran","stream_requested","playlist_modified","archives_modified","scheduler_enabled"):
            self.assertIs(out[flag],False)

    def test_fixed_provider_policy_failure_reports_without_aborting(self):
        from v2.shared_url_safe_probe import SafeFetchError
        from v2.source_setup_contracts import check_fixed
        def reader(*args, **kwargs):
            raise SafeFetchError("DNS_UNVERIFIED")
        self.assertEqual(check_fixed("notabug-connection", reader)["status"], "READ_ERROR")

    def test_item20_checks_deployments_not_service_brand_or_root(self):
        from v2.source_pages_setup import FIXTURES as PAGES
        from v2.shared_url_safe_probe import SafeFetchError
        calls=[]
        def reader(url, **kwargs):
            calls.append(url)
            provider=next(n for n, row in PAGES.items() if row[1]==url)
            if provider=="gitlab-pages":
                raise SafeFetchError("DNS_UNVERIFIED")
            return "text/html", ("<head><title>"+PAGES[provider][2]+"</title></head>").encode()
        result=setup_item(20,reader=reader)
        self.assertEqual(calls,[row[1] for row in PAGES.values()])
        self.assertEqual([x["status"] for x in result["results"]],
                         ["PAGES_DEPLOYMENT_OK","READ_OR_DECODE_ERROR","PAGES_DEPLOYMENT_OK","PAGES_DEPLOYMENT_OK"])
        self.assertFalse(result["full_provider_acceptance"])

    def test_pages_and_sourcehut_report_safe_network_and_response_causes(self):
        import socket
        import ssl
        from urllib.error import URLError
        from v2.shared_url_safe_probe import SafeFetchError
        from v2.source_pages_setup import check
        from v2.sourcehut_head_setup import check_sourcehut_head
        probes = (lambda read: check("gitlab-pages", read), check_sourcehut_head)
        for err, expected in (
            (SafeFetchError("DNS_UNVERIFIED"), "DNS_UNVERIFIED"),
            (URLError(socket.gaierror("details should not leak")), "DNS_UNVERIFIED"),
            (TimeoutError("details should not leak"), "NETWORK_TIMEOUT"),
            (ssl.SSLError("details should not leak"), "TLS_FAILED"),
            (ConnectionRefusedError("details should not leak"), "CONNECTION_FAILED"),
            (ValueError("details should not leak"), "RESPONSE_NOT_VERIFIED"),
        ):
            for probe in probes:
                with self.subTest(error=type(err).__name__, probe=probe):
                    def fail(*args, **kwargs):
                        raise err
                    result = probe(fail)
                    self.assertEqual(result["status"], "READ_OR_DECODE_ERROR")
                    self.assertEqual(result["reason"], expected)
                    self.assertNotIn("details should not leak", json.dumps(result))

    def test_item22_requires_pinned_file_bytes_and_isolates_failed_mirrors(self):
        import hashlib
        from unittest.mock import patch
        from v2.source_setup_pinned_file import ENDPOINTS
        from v2.shared_url_safe_probe import SafeFetchError
        data=b".DS_Store\n"
        calls=[]
        def reader(url,**kwargs):
            calls.append(url)
            if url == ENDPOINTS["github-raw"]:
                raise SafeFetchError("DNS_UNVERIFIED")
            if url == ENDPOINTS["jsdelivr"]:
                return "text/plain", data
            if url == ENDPOINTS["statically"]:
                return "text/plain", b".DS_Store\nwrong"
            return "image/png", b"\x89PNG\r\n\x1a\n"
        with patch("v2.source_setup_pinned_file.SHA256",hashlib.sha256(data).hexdigest()):
            result=setup_item(22,reader=reader)
        self.assertEqual([x["status"] for x in result["results"]],
                         ["READ_ERROR","NEUTRAL_FIXTURE_OK","PINNED_BYTES_OK","CONTENT_MISMATCH"])
        self.assertEqual(calls,[ENDPOINTS["github-raw"],FIXTURES["githubusercontent-connection"][0],
                                ENDPOINTS["jsdelivr"],ENDPOINTS["statically"]])
        self.assertFalse(result["full_provider_acceptance"])

    def test_unconfigured_never_guesses(self):
        out=setup_item(23,reader=lambda *a,**k:self.fail("Unexpected request"))
        self.assertTrue(out["pending_external_configuration"])
        with self.assertRaises(ValueError):
            setup_item(28)
