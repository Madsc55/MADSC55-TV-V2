import unittest
import tempfile
from pathlib import Path
from v2.package6_setup_security import exact_head_checks,recover_to_isolated_file,save_recovery
from v2.playlist_parts_manager import checksum

class FinalSetupEvidenceTests(unittest.TestCase):
    def test_latest_attempt_controls_acceptance(self):
        head="a"*40
        rows=[dict(name=n,head_sha=head,status="completed",conclusion="success",run_number=1,run_attempt=1,id=i) for i,n in enumerate(("Offline CI","V2 Main Production Security Gate","Package A source setup receipts"),1)]
        self.assertTrue(exact_head_checks(head,rows))
        self.assertFalse(exact_head_checks(head,rows+[dict(rows[0],run_attempt=2,conclusion="failure")]))
        with self.assertRaises(ValueError):
            exact_head_checks(head,rows+[dict(rows[0],conclusion="failure")])
        self.assertFalse(exact_head_checks("b"*40,rows))

    def test_recovery_receipt_and_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"setup-recovery.enc"
            dst=Path(tmp)/"setup-recovered.m3u8"
            raw=b"#EXTM3U\n"
            secret="fixture-only-secret-2026"
            receipt=save_recovery(raw,src,secret,checksum(raw))
            with self.assertRaises(ValueError):
                recover_to_isolated_file(src,dst,secret,dict(receipt,source_sha256="bad"))
            self.assertFalse(dst.exists())
            recover_to_isolated_file(src,dst,secret,receipt)
            self.assertEqual(dst.read_bytes(),raw)
            with self.assertRaises(FileExistsError):
                recover_to_isolated_file(src,dst,secret,receipt)
            self.assertEqual(dst.read_bytes(),raw)
