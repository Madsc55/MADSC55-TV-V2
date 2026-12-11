import json
import unittest
from unittest.mock import Mock
from v2.package_e_pagination import pagination_receipt

class PackageEFinalTests(unittest.TestCase):
    def test_missing_credential_does_not_read(self):
        reader = Mock()
        result = pagination_receipt("github", {}, reader)
        self.assertEqual(result["status"], "MISSING_CONFIGURATION")
        reader.assert_not_called()

    def test_two_distinct_pages_not_full_coverage(self):
        pages = [json.dumps({"incomplete_results": False, "items": [{"id": n}]}).encode() for n in (1, 2)]
        reader = Mock(side_effect=pages)
        result = pagination_receipt("github", {"GITHUB_READ_API_TOKEN": "fixture"}, reader)
        self.assertTrue(result["continuation_verified"])
        self.assertFalse(result["full_coverage_verified"])
        self.assertEqual(reader.call_count, 2)
        self.assertIn("page=2", reader.call_args_list[1].args[0])

    def test_repeated_page_fails(self):
        reader = Mock(return_value=b'{"incomplete_results":false,"items":[{"id":1}]}')
        result = pagination_receipt("github", {"GITHUB_READ_API_TOKEN": "fixture"}, reader)
        self.assertFalse(result["continuation_verified"])
        self.assertEqual(result["status"], "UNVERIFIED_RESPONSE")
