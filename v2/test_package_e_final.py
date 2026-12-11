import json
import unittest
from unittest.mock import Mock
from v2.package_e_pagination import pagination_receipt, next_link_page
from v2.package_a_credentials import credential_receipt

class PackageEFinalTests(unittest.TestCase):
    def page(self, start, count, total, headers):
        return json.dumps({"incomplete_results":False,"total_count":total,"items":[{"id":i} for i in range(start,start+count)]}).encode(), headers

    def test_missing_credential_does_not_read(self):
        reader = Mock()
        self.assertEqual(pagination_receipt("github", {}, reader)["status"], "MISSING_CONFIGURATION")
        reader.assert_not_called()

    def test_more_than_ten_pages_with_real_terminal_total(self):
        def read(url, headers):
            from urllib.parse import urlsplit, parse_qs, urlencode
            q = parse_qs(urlsplit(url).query)
            p = int(q["page"][0])
            nxt = {"q":"python documentation","page":p+1,"per_page":50}
            link = {"link": '<https://api.github.com/search/repositories?'+urlencode(nxt)+'>; rel="next"'} if p<12 else {}
            return self.page(1 + (p-1)*50, 50 if p<12 else 3, 553, link)
        result = pagination_receipt("github", {"GITHUB_READ_API_TOKEN":"fixture"}, read)
        self.assertEqual(result["pages"],12)
        self.assertEqual(result["rows_observed"],553)
        self.assertTrue(result["full_coverage_verified"])

    def test_repeated_page_fails(self):
        read = Mock(return_value=(b'[{"id":1}]', {"x-next-page":"2"}))
        result = pagination_receipt("gitlab", {"GITLAB_READ_API_TOKEN":"fixture"}, read)
        self.assertFalse(result["full_coverage_verified"])
        self.assertEqual(result["status"],"UNVERIFIED_RESPONSE")

    def test_terminal_total_proves_coverage(self):
        read = Mock(return_value=self.page(1,3,3,{}))
        self.assertTrue(pagination_receipt("github", {"GITHUB_READ_API_TOKEN":"fixture"}, read)["full_coverage_verified"])

    def test_truncated_total_not_success(self):
        read = Mock(return_value=self.page(1,50,1001,{}))
        self.assertFalse(pagination_receipt("github", {"GITHUB_READ_API_TOKEN":"fixture"}, read)["full_coverage_verified"])

    def test_gitlab_cursor_terminal(self):
        read = Mock(side_effect=[(b'[{"id":1}]',{"x-next-page":"2"}),(b'[{"id":2}]',{"x-next-page":""})])
        result = pagination_receipt("gitlab", {"GITLAB_READ_API_TOKEN":"fixture"}, read)
        self.assertEqual(result["terminal_evidence"],"SERVER_CURSOR_EXHAUSTED")
        self.assertTrue(result["full_coverage_verified"])

    def test_foreign_cursor_rejected(self):
        with self.assertRaises(ValueError):
            next_link_page('<https://example.invalid/?page=2>; rel="next"', "https://api.github.com/search/repositories", {"page":1})

    def test_codeberg_public_version(self):
        read = Mock(return_value=b'{"version":"1.21.0"}')
        result = credential_receipt("codeberg", {}, read)
        self.assertEqual(result["status"],"PUBLIC_ENDPOINT_VERIFIED")
        read.assert_called_once_with("https://codeberg.org/api/v1/version", {})

    def test_codeberg_invalid_public_version(self):
        self.assertEqual(credential_receipt("codeberg", {}, Mock(return_value=b'{"error":"denied"}'))["status"],"UNVERIFIED_RESPONSE")
