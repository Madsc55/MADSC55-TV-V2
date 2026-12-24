import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from v2.secure_archive import encrypt
from v2.test_owner_package4_isolated_acceptance import Package4IsolatedAcceptance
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

    def test_drive_restore_is_bound_to_retained_revision(self):
        from v2.package5_archive_ibo import drive_backup, drive_restore
        blob = encrypt(b'{"schema":1,"entries":{}}', SECRET)
        kind = "DELETED_BROKEN_ARCHIVE"
        service = Mock()
        service.files().create().execute.return_value = dict(id="file", headRevisionId="rev",
            parents=["folder"], sha256Checksum=digest(blob), size=str(len(blob)))
        receipt = drive_backup(service, "folder", kind, blob, SECRET, media_upload=Mock())
        revisions = service.revisions()
        revisions.get().execute.return_value = dict(id="rev", size=str(len(blob)), keepForever=True)
        revisions.get_media().execute.return_value = blob
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / (kind + ".enc")
            self.assertTrue(drive_restore(service, receipt, dest, SECRET)["isolated_restore_verified"])
            self.assertEqual(dest.read_bytes(), blob)
            revisions.get_media.assert_called_with(fileId="file", revisionId="rev")
            revisions.get().execute.return_value["id"] = "different"
            with self.assertRaisesRegex(ValueError, "revision"):
                drive_restore(service, receipt, dest, SECRET)

    def test_drive_pair_preflight_and_interruption_no_partial_output(self):
        from v2.owner_drive_archive import restore_pair
        from unittest.mock import patch
        from v2.private_source_clients import KINDS
        blobs={k:encrypt(json.dumps({"schema":schema,"entries":{}}).encode(),SECRET)
               for k,schema in zip(KINDS,(1,SCHEMA))}
        expected={k:digest(b) for k,b in blobs.items()}
        receipts={k:dict(verify_archive(k,b,expected[k],SECRET),file_id="file"+str(i),revision_id="rev"+str(i))
                  for i,(k,b) in enumerate(blobs.items())}
        for r in receipts.values():
            del r["entries"];del r["excluded_hashes"]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);output=root/"pair"
            service=Mock()
            bad={k:dict(r) for k,r in receipts.items()}
            bad[KINDS[1]]["cipher_sha256"]="0"*64
            with self.assertRaises(ValueError):
                restore_pair(service,bad,output,expected,SECRET)
            service.revisions.assert_not_called()
            def get(**kwargs):
                i=int(kwargs["fileId"][-1]); blob=blobs[KINDS[i]]
                return Mock(execute=Mock(return_value=dict(id="rev"+str(i),size=str(len(blob)),keepForever=True)))
            revisions=service.revisions()
            revisions.get.side_effect=get
            def media(**kwargs):
                i=int(kwargs["fileId"][-1])
                return Mock(execute=Mock(return_value=blobs[KINDS[i]]))
            revisions.get_media.side_effect=media
            with patch("v2.production_payload_bundle._promote_no_replace",side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    restore_pair(service,receipts,output,expected,SECRET)
            self.assertFalse(output.exists())
            self.assertEqual(list(root.iterdir()),[])
            result=restore_pair(service,receipts,output,expected,SECRET)
            self.assertTrue(result["drive_pinned_revisions_verified"])
            self.assertFalse(result["production_accepted"])
            for k,blob in blobs.items():
                self.assertEqual((output/(k+".enc")).read_bytes(),blob)
            service.files.assert_not_called()
            with self.assertRaises(FileExistsError):
                restore_pair(service,receipts,output,expected,SECRET)

    def test_drive_pair_cli_rejects_missing_or_duplicate_receipts_before_connection(self):
        from v2.owner_drive_archive import main
        from v2.private_source_clients import KINDS
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); path=root/"receipt.json"; output=root/"pair"
            args=["restore-pair","--file",str(output),"--receipt",str(path)]
            env=dict(V2_ARCHIVE_PASSPHRASE=SECRET,V2_ARCHIVE_DRIVE_ACCESS_TOKEN="fixture")
            env.update({k+"_SHA256":"a"*64 for k in KINDS})
            factory=Mock()
            for body in ("{}", '{"DEDUP_ARCHIVE":{},"DEDUP_ARCHIVE":{}}'):
                path.write_text(body)
                self.assertEqual(main(args,env=env,service_factory=factory),1)
            factory.assert_not_called()
            self.assertFalse(output.exists())

    def test_drive_restore_rejects_malformed_metadata_before_media(self):
        from v2.package5_archive_ibo import MAX_BYTES, drive_restore
        receipt = {"file_id": "file", "revision_id": "rev"}
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "isolated.enc"
            for size in (True, 1, 1.0, None, "", "0", "01", "+1", " 1", "１",
                         str(MAX_BYTES + 1), "9" * 5000):
                with self.subTest(size_type=type(size).__name__):
                    service = Mock()
                    revisions = service.revisions()
                    revisions.get().execute.return_value = dict(id="rev", size=size, keepForever=True)
                    with self.assertRaisesRegex(ValueError, "Invalid pinned Drive revision"):
                        drive_restore(service, receipt, destination, SECRET)
                    revisions.get_media.assert_not_called()
                    self.assertFalse(destination.exists())

    def test_drive_cli_rejects_local_receipt_before_service_creation(self):
        from v2.owner_drive_archive import main
        env = dict(DEDUP_ARCHIVE_SHA256="a"*64, V2_ARCHIVE_PASSPHRASE=SECRET,
                   V2_ARCHIVE_DRIVE_ACCESS_TOKEN="fixture")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            receipt = root / "receipt.json"
            destination = root / "isolated.enc"
            candidate = dict(kind="DEDUP_ARCHIVE", file_id="file", revision_id="rev",
                             cipher_sha256="a"*64, plain_sha256="b"*64)
            args = ["restore", "--archive", "DEDUP_ARCHIVE", "--file", str(destination),
                    "--receipt", str(receipt)]
            factory = Mock()
            for bad in (dict(candidate, kind="DELETED_BROKEN_ARCHIVE"),
                        dict(candidate, cipher_sha256="c"*64), dict(candidate, file_id="file/path")):
                receipt.write_text(json.dumps(bad), encoding="utf-8")
                self.assertEqual(main(args, env=env, service_factory=factory), 1)
            factory.assert_not_called()
            self.assertFalse(destination.exists())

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

    def test_pair_restore_rejects_bad_copy_before_output(self):
        from v2.package5_archive_ibo import restore_archive_pair
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            sources,copies,expected={},{},{}
            for kind,schema in (("DELETED_BROKEN_ARCHIVE",1),("DEDUP_ARCHIVE",SCHEMA)):
                blob=encrypt(json.dumps({"schema":schema,"entries":{}}).encode(),SECRET)
                sources[kind]=root/(kind+".source")
                copies[kind]=root/(kind+".copy")
                sources[kind].write_bytes(blob)
                copies[kind].write_bytes(blob)
                expected[kind]=digest(blob)
            result=restore_archive_pair(sources,copies,expected,root/"restored",SECRET)
            self.assertTrue(result["pair_verified"])
            copies["DEDUP_ARCHIVE"].write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                restore_archive_pair(sources,copies,expected,root/"bad",SECRET)
            self.assertFalse((root/"bad").exists())

    def test_s3_plaintext_mismatch_never_creates_output(self):
        kind="DELETED_BROKEN_ARCHIVE"
        blob=encrypt(b'{"schema":1,"entries":{}}',SECRET)
        client=Mock()
        client.get_bucket_versioning.return_value={"Status":"Enabled"}
        client.put_object.return_value={"VersionId":"v1"}
        receipt=s3_backup(client,"fixture-private","backups",kind,blob,SECRET)
        receipt["plain_sha256"]="0"*64
        client.get_object.return_value={"VersionId":"v1","ContentLength":len(blob),"Body":io.BytesIO(blob)}
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/(kind+".enc")
            with self.assertRaises(ValueError):
                s3_restore(client,receipt,target,SECRET)
            self.assertFalse(target.exists())

    def test_vault_versioned_roundtrip_and_missing_key(self):
        from cryptography.fernet import Fernet
        from v2.turk_authorized_vault import Vault
        from v2.private_source_clients import vault_s3_roundtrip
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            key=Fernet.generate_key().decode()
            source=root/"vault.enc"
            Vault(source,key).add("fixture","https://example.invalid/live","fixture",True,True)
            raw=source.read_bytes()
            env=dict(AWS_REGION="eu-west-1",V2_ARCHIVE_S3_BUCKET="fixture-private",V2_ARCHIVE_S3_PREFIX="backups",AWS_ACCESS_KEY_ID="fixture",AWS_SECRET_ACCESS_KEY="fixture",V2_AUTHORIZED_VAULT_SHA256=digest(raw))
            factory=Mock()
            with self.assertRaises(ValueError):
                vault_s3_roundtrip(env,source,root/"restore.enc",factory=factory)
            factory.assert_not_called()
            client=factory.return_value
            client.get_bucket_versioning.return_value={"Status":"Enabled"}
            client.put_object.return_value={"VersionId":"v1"}
            client.get_object.return_value={"VersionId":"v1","ContentLength":len(raw),"Body":io.BytesIO(raw)}
            result=vault_s3_roundtrip(dict(env,V2_AUTHORIZED_VAULT_FERNET_KEY=key),source,root/"restore.enc",factory=factory)
            self.assertTrue(result["isolated_restore_verified"])
            self.assertEqual((root/"restore.enc").read_bytes(),raw)

    def test_normalized_package_duplicate_and_bound_evidence(self):
        from v2.ibo_package_acceptance import validate,verify_bound_package
        with self.assertRaises(ValueError):
            validate([("one","https://example.invalid/live"),("two","https://EXAMPLE.invalid:443/live")])
        text,proof=fixture(2500)
        data=b"offline proof"
        for row in proof.values():
            row.update(video_sha256=digest(data),audio_sha256=digest(data))
        for target in (1000,2000,2500):
            output,manifest=package(text,target,proof)
            self.assertTrue(verify_bound_package(text,target,proof,output.encode(),manifest,read_evidence=lambda _:data)["evidence_bytes_verified"])
            with self.assertRaises(ValueError):
                verify_bound_package(text,target,proof,output.encode(),manifest,read_evidence=lambda _:b"wrong")

    def test_decision_reconciliation_and_import_revision(self):
        from v2.package5_archive_ibo import reconcile_decisions
        from v2.secure_archive import decrypt
        from v2.ibo_import_visibility_audit import compare_import_payload
        old="https://EXAMPLE.invalid:443/live"
        h=digest(old.encode())
        blob=encrypt(json.dumps({"schema":"MADSC55-COMMON-DECISIONS-1","decisions":{h:"REJECT"}}).encode(),SECRET)
        report,new=reconcile_decisions([{"url_sha256":h}],[{"url":old}],blob,SECRET)
        self.assertTrue(report["complete"])
        self.assertIn(digest(b"https://example.invalid/live"),json.loads(decrypt(new,SECRET))["decisions"])
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/live\n'
        imported=raw.replace(b"One",b"Old")
        result=compare_import_payload(raw,imported,{"playlist_sha256":digest(imported),"counts":{"A":1}})
        self.assertEqual(result["status"],"DIFFERENT_IMPORTED_REVISION")
        self.assertFalse(result["player_cache_cause_verified"])


    def test_75_synthetic_favorite_groups_stable_unique_plan(self):
        rows=[]
        for i in range(75):
            main=dict(tvg_id=f"fixture.{i}",country="TR",channel_identity=f"fixture-{i}",
                      identity_evidence_verified=True,primary=True,url=f"https://example.invalid/{i}/main")
            rows.extend([main,dict(main,primary=False,url=f"https://example.invalid/{i}/alt2"),
                         dict(main,primary=False,url=f"https://example.invalid/{i}/alt1")])
        original=[dict(row) for row in rows]
        result=favorite_plan(rows)
        self.assertEqual(result,favorite_plan(list(reversed(rows))))
        self.assertEqual(len(result["changes"]),150)
        ids={row["new_tvg_id"] for row in result["changes"]}
        self.assertEqual(len(ids),150)
        self.assertFalse(ids & {row["tvg_id"] for row in rows})
        self.assertEqual(rows,original)
        self.assertFalse(result["playlist_modified"])
        self.assertFalse(result["device_verified"])

    def test_reconciliation_rejects_duplicate_decision_keys(self):
        from v2.package5_archive_ibo import reconcile_decisions
        h="a"*64
        raw=('{"schema":"MADSC55-COMMON-DECISIONS-1","decisions":{"'+h+'":"REJECT","'+h+'":"REJECT"}}').encode()
        with self.assertRaises(ValueError):
            reconcile_decisions([],[],encrypt(raw,SECRET),SECRET)

class ArchiveMemoryChainTests(unittest.TestCase):
    def test_cloud_parity_before_migration(self):
        from unittest.mock import patch
        from v2.package5_archive_ibo import reconcile_archive_memory_restore
        from v2.private_source_clients import KINDS
        blobs={k:encrypt(json.dumps({"schema":schema,"entries":{}}).encode(),SECRET)
               for k,schema in zip(KINDS,(1,SCHEMA))}
        expected={k:digest(v) for k,v in blobs.items()}
        kwargs=dict(checkpoint=b"fixture",decisions=b"fixture",observations=b"fixture",
                    historical_receipt={"restored_rows":28844},decision_sha256="0"*64,
                    drive_copies=dict(blobs),s3_copies=dict(blobs))
        with patch("v2.decision_memory_migrator.migrate",return_value=(b"encrypted-fixture",{"historical_rows":28844})) as migration:
            bad=dict(kwargs,s3_copies=dict(blobs,DEDUP_ARCHIVE=b"bad"))
            with self.assertRaisesRegex(ValueError,"Cloud copy byte mismatch"):
                reconcile_archive_memory_restore(blobs,expected,SECRET,**bad)
            migration.assert_not_called()
            drive_only = {k: v for k, v in kwargs.items() if k != "s3_copies"}
            _, drive_report = reconcile_archive_memory_restore(blobs, expected, SECRET, **drive_only)
            self.assertEqual(set(drive_report["cloud_copies"]), {"drive"})
            self.assertFalse(drive_report["external_restore_verified"])
            migration.reset_mock()
            _,report=reconcile_archive_memory_restore(blobs,expected,SECRET,**kwargs)
            self.assertTrue(report["cloud_copies"]["drive"]["byte_parity_verified"])
            self.assertFalse(report["external_restore_verified"])
            self.assertFalse(report["production_accepted"])
            migration.assert_called_once()


class OwnerDriveArchiveTests(unittest.TestCase):
    def setup_folder(self, service):
        service.files().get().execute.return_value = dict(
            id="folder", mimeType="application/vnd.google-apps.folder",
            trashed=False, ownedByMe=True, capabilities={"canAddChildren": True})
        service.permissions().list().execute.return_value = {
            "permissions": [{"type": "user", "role": "owner"}]}

    def test_manual_backup_and_new_local_restore(self):
        from v2.owner_drive_archive import backup, restore
        from v2.private_source_clients import KINDS
        for kind, schema in zip(KINDS, (1, SCHEMA)):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source = root / "source.enc"
                blob = encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), SECRET)
                source.write_bytes(blob)
                h = digest(blob)
                upload, independent_reader = Mock(), Mock()
                self.setup_folder(upload)
                upload.files().create().execute.return_value = {
                    "id": "file", "headRevisionId": "revision", "parents": ["folder"],
                    "size": str(len(blob)), "sha256Checksum": h}
                upload.revisions().get().execute.return_value = {
                    "id": "revision", "keepForever": True, "size": str(len(blob))}
                upload.files().get().execute.side_effect = [
                    upload.files().get().execute.return_value,
                    dict(upload.files().create().execute.return_value, ownedByMe=True, trashed=False)]
                receipt = backup(upload, "folder", kind, source, h, SECRET, media_upload=Mock())
                self.assertEqual(upload.permissions().list.call_args.kwargs["fileId"], "file")
                upload.files().create().execute.assert_called_once()
                independent_reader.revisions().get().execute.return_value = {
                    "id": "revision", "keepForever": True, "size": str(len(blob))}
                independent_reader.revisions().get_media.return_value.execute.return_value = blob
                target = root / (kind + ".enc")
                self.assertTrue(restore(independent_reader, receipt, target, h, SECRET)["isolated_restore_verified"])
                self.assertEqual(target.read_bytes(), blob)
                independent_reader.revisions().get_media.assert_called_once_with(fileId="file", revisionId="revision")
                with self.assertRaises(FileExistsError):
                    restore(independent_reader, receipt, target, h, SECRET)
                with self.assertRaises(ValueError):
                    restore(independent_reader, receipt, target, "0" * 64, SECRET)

    def test_rejects_shared_link_and_unreviewed_users_before_upload(self):
        from v2.owner_drive_archive import backup
        blob = encrypt(b'{"schema":1,"entries":{}}', SECRET)
        service = Mock()
        self.setup_folder(service)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source.enc"
            source.write_bytes(blob)
            for extra in ({"type": "anyone", "role": "reader"},
                          {"type": "user", "role": "reader", "emailAddress": "unknown@example.invalid"}):
                service.permissions().list().execute.return_value = {
                    "permissions": [{"type": "user", "role": "owner"}, extra]}
                with self.assertRaisesRegex(ValueError, "audience"):
                    backup(service, "folder", "DELETED_BROKEN_ARCHIVE", source,
                           digest(blob), SECRET, media_upload=Mock())
            service.files().create.assert_not_called()

    def test_backup_rejects_unowned_folder_and_unconfirmed_retention(self):
        from v2.owner_drive_archive import backup, verify_destination
        service = Mock()
        self.setup_folder(service)
        service.files().get().execute.return_value["ownedByMe"] = False
        with self.assertRaises(ValueError):
            verify_destination(service, "folder", set())
        service.files().create.assert_not_called()
        self.setup_folder(service)
        blob = encrypt(b'{"schema":1,"entries":{}}', SECRET)
        service.files().create().execute.return_value = dict(
            id="file", headRevisionId="rev", parents=["folder"],
            size=str(len(blob)), sha256Checksum=digest(blob))
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "source.enc"
            src.write_bytes(blob)
            for change in ({"keepForever": False}, {"id": "different"}, {"size": "0"}):
                pin = dict(id="rev", size=str(len(blob)), keepForever=True)
                pin.update(change)
                service.revisions().get().execute.return_value = pin
                with self.assertRaisesRegex(ValueError, "retention"):
                    backup(service, "folder", "DELETED_BROKEN_ARCHIVE", src,
                           digest(blob), SECRET, media_upload=Mock())

    def test_file_grants_and_head_rechecked_before_issuing_receipt(self):
        from v2.owner_drive_archive import backup
        blob = encrypt(b'{"schema":1,"entries":{}}', SECRET)
        stored = dict(id="file", headRevisionId="rev", parents=["folder"],
                      size=str(len(blob)), sha256Checksum=digest(blob))
        owner = {"type": "user", "role": "owner"}
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "source.enc"
            src.write_bytes(blob)
            for change in ({"ownedByMe": False}, {"headRevisionId": "new"}, {"parents": ["other"]}, {}):
                service = Mock()
                self.setup_folder(service)
                service.files().create().execute.return_value = stored
                current = dict(stored, ownedByMe=True, trashed=False)
                current.update(change)
                service.files().get().execute.side_effect = [
                    service.files().get().execute.return_value, current]
                service.revisions().get().execute.return_value = {
                    "id": "rev", "keepForever": True, "size": str(len(blob))}
                service.permissions().list().execute.side_effect = [
                    {"permissions": [owner]}, {"permissions": [owner], "nextPageToken": "more"},
                    {"permissions": [{"type": "anyone", "role": "reader"}]}]
                with self.assertRaisesRegex(ValueError, "readback" if change else "audience"):
                    backup(service, "folder", "DELETED_BROKEN_ARCHIVE", src,
                           digest(blob), SECRET, media_upload=Mock())
                if not change:
                    self.assertEqual(service.permissions().list.call_args.kwargs["pageToken"], "more")

    def test_malformed_paging_and_ambiguous_receipts_are_rejected(self):
        from v2.owner_drive_archive import verify_audience, unique_receipt_fields
        service = Mock()
        for token in ("", 0, False, " "):
            service.permissions().list().execute.return_value = {
                "permissions": [{"type": "user", "role": "owner"}], "nextPageToken": token}
            with self.assertRaises(ValueError):
                verify_audience(service, "file", set())
        with self.assertRaises(ValueError):
            json.loads('{"file_id":"first","file_id":"second"}', object_pairs_hook=unique_receipt_fields)

    def test_failed_backup_does_not_leave_empty_receipt_or_overwrite(self):
        from v2.owner_drive_archive import main
        from unittest.mock import patch
        env = dict(DEDUP_ARCHIVE_SHA256="a"*64, V2_ARCHIVE_PASSPHRASE=SECRET,
                   V2_ARCHIVE_DRIVE_FOLDER_ID="folder", V2_ARCHIVE_DRIVE_ACCESS_TOKEN="fixture")
        with tempfile.TemporaryDirectory() as tmp, patch(
                "v2.owner_drive_archive.backup", side_effect=ValueError) as send:
            path = Path(tmp) / "receipt"
            args = ["backup", "--archive", "DEDUP_ARCHIVE", "--file", "src", "--receipt", str(path)]
            self.assertEqual(main(args, env=env, service_factory=Mock()), 1)
            self.assertFalse(path.exists())
            path.write_bytes(b"existing")
            self.assertEqual(main(args, env=env, service_factory=Mock()), 1)
            self.assertEqual(path.read_bytes(), b"existing")
            send.assert_called_once()

    def test_cli_cannot_read_credential_or_call_service_in_actions(self):
        from v2.owner_drive_archive import main
        factory = Mock()
        result = main(["backup", "--archive", "DEDUP_ARCHIVE", "--file", "src", "--receipt", "receipt"],
                      env={"GITHUB_ACTIONS": "true"}, service_factory=factory)
        self.assertEqual(result, 1)
        factory.assert_not_called()


if __name__ == "__main__":
    unittest.main()
