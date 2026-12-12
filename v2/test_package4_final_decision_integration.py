"""Receipt-sized synthetic integration; never reads production decisions or archives."""
import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from v2.dedup_archive import SCHEMA
from v2.package3_common_engine import load_decisions, run_catalogues
from v2.package5_archive_ibo import reconcile_decisions
from v2.secure_archive import encrypt
from v2.shared_url_identity import normalized_url

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def catalogue(*urls):
    return "#EXTM3U\n" + "".join(
        '#EXTINF:-1 tvg-country="TR" tvg-language="tur",Türk Fixture\n' + url + "\n"
        for url in urls)

class Package4DecisionIntegration(unittest.TestCase):
    def test_receipt_scale_reconciliation_and_checkpoint_replay(self):
        receipt = json.loads((Path(__file__).parent / "reports" /
            "decision-memory-20261127-index.json").read_text())["receipt"]
        count = receipt["restored_rows"]
        self.assertEqual(count, 28844)
        self.assertEqual(receipt["replay_insertions"], 0)
        # Historical rows are unavailable: all these hashes are synthetic.
        urls = ["https://EXAMPLE.invalid:443/fixture/" + str(i) for i in range(count)]
        original = {digest(url): "REJECT" for url in urls}
        rows = [{"url_sha256": digest(url)} for url in urls]
        current = [{"url": url} for url in urls]
        secret = "synthetic-package4-integration"
        blob = encrypt(json.dumps({"schema":"MADSC55-COMMON-DECISIONS-1",
                                  "decisions":original}).encode(), secret)
        report, reconciled = reconcile_decisions(rows, current, blob, secret)
        self.assertTrue(report["complete"])
        self.assertEqual(len(report["matched"]), count)
        with TemporaryDirectory() as tmp, patch("socket.socket.connect", side_effect=AssertionError("network forbidden")), patch("socket.getaddrinfo", side_effect=AssertionError("DNS forbidden")):
            root = Path(tmp)
            ledger = root / "common-decisions.enc"
            ledger.write_bytes(reconciled)
            expected = dict(original)
            expected.update({digest(normalized_url(url)): "REJECT" for url in urls})
            self.assertEqual(load_decisions(ledger, secret), expected)
            _, replay = reconcile_decisions(rows, current, reconciled, secret)
            ledger.write_bytes(replay)
            self.assertEqual(load_decisions(ledger, secret), expected)
            deleted, dedup = [encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), secret)
                              for schema in (1, SCHEMA)]
            sources = [{"id":"a","url":"https://example.invalid/a.m3u","scope":"TR"},
                       {"id":"b","url":"https://example.invalid/b.m3u","scope":"TR"}]
            fresh = "https://example.invalid/fresh"
            variant = normalized_url(urls[0]) + "?variant=2"
            payload = catalogue(normalized_url(urls[0]), normalized_url(urls[-1]), fresh, fresh, variant)
            options = dict(deleted=deleted, dedup=dedup, secret=secret,
                           checkpoint=root / "common-discovery.enc",
                           backup_raw=catalogue("https://example.invalid/backup").encode(),
                           clock=lambda:100, sleep=lambda _:None)
            raw = catalogue("https://example.invalid/main").encode()
            for adapters in (dict(a=lambda _:payload,b=lambda _:payload),
                             dict(a=lambda _:self.fail("unexpected fetch"),b=lambda _:self.fail("unexpected fetch"))):
                result = run_catalogues(sources, adapters, raw,
                                        decisions=load_decisions(ledger, secret), **options)
                self.assertEqual(result["status"], "METADATA_COMPLETE")
                self.assertCountEqual([row["url"] for row in result["candidates"]], [fresh, variant])
                self.assertFalse(result["publication_allowed"])
                self.assertFalse(result["scheduler_enabled"])
