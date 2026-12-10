"""Independent offline acceptance fixtures for setup items 1–12, 28, 31–36.

No live requests, production inputs, playlist writes or authorization changes.
The registered production paths are checked separately by the legacy regression.
This suite does not certify arbitrary unregistered Python call paths.
"""
import base64
import hashlib
import json
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError

from v2.dedup_archive import SCHEMA
from v2.package3_common_engine import run_catalogues, load_decisions, failure
from v2.package6_setup_security import guarded_inventory_candidates
from v2.secure_archive import encrypt
from v2.shared_url_identity import normalized_url, url_hashes
from v2.test_block3_turkic_admission import candidate

SECRET = "independent-offline-fixture"
BASE = "https://example.invalid/"
SOURCES = [{"id": n, "url": "https://" + n + ".example.invalid/list.m3u", "scope": "TR"}
           for n in ("one", "two")]

def catalogue(*rows):
    return "#EXTM3U\n" + "".join(
        '#EXTINF:-1 tvg-country="' + country + '",' + name + "\n" + url + "\n"
        for url, country, name in rows)

def archive(schema, url, reason):
    record = ("#EXTINF:-1,Fixture\n" + url + "\n").encode()
    sha = lambda data: hashlib.sha256(data).hexdigest()
    entry = dict(record_b64=base64.b64encode(record).decode(),
                 record_sha256=sha(record), url_sha256=sha(url.encode()), reason=reason)
    return encrypt(json.dumps(dict(schema=schema, entries={"fixture": entry})).encode(), SECRET)

class IndependentSetupAcceptance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.raw = catalogue((BASE+"main", "TR", "Main TV")).encode()
        self.backup = catalogue((BASE+"backup", "TR", "Backup TV")).encode()
        self.deleted = archive(1, "https://EXAMPLE.invalid:443/dead", "CONFIRMED_DEAD")
        self.dedup = archive(SCHEMA, "https://EXAMPLE.invalid:443/copy", "IDENTICAL_URL_DUPLICATE")
        self.path = self.root / "common-discovery.enc"
        for target in ("socket.socket.connect", "socket.getaddrinfo"):
            guard = patch(target, side_effect=AssertionError("Network forbidden"))
            guard.start()
            self.addCleanup(guard.stop)

    def engine(self, adapters, **kwargs):
        options = dict(deleted=self.deleted, dedup=self.dedup, secret=SECRET,
                       checkpoint=self.path, decisions={}, backup_raw=self.backup,
                       clock=lambda: 100, sleep=lambda _: None)
        options.update(kwargs)
        return run_catalogues(SOURCES, adapters, self.raw, **options)

    def test_pool_and_last_mile_exclusion_matrix(self):
        alias = "https://EXAMPLE.invalid:443/"
        rows = [(alias+n, "TR", "Fixture TV") for n in ("main","backup","dead","copy")]
        rows += [(BASE+"foreign","US","Foreign TV"), (BASE+"radio","TR","TRT Radyo"),
                 (BASE+"drm","TR","Şifreli TV"), (BASE+"fresh","TR","Fixture TV"),
                 (alias+"fresh","TR","Fixture TV"), (BASE+"fresh?program=2","TR","Fixture TV")]
        payload = catalogue(*rows)
        report = self.engine({n["id"]: lambda _:payload for n in SOURCES})
        expected = {BASE+"fresh", BASE+"fresh?program=2"}
        self.assertEqual({normalized_url(r["url"]) for r in report["candidates"]}, expected)
        self.assertEqual(len(report["candidates"]), 2)
        candidates = [candidate(alias+n) for n in ("main","backup","dead","copy","fresh")]
        candidates += [candidate(BASE+"fresh"), candidate(BASE+"fresh?program=2"),
                       dict(candidate(BASE+"foreign"), origin="US"),
                       dict(candidate(BASE+"radio"), media_type="audio"),
                       dict(candidate(BASE+"drm"), drm_protected=True),
                       dict(candidate(BASE+"unknown"), encryption_status="UNKNOWN")]
        accepted = guarded_inventory_candidates(candidates,self.raw,self.backup,
                   deleted=self.deleted,dedup=self.dedup,secret=SECRET)
        self.assertEqual({normalized_url(r["url"]) for r in accepted},expected)
        self.assertEqual(len(accepted),2)
        self.assertFalse(report["publication_allowed"])
        self.assertFalse(report["scheduler_enabled"])

    def test_conflicting_and_ambiguous_metadata_never_enters_ordinary_pool(self):
        from v2.discover import candidate_pool
        text = ('#EXTM3U\n'
                '#EXTINF:-1 TVG-COUNTRY="US",Foreign TV\n'+BASE+'foreign\n'
                '#EXTINF:-1 tvg-country="TR" TVG-COUNTRY="US",Conflict TV\n'+BASE+'duplicate\n'
                '#EXTINF:-1 group-title="Digital Radio Stations",Fixture TV\n'+BASE+'radio\n'
                '#EXTINF:-1 group-title="DRM Premium",Fixture TV\n'+BASE+'drm\n'
                '#EXTINF:-1 tvg-country="TR",Mux TV\n#EXTVLCOPT:program=101\n'+BASE+'mux\n'
                '#EXTINF:-1 tvg-country="TR",Ambiguous TV\n#EXTVLCOPT:program=101\n#EXTVLCOPT:program=102\n'+BASE+'ambiguous\n'
                '#EXTINF:-1 tvg-country="TR",Shared TV\n'+BASE+'conflict\n'
                '#EXTINF:-1 tvg-country="US",Shared TV\n'+BASE+'conflict\n'
                '#EXTINF:-1 tvg-country="TR",Fresh TV\n'+BASE+'fresh\n')
        pool, review = candidate_pool([("one",text)],self.raw.decode(),{"one":"TR"},backup_text=self.backup.decode())
        self.assertEqual([r["url"] for r in pool],[BASE+"fresh"])
        self.assertTrue(any(r.get("program_number")==101 for r in review))

    def test_missing_or_corrupt_inputs_before_adapter(self):
        adapter = Mock(side_effect=AssertionError("Unexpected adapter call"))
        for changes in (dict(deleted=None),dict(dedup=None),dict(deleted=b"corrupt"),
                        dict(backup_raw=None),dict(decisions={"bad":"REJECT"})):
            with self.subTest(changes=changes), self.assertRaises((ValueError, KeyError)):
                self.engine({"one":adapter,"two":adapter}, **changes)
        adapter.assert_not_called()
        self.assertFalse(self.path.exists())

    def test_retry_resume_and_decision_persistence(self):
        payload = catalogue((BASE+"new","TR","Fixture TV"))
        first = Mock(return_value=payload)
        second = Mock(side_effect=TimeoutError())
        result = self.engine({"one":first,"two":second})
        self.assertEqual(result["status"],"INCOMPLETE")
        self.assertEqual(result["candidates"],[])
        self.assertEqual(second.call_count,3)
        decisions = {h:"REJECT" for h in url_hashes(BASE+"new")}
        path = self.root/"common-decisions.enc"
        path.write_bytes(encrypt(json.dumps({"schema":"MADSC55-COMMON-DECISIONS-1",
                                           "decisions":decisions}).encode(),SECRET))
        result = self.engine({"one":Mock(side_effect=AssertionError("Checkpoint ignored")),
                              "two":Mock(return_value=payload)}, decisions=load_decisions(path,SECRET))
        self.assertEqual(result["status"],"METADATA_COMPLETE")
        self.assertEqual(result["candidates"],[])
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["scheduler_enabled"])

    def test_temporary_dns_retry_and_invalid_baseline_before_io(self):
        payload=catalogue((BASE+"new","TR","Fixture TV"))
        reader=Mock(side_effect=[URLError(socket.gaierror(socket.EAI_AGAIN,"temporary")),payload])
        self.assertEqual(failure(URLError(socket.gaierror(socket.EAI_AGAIN,"temporary")),100),("DNS",0,True))
        report=self.engine({"one":reader,"two":Mock(return_value=payload)})
        self.assertEqual(report["status"],"METADATA_COMPLETE")
        self.assertEqual(reader.call_count,2)
        blocked=Mock(side_effect=AssertionError("Unexpected adapter call"))
        with self.assertRaises(ValueError):
            self.engine({"one":blocked,"two":blocked},baseline={"source_audit":[{"source":"one","entries":-1}]})
        blocked.assert_not_called()

    def test_error_classes_and_source_loss(self):
        for code in (403,404,503):
            self.assertEqual(failure(HTTPError(BASE,code,"",{},None),100),
                             ("HTTP_"+str(code),0,code==503))
        self.assertEqual(failure(URLError(socket.gaierror()),100),("DNS",0,False))
        self.assertEqual(failure(TimeoutError(),100),("TIMEOUT",0,True))
        self.assertEqual(failure(HTTPError(BASE,429,"",{"Retry-After":"120"},None),100)[0],"RATE_LIMITED")
        payload=catalogue((BASE+"new","TR","Fixture TV"))
        result=self.engine({n["id"]:lambda _:payload for n in SOURCES},
                           baseline={"source_audit":[{"source":"one","entries":20}]})
        self.assertEqual(result["status"],"INCOMPLETE")
        self.assertEqual(result["candidates"],[])


    def test_authenticated_index_and_legacy_raw_hash_coverage(self):
        from v2.discovery_archive_readiness import verify_archives
        from v2.package_a_transaction import authenticated_blocks
        from v2.secure_archive import decrypt
        sha=lambda blob:hashlib.sha256(blob).hexdigest()
        legacy=sha((BASE+"legacy").encode())
        doc=json.loads(decrypt(self.deleted,SECRET))
        doc["stream_policy_blocks"]={legacy:"ENCRYPTED_STREAM"}
        doc["stream_policy_url_identity_version"]=1
        deleted=encrypt(json.dumps(doc).encode(),SECRET)
        original=(deleted,self.dedup)
        receipt=verify_archives(deleted,self.dedup,deleted_sha256=sha(deleted),
                                dedup_sha256=sha(self.dedup),secret=SECRET)
        index=authenticated_blocks(deleted,self.dedup,SECRET)
        self.assertEqual(receipt["blocked_digest_count"],len(index))
        self.assertIn(legacy,index)
        for name in ("dead","copy"):
            self.assertTrue(url_hashes(BASE+name)<=index)
            self.assertTrue(url_hashes("https://EXAMPLE.invalid:443/"+name)<=index)
        payload=catalogue(*[(BASE+n,"TR","Fixture TV") for n in ("dead","copy","legacy","fresh")])
        report=self.engine({n["id"]:lambda _:payload for n in SOURCES},deleted=deleted)
        self.assertEqual([r["url"] for r in report["candidates"]],[BASE+"fresh"])
        accepted=guarded_inventory_candidates([candidate(BASE+n) for n in ("dead","copy","legacy","fresh")],
                  self.raw,self.backup,deleted=deleted,dedup=self.dedup,secret=SECRET)
        self.assertEqual([r["url"] for r in accepted],[BASE+"fresh"])
        self.assertEqual((deleted,self.dedup),original)
        self.assertFalse(receipt["network_used"])
        self.assertFalse(receipt["storage_provenance_verified"])

    def test_unversioned_policy_hashes_fail_closed_before_discovery(self):
        from v2.secure_archive import decrypt
        doc=json.loads(decrypt(self.deleted,SECRET))
        doc["stream_policy_blocks"]={hashlib.sha256((BASE+"legacy").encode()).hexdigest():"ENCRYPTED_STREAM"}
        blob=encrypt(json.dumps(doc).encode(),SECRET)
        adapter=Mock(side_effect=AssertionError("Network forbidden"))
        with self.assertRaises(ValueError):
            self.engine({"one":adapter,"two":adapter},deleted=blob)
        adapter.assert_not_called()
        self.assertFalse(self.path.exists())

    def test_wrong_archive_digest_and_key_reject_before_candidate_processing(self):
        from v2.discovery_archive_readiness import verify_archives
        sha=lambda blob:hashlib.sha256(blob).hexdigest()
        with self.assertRaises(ValueError):
            verify_archives(self.deleted,self.dedup,deleted_sha256="0"*64,
                            dedup_sha256=sha(self.dedup),secret=SECRET)
        adapter=Mock(side_effect=AssertionError("Network forbidden"))
        from cryptography.exceptions import InvalidTag
        with self.assertRaises(InvalidTag):
            self.engine({"one":adapter,"two":adapter},secret="wrong-fixture-key")
        adapter.assert_not_called()
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
