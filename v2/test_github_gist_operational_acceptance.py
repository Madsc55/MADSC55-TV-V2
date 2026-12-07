import json
import unittest
from urllib.error import HTTPError

from v2 import github_gist_operational_acceptance as m


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        blob = b".DS_Store\n"
        note = b'puts "hello"\n'
        self.pinned = (
            f"https://gist.githubusercontent.com/octocat/{m.GIST_ID}/raw/{'a' * 40}/{m.GIST_FILE}"
        )
        self.docs = {
            m.SEARCH: {"total_count": 1, "incomplete_results": False,
                       "items": [{"full_name": m.REPO, "default_branch": "main"}]},
            m.TREE: {"truncated": False, "tree": [{"path": m.FILE, "type": "blob", "sha": m.git_blob(blob)}]},
            m.RAW: blob,
            m.GIST_LIST: [{"id": "public-fixture", "files": {}}],
            m.GIST: {"id": m.GIST_ID, "public": True, "files": {
                m.GIST_FILE: {"filename": m.GIST_FILE, "truncated": False, "raw_url": self.pinned,
                              "content": note.decode(), "size": len(note)}}},
            self.pinned: note,
        }
        self.calls = []

    def read(self, url, *, max_bytes):
        self.calls.append(url)
        value = self.docs[url]
        if isinstance(value, bytes):
            return "text/plain", value
        if isinstance(value, Exception):
            raise value
        return "application/json", json.dumps(value).encode()

    def test_complete_live_path_only_uses_known_fixture(self):
        report = m.proof(self.read)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(self.calls, list(self.docs))
        self.assertFalse(report["media_requested"])

    def test_matching_name_is_not_enough_when_raw_differs(self):
        for url in (m.RAW, self.pinned):
            with self.subTest(url=url):
                before = self.docs[url]
                self.docs[url] = before + b"\n"
                self.assertEqual(m.proof(self.read)["status"], "BLOCKED")
                self.docs[url] = before

    def test_truncated_tree_or_search_never_fetches_followup(self):
        self.docs[m.TREE]["truncated"] = True
        self.assertEqual(m.proof(self.read)["status"], "BLOCKED")
        self.assertNotIn(m.RAW, self.calls)
        self.calls.clear()
        self.docs[m.SEARCH]["incomplete_results"] = True
        self.assertEqual(m.proof(self.read)["status"], "BLOCKED")
        self.assertNotIn(m.TREE, self.calls)

    def test_gist_rejects_foreign_raw_url_and_malformed_files(self):
        self.docs[m.GIST]["files"][m.GIST_FILE]["raw_url"] = "https://example.invalid/track"
        self.assertEqual(m.proof(self.read)["status"], "BLOCKED")
        self.assertNotIn(self.pinned, self.calls)
        self.docs[m.GIST]["files"] = None
        self.assertEqual(m.proof(self.read)["status"], "BLOCKED")

    def test_rate_limit_has_no_retry_or_dependent_gist_requests(self):
        self.docs[m.GIST_LIST] = HTTPError(m.GIST_LIST, 429, "Too Many Requests", {}, None)
        report = m.proof(self.read)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["results"][-1]["reason"], "HTTP_429")
        self.assertEqual(self.calls.count(m.GIST_LIST), 1)
        self.assertNotIn(m.GIST, self.calls)

    def test_denial_on_shared_api_does_not_try_another_family(self):
        self.docs[m.SEARCH] = HTTPError(m.SEARCH, 403, "Forbidden", {}, None)
        self.assertEqual(m.proof(self.read)["status"], "BLOCKED")
        self.assertEqual(self.calls, [m.SEARCH])
