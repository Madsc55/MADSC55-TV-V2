import copy
import hashlib
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from v2.source_setup_pinned_file import ENDPOINTS, observe, validated_statuses, SHA256


class PinnedMirrorTests(unittest.TestCase):
    def test_receipt_requires_complete_exact_identity_and_consistent_status(self):
        from pathlib import Path
        import json
        report=json.loads((Path(__file__).parent/"reports/non-tv-pinned-file-mirrors-20261207.json").read_text())
        self.assertEqual(set(validated_statuses(report).values()),{"PINNED_BYTES_OK"})
        for update in ({"status":"CONTENT_MISMATCH","sha256":SHA256},
                       {"status":"HTTP_BLOCKED","http_status":200},
                       {"endpoint":"https://example.invalid/"}):
            bad=copy.deepcopy(report)
            bad["results"][0].update(update)
            with self.assertRaises(ValueError):
                validated_statuses(bad)

    def test_http_and_bad_body_do_not_abort_remaining_mirror(self):
        data=b"fixture"
        def reader(url,**kwargs):
            if url==ENDPOINTS["github-raw"]:
                raise HTTPError(url,429,"not captured",{},None)
            if url==ENDPOINTS["jsdelivr"]:
                return "text/plain", "not bytes"
            return "text/plain",data
        with patch("v2.source_setup_pinned_file.SHA256",hashlib.sha256(data).hexdigest()):
            result=observe(reader)
            self.assertEqual(validated_statuses(result),{"github-raw":"HTTP_BLOCKED",
                             "jsdelivr":"UNEXPECTED_RESPONSE","statically":"PINNED_BYTES_OK"})
        self.assertFalse(result["full_provider_coverage_verified"])
