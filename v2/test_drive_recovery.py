import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile

import yaml
from v2 import drive_recovery as recover
from v2.drive_recovery_reader import DriveReader, NoRedirect, PINS, digest, fetch, identity
from v2.main_actions_security_gate import audit_one


def example():
    body = b"sealed-fixture"
    pin = dict(name="fixture.zip", file=identity("file-id"), revision=identity("new"),
               prior=identity("old"), size=len(body), sha256=digest(body))
    item = dict(name=pin["name"], id="file-id", headRevisionId="new", size=str(len(body)),
                sha256Checksum=digest(body), mimeType="application/zip", trashed=False,
                capabilities={"canDownload": True, "canReadRevisions": True})
    revisions = [{"id": name, "size": str(len(body)), "keepForever": True} for name in ("old", "new")]
    return body, pin, item, revisions


class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.reader = DriveReader("mock-token")

    def test_exact_pinned_read_and_independent_media_read(self):
        data, pin, item, revisions = example()
        page = {"files": [item]}
        self.reader.get = Mock(side_effect=[page, {"revisions": revisions}, data, page])
        blob, result = self.reader.download(pin)
        self.assertEqual(blob, data)
        self.assertTrue(result["both_revisions_kept_verified_here"])
        self.assertNotIn("file-id", json.dumps(result))
        self.assertEqual(self.reader.get.call_args_list[2].args[0], "/file-id/revisions/new")
        item["capabilities"]["canReadRevisions"] = False
        self.reader.get = Mock(side_effect=[page, data, page])
        self.assertFalse(self.reader.download(pin)[1]["both_revisions_kept_verified_here"])
        self.assertEqual(self.reader.get.call_args_list[1].args[0], "/file-id")

    def test_no_cross_file_fallback_or_incomplete_listing(self):
        data, pin, item, revisions = example()
        page = {"files": [item]}
        for candidate in ({"files": []}, {"files": [item, item]}, dict(page, nextPageToken="x"),
                          dict(page, incompleteSearch=True), {"files": [dict(item, trashed=True)]},
                          {"files": [dict(item, headRevisionId="same-content-different-revision")]},
                          {"files": [dict(item, id="other-file")]},
                          {"files": [dict(item, id="../other")]},
                          {"files": [dict(item, size="1234")]},
                          {"files": [dict(item, sha256Checksum="0"*64)]}):
            self.reader.get = Mock(return_value=candidate)
            with self.assertRaises(ValueError):
                self.reader.download(pin)
            self.reader.get.assert_called_once()
        for bad in ([revisions[0]], [revisions[0], revisions[0]],
                    [dict(revisions[0], keepForever=False), revisions[1]]):
            self.reader.get = Mock(side_effect=[page, {"revisions": bad}])
            with self.assertRaises(ValueError):
                self.reader.download(pin)

    def test_no_media_substitution_head_drift_or_disclosure(self):
        data, pin, item, revisions = example()
        page = {"files": [item]}
        item["capabilities"]["canReadRevisions"] = False
        for blob, after in ((b"x"*len(data), page), (data[:-1], page),
                            (data, {"files": [dict(item, headRevisionId="later")]})):
            self.reader.get = Mock(side_effect=[page, blob, after])
            with self.assertRaises(ValueError):
                self.reader.download(pin)
        self.assertIsNone(NoRedirect().redirect_request(None))
        with self.assertRaises(ValueError):
            self.reader.get = DriveReader("mock-token").get
            self.reader.get("https://example.invalid", {})
        response = io.BytesIO(b'{"id":"a","id":"b"}')
        response.status = 200
        with patch("v2.drive_recovery_reader.build_opener") as opener:
            opener.return_value.open.return_value = response
            with self.assertRaises(ValueError):
                DriveReader("mock-token").get("", {})
            req = opener.return_value.open.call_args.args[0]
            self.assertEqual(req.get_method(), "GET")
            self.assertNotIn("mock-token", req.full_url)
            self.assertEqual(req.unredirected_hdrs.get("Authorization"), "Bearer mock-token")

    def test_partial_download_never_has_a_success_receipt(self):
        with tempfile.TemporaryDirectory() as d, patch.object(DriveReader, "download",
                side_effect=[(b"fixture", {}), ValueError("unverified")]):
            folder = Path(d) / "owner-drive-inputs"
            with self.assertRaises(ValueError):
                fetch(Path(d), "mock-token")
            self.assertFalse((folder / "downloads.json").exists())
            self.assertEqual((folder / "recovery.zip").stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                fetch(Path(d), "mock-token")

    def test_receipt_requires_both_downloads_without_extra_data(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            receipt = {k: {"zip_sha256": p["sha256"], "bytes": p["size"],
                           "revision_sha256": p["revision"], "head_before_after_equal": True,
                           "both_revisions_kept_verified_here": False} for k, p in PINS.items()}
            target = folder / "downloads.json"
            target.write_text(json.dumps(receipt))
            self.assertEqual(recover.checked_downloads(folder), receipt)
            for change in (dict(file_id="private"), dict(zip_sha256="b"*64),
                           dict(head_before_after_equal=False), dict(both_revisions_kept_verified_here=1)):
                target.write_text(json.dumps(dict(receipt, history=dict(receipt["history"], **change))))
                with self.assertRaises(ValueError):
                    recover.checked_downloads(folder)
            target.write_text(json.dumps({"history": receipt["history"]}))
            with self.assertRaises(ValueError):
                recover.checked_downloads(folder)


class RestartTests(unittest.TestCase):
    def test_pinned_zip_members_are_read_as_data_only(self):
        def read(names, expected_hash=None):
            data = io.BytesIO()
            with zipfile.ZipFile(data, "w") as archive:
                for name in names:
                    archive.writestr(name, b"sealed")
            blob = data.getvalue()
            return recover.unpack(blob, {"size": len(blob), "sha256": expected_hash or digest(blob)}, {"a.enc"})
        self.assertEqual(read(["a.enc"]), {"a.enc": b"sealed"})
        with self.assertRaises(ValueError):
            read(["a.enc"], "0"*64)
        for names in (["a.enc", "b"], ["../a.enc"], [], ["/a.enc"]):
            with self.assertRaises(ValueError):
                read(names)

    def test_real_interrupt_exact_resume_then_reject_changed_runtime(self):
        files = {"first": b"unchanged", "archive/sealed": b"ciphertext"}
        with tempfile.TemporaryDirectory() as d, patch.object(recover, "inputs", return_value=(files, {}, {})), \
                patch.object(recover, "playlist_integrity", return_value={"parts": 22}), \
                patch.object(recover, "authenticate", side_effect=ValueError("test rejection")) as verify:
            temp = Path(d)
            stage = temp / "owner-drive-runtime"
            recover.recovery("stage", None, temp, {})
            before = stage.stat().st_ino
            with self.assertRaisesRegex(ValueError, "test rejection"):
                recover.recovery("resume", None, temp, {"V2_ARCHIVE_PASSPHRASE": "fixture"})
            self.assertFalse((temp / "direct-drive-recovery.json").exists())
            self.assertEqual(stage.stat().st_ino, before)
            (stage / "first").write_bytes(b"tampered")
            with self.assertRaises(ValueError):
                recover.recovery("resume", None, temp, {})
            verify.assert_called_once()
            self.assertFalse((temp / "direct-drive-recovery.json").exists())

    def test_workflow_allows_one_main_base_and_no_data_upload(self):
        filename = "package-a-source-receipts.yml"
        source = (recover.ROOT / ".github/workflows" / filename).read_text()
        self.assertEqual(audit_one(filename, source), [])
        jobs = yaml.load(source, Loader=yaml.BaseLoader)["jobs"]
        job = jobs["owner-drive-recovery"]
        self.assertEqual(job["permissions"], {"contents": "read", "id-token": "write"})
        self.assertRegex(job["if"], "github.event.before == '[a-f0-9]{40}'")
        self.assertIn("github.run_attempt == 1", job["if"])
        self.assertIn("github.actor == 'Madsc55'", job["if"])
        self.assertIn("github.triggering_actor == 'Madsc55'", job["if"])
        self.assertEqual([name for name, spec in jobs.items()
                          if "id-token" in spec.get("permissions", {})], ["owner-drive-recovery"])
        steps = job["steps"]
        auth = next(step for step in steps if step.get("id") == "drive-auth")
        self.assertEqual(auth["with"]["access_token_scopes"], "https://www.googleapis.com/auth/drive.readonly")
        self.assertEqual(auth["with"]["create_credentials_file"], "false")
        self.assertEqual(steps[-1]["with"]["path"], "$" + "{{ runner.temp }}/direct-drive-recovery.json")
        self.assertEqual(steps[-1]["if"], "success()")
        for step in steps:
            if "uses" in step:
                self.assertRegex(step["uses"], "@[0-9a-f]{40}$")
            self.assertFalse({"V2_DRIVE_READ_TOKEN", "V2_ARCHIVE_PASSPHRASE"} <= set(step.get("env", {})))
        for needle in ("drive.readonly", "direct-drive-recovery.json", "github.event.before", "github.run_attempt"):
            self.assertTrue(audit_one(filename, source.replace(needle, "changed", 1)))
