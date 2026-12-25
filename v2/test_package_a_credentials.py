import os
import subprocess
import sys
import unittest
from urllib.error import HTTPError
from unittest.mock import Mock, patch
from v2.package_a_credentials import credential_receipt, main

class PackageACredentialsTests(unittest.TestCase):
    def test_receipt_modules_import_without_site_packages(self):
        env = {**os.environ, "PYTHONPATH": "v2:."}
        result = subprocess.run(
            [sys.executable, "-S", "-c",
             "import v2.package_a_credentials; import v2.source_live_readonly; "
             "import v2.package_a_receipt_acceptance"],
            env=env, capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_never_calls_network(self):
        read = Mock()
        result = credential_receipt("github", {}, read)
        self.assertEqual(result["status"], "MISSING_CONFIGURATION")
        read.assert_not_called()

    def test_github_identity_and_no_secret_in_receipt(self):
        read = Mock(return_value=b'{"id":123,"login":"fixture"}')
        result = credential_receipt("github", {"GITHUB_READ_API_TOKEN":"test-secret"}, read)
        self.assertEqual(result["status"], "ACCESS_VERIFIED")
        self.assertNotIn("test-secret", str(result))
        read.assert_called_once_with("https://api.github.com/user", {"Authorization":"Bearer test-secret"})

    def test_gitlab_public_snippet_listing_uses_existing_token_without_raw_read(self):
        read = Mock(return_value=b'[{"id":123,"visibility":"public","raw_url":"https://not-followed.invalid","title":"not-logged"}]')
        result = credential_receipt("gitlab-snippets", {"GITLAB_READ_API_TOKEN":"test-secret"}, read)
        self.assertEqual(result["status"], "PUBLIC_SNIPPET_LISTING_VERIFIED")
        self.assertNotIn("test-secret", str(result))
        self.assertNotIn("not-logged", str(result))
        self.assertNotIn("not-followed", str(result))
        read.assert_called_once_with("https://gitlab.com/api/v4/snippets/public?per_page=1",
                                     {"PRIVATE-TOKEN":"test-secret"})

    def test_gitlab_snippets_fails_closed_for_missing_or_nonpublic_metadata(self):
        read=Mock()
        self.assertEqual(credential_receipt("gitlab-snippets", {}, read)["status"],"MISSING_CONFIGURATION")
        read.assert_not_called()
        for body in (b'[]', b'[{"id":true,"visibility":"public"}]',
                     b'[{"id":1,"visibility":"private"}]', b'[{"id":1}]',
                     b'[{"id":1,"visibility":"public"},{"id":2,"visibility":"public"}]',
                     b'{"error":"denied"}'):
            with self.subTest(body=body):
                read=Mock(return_value=body)
                self.assertEqual(credential_receipt("gitlab-snippets", {"GITLAB_READ_API_TOKEN":"test-secret"},read)["status"],
                                 "UNVERIFIED_RESPONSE")
                read.assert_called_once()

    def test_http_denial_not_accepted(self):
        read = Mock(side_effect=HTTPError("https://example.invalid",403,"secret-text",{},None))
        result = credential_receipt("codeberg", {"CODEBERG_READ_API_TOKEN":"test-secret"}, read)
        self.assertEqual(result["status"], "HTTP_403")
        self.assertNotIn("secret", str(result))

    def test_retired_google_never_reads(self):
        read = Mock()
        result = credential_receipt("google-custom-search", {"GOOGLE_CUSTOM_SEARCH_API_KEY":"test-secret"}, read)
        self.assertEqual(result["status"], "RETIRED")
        read.assert_not_called()

    def test_youtube_error_envelope_not_accepted(self):
        result = credential_receipt("youtube", {"YOUTUBE_DATA_API_KEY":"test-secret"}, Mock(return_value=b'{"error":{}}'))
        self.assertEqual(result["status"], "UNVERIFIED_RESPONSE")

    def test_pr_cannot_run_live_entry(self):
        with patch.dict("os.environ", {"GITHUB_EVENT_NAME":"pull_request","GITHUB_REF":"refs/heads/main"}, clear=True):
            with self.assertRaises(SystemExit):
                main()

    def test_optional_missing_credentials_never_read(self):
        reader = Mock()
        for provider in ("brave-search","youtube"):
            self.assertEqual(credential_receipt(provider,{},reader)["status"],"OPTIONAL_KEY_NOT_CONFIGURED")
        reader.assert_not_called()
