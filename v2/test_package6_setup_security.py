import unittest
import tempfile
from pathlib import Path
from v2.package6_setup_security import exact_head_checks, save_recovery, recover_to_isolated_file, review_setup, playlist_integrity, guarded_candidates
from v2.playlist_parts_manager import ROOT, checksum
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.test_block3_turkic_admission import candidate
import json

class PackageSixTests(unittest.TestCase):
    def test_exact_head_gate(self):
        head = "a"*40
        runs = [dict(name=n, head_sha=head, status="completed", conclusion="success")
                for n in ("Offline CI","V2 Main Production Security Gate")]
        self.assertTrue(exact_head_checks(head,runs))
        self.assertFalse(exact_head_checks("b"*40,runs))
        self.assertFalse(exact_head_checks(head,runs+[dict(runs[0],run_number=2,conclusion="failure")]))

    def test_protected_snapshot_integrity(self):
        result = playlist_integrity(ROOT)
        self.assertEqual(result["parts"],22)
        self.assertFalse(result["playlist_modified"])

    def test_recovery_isolated_no_overwrite(self):
        raw = b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/live\n"
        secret = "offline-recovery-secret"
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)/"setup-recovery.enc"
            dst = Path(tmp)/"setup-recovered.m3u8"
            receipt = save_recovery(raw,src,secret,checksum(raw))
            self.assertEqual(recover_to_isolated_file(src,dst,secret,receipt)["restored_sha256"],checksum(raw))
            self.assertEqual(dst.read_bytes(),raw)
            with self.assertRaises(FileExistsError):
                recover_to_isolated_file(src,dst,secret,receipt)
            with self.assertRaises(ValueError):
                recover_to_isolated_file(src,Path(tmp)/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8",secret,receipt)

    def test_candidate_archive_and_duplicate_guard(self):
        secret = "offline-candidate-secret"
        deleted = encrypt(b'{"schema":1,"entries":{}}',secret)
        dedup = encrypt(json.dumps({"schema":SCHEMA,"entries":{}}).encode(),secret)
        row = candidate()
        args = dict(deleted=deleted,dedup=dedup,secret=secret)
        self.assertEqual(guarded_candidates([row,row],[],**args),[row])
        self.assertEqual(guarded_candidates([row],[row["url"]],**args),[])
        self.assertEqual(guarded_candidates([dict(row,origin="US")],[],**args),[])
        with self.assertRaises(ValueError):
            guarded_candidates([row],[],**dict(args,deleted=None))

    def test_setup_lock(self):
        state = json.loads((ROOT/"v2/tasks/state.json").read_text())
        result = review_setup(state)
        self.assertFalse(result["section2_enabled"])
        self.assertFalse(result["production_accepted"])

if __name__ == "__main__":
    unittest.main()
