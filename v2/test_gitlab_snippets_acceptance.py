import hashlib
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from v2 import gitlab_snippets_acceptance as m


class GitLabAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.body = b"neutral test fixture\n"
        self.digest = hashlib.sha256(self.body).hexdigest()
        self.pin = m.ROOT + "/snippets/42"
        self.docs = {
            m.PROJECT: {"id": 278964, "path_with_namespace": "gitlab-org/gitlab",
                        "visibility": "public"},
            m.PUBLIC: [{"id": 13, "visibility": "public", "raw_url": "https://example.invalid/untrusted"}],
            self.pin: {"id": 42, "visibility": "public", "raw_url": "https://example.invalid/untrusted"},
            self.pin + "/raw": self.body,
        }
        self.calls = []

    def read(self, url, *, token):
        self.calls.append((url, token))
        value = self.docs[url]
        if isinstance(value, Exception):
            raise value
        if isinstance(value, bytes):
            return "text/plain", value
        return "application/json", json.dumps(value).encode()

    def run_proof(self):
        return m.observe(token="test-token", fixture_id=42, fixture_sha256=self.digest, reader=self.read)

    def test_complete_metadata_and_raw_path(self):
        report = self.run_proof()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(self.calls, [(m.PROJECT, None), (m.PUBLIC, "test-token"),
                                      (self.pin, "test-token"), (self.pin + "/raw", "test-token")])
        self.assertNotIn("test-token", json.dumps(report))

    def test_no_token_does_not_repeat_unauthorized_request(self):
        report = m.observe(reader=self.read)
        self.assertEqual(report["results"][-1]["reason"], "READ_API_CREDENTIAL_REQUIRED")
        self.assertEqual(self.calls, [(m.PROJECT, None)])

    def test_api_denial_stops_without_a_fallback(self):
        for code in (401, 403, 429):
            with self.subTest(code=code):
                self.calls.clear()
                self.docs[m.PUBLIC] = HTTPError(m.PUBLIC, code, "blocked", {}, None)
                report = self.run_proof()
                self.assertEqual(report["results"][-1]["reason"], f"HTTP_{code}")
                self.assertEqual([u for u, _ in self.calls], [m.PROJECT, m.PUBLIC])

    def test_rejects_private_or_unexpected_identity_without_raw_access(self):
        for obj in ({"id": 42, "visibility": "private"}, {"id": 99, "visibility": "public"}):
            self.docs[self.pin] = obj
            self.calls.clear()
            self.assertEqual(self.run_proof()["status"], "BLOCKED")
            self.assertNotIn(self.pin + "/raw", [u for u, _ in self.calls])

    def test_empty_listing_or_wrong_raw_content_is_not_acceptance(self):
        self.docs[self.pin + "/raw"] += b"modified"
        self.assertEqual(self.run_proof()["status"], "BLOCKED")
        self.docs[m.PUBLIC] = []
        self.calls.clear()
        self.assertEqual(self.run_proof()["status"], "BLOCKED")
        self.assertEqual(len(self.calls), 2)

    @patch.object(m, "build_opener")
    def test_secret_does_not_leave_exact_api_routes(self, opener):
        for target in ("https://example.invalid/api/v4/snippets/42",
                       "https://gitlab.com/api/v4/snippets/42/raw?anything=1", m.PROJECT):
            with self.assertRaises(ValueError):
                m.read_endpoint(target, token="test-token")
        opener.assert_not_called()
        m.read_endpoint(self.pin, token="test-token")
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.get_header("Private-token"), "test-token")
        self.assertIsInstance(opener.call_args.args[0], m.NoRedirect)

    def test_project_identity_mismatch_never_sends_token(self):
        for changed in ({"archived": True}, {"id": 2}, {"visibility": "private"}):
            with self.subTest(changed=changed):
                old = self.docs[m.PROJECT]
                self.docs[m.PROJECT] = {**old, **changed}
                self.calls.clear()
                self.assertEqual(self.run_proof()["status"], "BLOCKED")
                self.assertEqual(self.calls, [(m.PROJECT, None)])
                self.docs[m.PROJECT] = old

    def test_project_fixture_proves_only_the_fixed_public_route(self):
        self.docs[m.PROJECT_FIXTURE] = {"id": 1717978, "project_id": 13083, "visibility": "public",
                                         "file_name": "hello-world.html", "raw_url": "https://example.invalid"}
        self.docs[m.PROJECT_RAW] = self.body
        with patch.object(m, "PROJECT_FIXTURE_SHA256", self.digest):
            report = m.observe_public_project_fixture(reader=self.read)
        self.assertEqual(report["status"], "PASS")
        self.assertFalse(report["global_snippet_listing_verified"])
        self.assertEqual(self.calls, [(m.PROJECT_FIXTURE, None), (m.PROJECT_RAW, None)])
        self.assertEqual(m.observe_public_project_fixture(reader=self.read)["status"], "BLOCKED")

    def test_project_document_denial_or_wrong_identity_stops_before_raw(self):
        for value in (HTTPError(m.PROJECT_FIXTURE, 401, "denied", {}, None),
                      {"id": 1717978, "project_id": 4, "visibility": "public", "file_name": "hello-world.html"}):
            self.docs[m.PROJECT_FIXTURE] = value
            self.calls.clear()
            self.assertEqual(m.observe_public_project_fixture(reader=self.read)["status"], "BLOCKED")
            self.assertEqual(self.calls, [(m.PROJECT_FIXTURE, None)])

    @patch.object(m, "build_opener")
    def test_project_routes_refuse_credentials(self, opener):
        for url in (m.PROJECT_FIXTURE, m.PROJECT_RAW):
            with self.assertRaises(ValueError):
                m.read_endpoint(url, token="test-token")
        opener.assert_not_called()

    def test_public_repository_fetch_is_pinned_and_content_matches(self):
        target = m.REPOSITORY_FILE + "/raw?ref=" + "a" * 40
        self.docs[m.REPOSITORY_METADATA] = {"file_path": "README.md", "commit_id": "a" * 40,
                                             "content_sha256": self.digest, "size": len(self.body)}
        self.docs[target] = self.body
        report = m.observe_public_repository(reader=self.read)
        self.assertEqual(report["status"], "PASS")
        self.assertFalse(report["global_snippet_listing_verified"])
        self.assertEqual(self.calls, [(m.PROJECT, None), (m.REPOSITORY_METADATA, None), (target, None)])
        self.docs[target] = self.body + b"\n"
        self.assertEqual(m.observe_public_repository(reader=self.read)["status"], "BLOCKED")

    def test_invalid_repo_revision_never_becomes_a_request(self):
        self.docs[m.REPOSITORY_METADATA] = {"file_path": "README.md", "commit_id": "master&extra=1",
                                             "content_sha256": self.digest, "size": len(self.body)}
        self.assertEqual(m.observe_public_repository(reader=self.read)["status"], "BLOCKED")
        self.assertEqual(self.calls, [(m.PROJECT, None), (m.REPOSITORY_METADATA, None)])

    @patch.object(m, "build_opener")
    def test_repo_file_never_sends_a_token_or_accepts_unpinned_raw(self, opener):
        for url in (m.REPOSITORY_METADATA, m.REPOSITORY_FILE + "/raw?ref=" + "a" * 40):
            with self.assertRaises(ValueError):
                m.read_endpoint(url, token="test-token")
        with self.assertRaises(ValueError):
            m.read_endpoint(m.REPOSITORY_FILE + "/raw?ref=master")
        opener.assert_not_called()
