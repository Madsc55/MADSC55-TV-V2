import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError
import socket
import json
from unittest.mock import patch
from v2.package3_common_engine import run_catalogues, failure, prepare_hourly_receipt, load_decisions
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.shared_url_identity import url_hashes

SECRET = "offline-common-engine-fixture"
SOURCES = [{"id": "a", "url": "https://example.invalid/a.m3u", "scope": "TR"},
           {"id": "b", "url": "https://example.invalid/b.m3u", "scope": "TR"}]
TEXT = '#EXTM3U\n#EXTINF:-1 tvg-country="TR",Türk Fixture\nhttps://example.invalid/live\n'
RAW = TEXT.replace("/live", "/existing-main").encode()


class CommonEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "common-discovery.enc"
        self.deleted, self.dedup = [encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), SECRET)
                                    for schema in (1, SCHEMA)]

    def run_engine(self, adapters, **kwargs):
        options = dict(deleted=self.deleted, dedup=self.dedup, secret=SECRET,
                       checkpoint=self.path, decisions={}, backup_raw=TEXT.replace("/live", "/backup").encode(), clock=lambda: 100, sleep=lambda _: None)
        options.update(kwargs)
        return run_catalogues(SOURCES, adapters, RAW, **options)

    def test_resume_and_normalized_pool(self):
        calls = []
        def reader(source):
            calls.append(source["id"])
            return TEXT
        adapters = dict(a=reader, b=reader)
        result = self.run_engine(adapters)
        self.assertEqual(len(result["candidates"]), 1)
        self.assertEqual(result["status"], "METADATA_COMPLETE")
        self.assertEqual(self.run_engine(adapters)["status"], "METADATA_COMPLETE")
        self.assertEqual(calls, ["a", "b"])
        self.assertFalse(prepare_hourly_receipt(result)["scheduler_enabled"])

    def test_empty_main_before_io(self):
        with self.assertRaises(ValueError):
            run_catalogues(SOURCES,dict(a=lambda _:self.fail("network"),b=lambda _:self.fail("network")),b"#EXTM3U\n",deleted=self.deleted,dedup=self.dedup,secret=SECRET,checkpoint=self.path,decisions={},backup_raw=TEXT.encode())
        self.assertFalse(self.path.exists())

    def test_missing_backup_before_io(self):
        with self.assertRaisesRegex(ValueError, "YEDEKLER"):
            self.run_engine(dict(a=lambda _: self.fail("network"), b=lambda _: self.fail("network")), backup_raw=None)

    def test_missing_archive_before_io(self):
        with self.assertRaises((ValueError, KeyError)):
            self.run_engine(dict(a=lambda _: self.fail("network"), b=lambda _: self.fail("network")), deleted=None)

    def test_failure_and_cooldown(self):
        def throttled(_):
            raise HTTPError("https://example.invalid/a", 429, "rate", {"Retry-After": "120"}, None)
        result = self.run_engine(dict(a=throttled, b=lambda _: self.fail("cooldown")))
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["source_audit"][1]["status"], "COOLDOWN_PENDING")

    def test_failure_classes(self):
        for status in (403, 404, 503):
            reason, _, retry = failure(HTTPError("https://example.invalid", status, "", {}, None), 100)
            self.assertEqual(reason, "HTTP_" + str(status))
            self.assertEqual(retry, status == 503)
        self.assertEqual(failure(URLError(socket.gaierror()), 100), ("DNS", 0, False))
        self.assertEqual(failure(TimeoutError(), 100), ("TIMEOUT", 0, True))

    def test_decision_and_source_loss(self):
        adapters = dict(a=lambda _: TEXT, b=lambda _: TEXT)
        result = self.run_engine(adapters, decisions={h: "REJECT" for h in url_hashes("https://example.invalid/live")})
        self.assertEqual(result["candidates"], [])
        baseline = {"source_audit": [{"source": "a", "entries": 10}]}
        self.assertEqual(self.run_engine(adapters, baseline=baseline)["status"], "INCOMPLETE")

    def test_backup_binding_and_exclusion(self):
        adapters = dict(a=lambda _: TEXT, b=lambda _: TEXT)
        self.assertEqual(self.run_engine(adapters, backup_raw=TEXT.encode())["candidates"], [])
        with self.assertRaisesRegex(ValueError, "Checkpoint revision mismatch"):
            self.run_engine(adapters, backup_raw=TEXT.replace("/live", "/other").encode())

    def test_invalid_decision_rejected_before_io(self):
        with self.assertRaises(ValueError):
            self.run_engine(dict(a=lambda _: self.fail("network"),b=lambda _: self.fail("network")),decisions={"bad":"REJECT"})

    def test_connector_propagates_http_status(self):
        from v2.package2_connectors import read_catalogue
        def reader(*args):
            raise HTTPError("https://fixture.github.io/list.m3u",503,"unavailable",{},None)
        with self.assertRaises(HTTPError) as error:
            read_catalogue("github-pages","https://fixture.github.io/list.m3u",cooldowns={},reader=reader,propagate_errors=True)
        self.assertEqual(error.exception.code,503)

    def test_production_entrypoint_stops_on_hold_before_inputs(self):
        from v2.package3_common_engine import production_snapshot
        root=Path(self.temp.name)
        (root/"v2/tasks").mkdir(parents=True)
        (root/"v2/tasks/state.json").write_text(json.dumps({"owner_system_first_plan_20261208":{"section2_enabled":False}}))
        with self.assertRaises(ValueError):
            production_snapshot(root,{},deleted=None,dedup=None,reader=lambda _:self.fail("network"))

    def test_missing_decision_ledger(self):
        with self.assertRaises(ValueError):
            load_decisions(Path(self.temp.name) / "common-decisions.enc", SECRET)



    def test_bounded_retry_and_resume_without_candidate_leak(self):
        calls=[]
        def interrupted(source):
            calls.append(source["id"])
            raise TimeoutError()
        result=self.run_engine(dict(a=lambda _:TEXT,b=interrupted))
        self.assertEqual(calls,["b","b","b"])
        self.assertEqual(result["status"],"INCOMPLETE")
        self.assertEqual(result["candidates"],[])
        resumed=self.run_engine(dict(a=lambda _:self.fail("fresh checkpoint must be reused"),b=lambda _:TEXT))
        self.assertEqual(resumed["status"],"METADATA_COMPLETE")
        self.assertEqual(len(resumed["candidates"]),1)
        self.assertFalse(resumed["publication_allowed"])

if __name__ == "__main__":
    unittest.main()
