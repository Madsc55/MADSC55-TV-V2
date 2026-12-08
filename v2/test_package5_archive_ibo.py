import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from v2.secure_archive import encrypt
from v2.package5_archive_ibo import verify_archive, restore_independent, s3_backup, s3_restore, reconcile_history, favorite_plan, digest
from v2.dedup_archive import SCHEMA
from v2.test_ibo_package_acceptance import fixture
from v2.ibo_package_acceptance import package, verify_package

SECRET = "offline-archive-fixture-key"


class PackageFiveTests(unittest.TestCase):
    def test_independent_archives_no_clobber(self):
        for kind, schema in (("DELETED_BROKEN_ARCHIVE", 1), ("DEDUP_ARCHIVE", SCHEMA)):
            blob = encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), SECRET)
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp) / (kind + ".enc")
                receipt = restore_independent(kind, blob, target, digest(blob), SECRET)
                self.assertTrue(receipt["isolated_restore_verified"])
                self.assertEqual(target.read_bytes(), blob)
                with self.assertRaises(FileExistsError):
                    restore_independent(kind, blob, target, digest(blob), SECRET)
                with self.assertRaises(ValueError):
                    verify_archive(kind, blob, "0"*64, SECRET)

    def test_s3_versioned_restore_contract(self):
        kind = "DELETED_BROKEN_ARCHIVE"
        blob = encrypt(b'{"schema":1,"entries":{}}', SECRET)
        client = Mock()
        client.get_bucket_versioning.return_value = {"Status":"Enabled"}
        client.put_object.return_value = {"VersionId":"v1"}
        receipt = s3_backup(client,"fixture-private","backups",kind,blob,SECRET)
        self.assertEqual(client.put_object.call_args.kwargs["IfNoneMatch"],"*")
        client.get_object.return_value = {"VersionId":"v1","ContentLength":len(blob),"Body":io.BytesIO(blob)}
        with tempfile.TemporaryDirectory() as tmp:
            result = s3_restore(client,receipt,Path(tmp)/(kind+".enc"),SECRET)
            self.assertTrue(result["isolated_restore_verified"])
            self.assertEqual(client.get_object.call_args.kwargs["VersionId"],"v1")

    def test_historical_hash_reconciliation(self):
        url = "https://example.invalid/live"
        result = reconcile_history([{"url_sha256":digest(url.encode())},{"url_sha256":"a"*64}],
                                   [{"url":"https://EXAMPLE.invalid:443/live"}])
        self.assertEqual(len(result["matched"]),1)
        self.assertEqual(result["unresolved"],["a"*64])
        self.assertFalse(result["complete"])

    def test_favorite_plan_preserves_primary(self):
        main = {"tvg_id":"fixture.tr","country":"TR","channel_identity":"fixture",
                "identity_evidence_verified":True,"primary":True,"url":"https://example.invalid/main"}
        alt = dict(main,primary=False,url="https://example.invalid/alt")
        result = favorite_plan([main,alt])
        self.assertEqual(len(result["changes"]),1)
        self.assertEqual(main["tvg_id"],"fixture.tr")
        self.assertTrue(result["changes"][0]["new_tvg_id"].startswith("fixture.tr.alt."))
        with self.assertRaises(ValueError):
            favorite_plan([main,dict(alt,country="US")])

    def test_2500_package_exact_readback(self):
        text, evidence = fixture(2500)
        output, manifest = package(text,2500,evidence)
        self.assertEqual(manifest["records"],2500)
        self.assertEqual(verify_package(text,2500,evidence,output.encode(),manifest)["status"],
                         "OFFLINE_PACKAGE_EXACT_MATCH")

if __name__ == "__main__":
    unittest.main()
