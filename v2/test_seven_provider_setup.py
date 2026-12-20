"""Offline seven-provider setup regressions; no live provider requests."""
import unittest
from email.message import Message
from unittest.mock import MagicMock, patch

from v2.seven_provider_checks import CHECKS, fixed_proxy_read, observe
from v2.shared_url_safe_probe import SafeFetchError
from v2.source_metadata_adapters import verify
from v2.source_provider_setup import FIXTURES, approved_redirect, check_provider


class SevenProviderSetupTests(unittest.TestCase):
    def test_all_seven_report_even_if_network_policy_rejects_every_endpoint(self):
        def reader(*args, **kwargs):
            raise SafeFetchError("DNS_UNVERIFIED")
        result = observe(reader)
        self.assertEqual([r["provider"] for r in result["results"]],
                         [p for p, _, _ in CHECKS])
        self.assertTrue(all(r["status"] in {"READ_ERROR", "READ_OR_DECODE_ERROR"}
                            for r in result["results"]))
        self.assertFalse(result["full_api_accepted"])
        self.assertFalse(result["channel_search_ran"])

    def test_ambiguous_fixed_provider_identity_never_passes(self):
        body = b'{"id":"wrong","id":"openai-community/gpt2","private":false,"gated":false}'
        reader = lambda *a, **kw: ("application/json", body)
        self.assertEqual(verify("hugging-face-api", read=reader)["status"], "UNEXPECTED_METADATA")
        self.assertNotEqual(check_provider("hugging-face-api", read=reader)["status"], "SETUP_FIXTURE_OK")

    def test_current_gitea_fixture_redirect_only_to_reviewed_exact_path(self):
        url = FIXTURES["gitea-current-repository"][0]
        self.assertEqual(approved_redirect(url, url.replace("gitea.com", "gitea.cn")),
                         url.replace("gitea.com", "gitea.cn"))
        with self.assertRaises(ValueError):
            approved_redirect(url, "https://gitea.cn/api/v1/repos/other/project")

    def test_only_reviewed_owner_query_can_redirect_without_change(self):
        from v2.source_setup_metadata_search import FIXTURES as SEARCH_FIXTURES
        endpoint=SEARCH_FIXTURES["gitea-owned"][1]
        target=endpoint.replace("gitea.com","gitea.cn")
        self.assertEqual(approved_redirect(endpoint,target),target)
        for bad in (target.replace("uid=3","uid=4"),target+"&extra=1",
                    target.replace("awesome-gitea","TR%20M3U8"),
                    target.replace("gitea.cn","example.invalid"),target+"#fragment"):
            with self.assertRaises(ValueError):
                approved_redirect(endpoint,bad)

    def test_forge_version_metadata_rejects_markup_and_non_version_values(self):
        from v2.source_metadata_adapters import forge_version
        from v2.source_provider_setup import valid_forge_version
        for value in ("1.22.0","v1.24.2-rc.1+build.2"):
            self.assertTrue(valid_forge_version(value))
            self.assertEqual(forge_version({"version":value},"fixture")["kind"],"forge_api_version")
        for value in ("1.2<html>","1.2/error","1.2"+"a"*200,"1.2\n"):
            self.assertFalse(valid_forge_version(value))
            with self.assertRaises(ValueError):
                forge_version({"version":value},"fixture")

    def test_proxy_partial_or_encoded_response_is_not_connectivity_proof(self):
        endpoint = FIXTURES["notabug-connection"][0]
        for code, headers in ((206, {}), (200, {"Content-Range": "bytes 0-2/9"}),
                              (200, {"Content-Length": "9"}), (200, {"Content-Encoding": "gzip"})):
            with self.subTest(code=code, headers=headers):
                response = MagicMock()
                response.status = code
                response.headers = Message()
                for key, value in headers.items():
                    response.headers[key] = value
                response.read.return_value = b"abc"
                opener = MagicMock()
                opener.open.return_value.__enter__.return_value = response
                with patch("v2.seven_provider_checks.getproxies", return_value={"https":"http://proxy.invalid"}), \
                     patch("v2.seven_provider_checks.vetted_target", return_value=("https","notabug.org",443,"192.0.2.1","/robots.txt")), \
                     patch("v2.seven_provider_checks.build_opener", return_value=opener):
                    with self.assertRaises(ValueError):
                        fixed_proxy_read(endpoint)


if __name__ == "__main__":
    unittest.main()
