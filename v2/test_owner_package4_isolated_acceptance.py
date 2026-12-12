"""OWNER package 4: populated synthetic archives only; no production acceptance."""
import base64
import json
import secrets
import tempfile
import unittest
from pathlib import Path
from cryptography.fernet import Fernet
from v2.secure_archive import encrypt, decrypt
from v2.package5_archive_ibo import (
    digest, restore_independent, reconcile_decisions, verify_archive,
)
from v2.block2_archive_proposal import exclusion_index
from v2.block2_dedup_transaction import dead_exclusions
from v2.dedup_archive import SCHEMA
from v2.shared_url_identity import url_hashes
from v2.turk_authorized_vault import Vault


class Package4IsolatedAcceptance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.secret = secrets.token_hex(32)

    def archive(self, kind, schema, reason):
        url = "https://EXAMPLE.invalid:443/" + kind
        record = ('#EXTINF:-1 group-title="FIXTURE",TEST\r\n' + url + '\r\n').encode()
        entry = dict(record_b64=base64.b64encode(record).decode(),
                     record_sha256=digest(record), url_sha256=digest(url.encode()),
                     reason=reason)
        plain = json.dumps(dict(schema=schema, entries={"fixture:1": entry}),
                           sort_keys=True).encode()
        blob = encrypt(plain, self.secret)
        producer = self.root / (kind + ".source")
        producer.write_bytes(blob)
        copy = self.root / (kind + ".backup")
        copy.write_bytes(producer.read_bytes())
        pinned = digest(producer.read_bytes())
        producer.unlink()
        target = self.root / (kind + ".enc")
        receipt = restore_independent(kind, copy.read_bytes(), target, pinned, self.secret)
        self.assertTrue(receipt["isolated_restore_verified"])
        self.assertFalse(receipt["external_storage_verified"])
        self.assertEqual(receipt["entries"], 1)
        self.assertEqual(receipt["plain_sha256"], digest(plain))
        self.assertEqual(target.read_bytes(), blob)
        recovered = json.loads(decrypt(target.read_bytes(), self.secret))
        self.assertEqual(base64.b64decode(recovered["entries"]["fixture:1"]["record_b64"]), record)
        return target.read_bytes(), url, plain

    def test_41_deleted_broken_restore_without_producer(self):
        self.archive("DELETED_BROKEN_ARCHIVE", 1, "OWNER_DELETED")

    def test_42_dedup_restore_without_producer(self):
        self.archive("DEDUP_ARCHIVE", SCHEMA, "EXACT_DUPLICATE")

    def test_43_private_vault_history_restore_without_producer(self):
        key = Fernet.generate_key()
        source = self.root / "producer.enc"
        backup = self.root / "backup.enc"
        vault = Vault(source, key)
        for decision in ("approved", "reviewed"):
            vault.add("fixture", "https://example.invalid/live", "synthetic", True, True, decision)
        expected = vault.read()
        pinned = vault.backup(backup)
        source.unlink()
        target = Vault(self.root / "restored.enc", key)
        target.restore(backup, pinned)
        self.assertEqual(target.read(), expected)
        self.assertEqual(len(target.read()["entries"]["fixture"]["history"]), 2)
        self.assertEqual(target.path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(digest(backup.read_bytes()), pinned)

    def test_44_decision_memory_restart_and_replay(self):
        url = "https://EXAMPLE.invalid:443/live"
        old = digest(url.encode())
        unrelated = digest(b"unrelated")
        canonical = digest(b"https://example.invalid/live")
        initial = encrypt(json.dumps({"schema": "MADSC55-COMMON-DECISIONS-1",
                                       "decisions": {old: "REJECT", unrelated: "REJECT"}}).encode(), self.secret)
        rows = [{"url_sha256": old}]
        current = [{"url": url}]
        report, updated = reconcile_decisions(rows, current, initial, self.secret)
        self.assertTrue(report["complete"])
        path = self.root / "decisions.enc"
        path.write_bytes(updated)
        _, replay = reconcile_decisions(rows, current, path.read_bytes(), self.secret)
        expected = {old: "REJECT", unrelated: "REJECT", canonical: "REJECT"}
        self.assertEqual(json.loads(decrypt(replay, self.secret))["decisions"], expected)

    def test_45_authenticated_but_corrupt_record_rejected(self):
        kind = "DELETED_BROKEN_ARCHIVE"
        blob, _, plain = self.archive(kind, 1, "OWNER_DELETED")
        self.assertEqual(verify_archive(kind, blob, digest(blob), self.secret)["plain_sha256"], digest(plain))
        doc = json.loads(plain)
        doc["entries"]["fixture:1"]["record_sha256"] = "0" * 64
        corrupt = encrypt(json.dumps(doc).encode(), self.secret)
        with self.assertRaises(ValueError):
            verify_archive(kind, corrupt, digest(corrupt), self.secret)

    def test_46_populated_archive_exclusions_keep_distinct_query(self):
        deleted, url1, _ = self.archive("DELETED_BROKEN_ARCHIVE", 1, "OWNER_DELETED")
        dedup, url2, _ = self.archive("DEDUP_ARCHIVE", SCHEMA, "EXACT_DUPLICATE")
        blocked = exclusion_index(deleted, self.secret, all_records=True)
        blocked |= dead_exclusions(dedup, self.secret, all_records=True)
        for url in (url1, url2):
            self.assertTrue(url_hashes(url) <= blocked)
            self.assertTrue(url_hashes(url.replace("EXAMPLE.invalid:443", "example.invalid")) <= blocked)
            self.assertFalse(url_hashes(url + "?variant=2") & blocked)
