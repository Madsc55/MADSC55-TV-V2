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

    def test_independent_inventory_guard(self):
        from v2.package6_setup_security import guarded_inventory_candidates
        secret="offline-candidate-secret"
        args=dict(deleted=encrypt(b'{"schema":1,"entries":{}}',secret),dedup=encrypt(json.dumps({"schema":SCHEMA,"entries":{}}).encode(),secret),secret=secret)
        row=candidate()
        raw=b'#EXTM3U\n#EXTINF:-1,Other\nhttps://example.invalid/other\n'
        backup=('#EXTM3U\n#EXTINF:-1,Existing\n'+row["url"]+'\n').encode()
        self.assertEqual(guarded_inventory_candidates([row],raw,backup,**args),[])
        with self.assertRaises(ValueError):
            guarded_inventory_candidates([row],raw,None,**args)

    def test_normalized_owner_scope_blocks_before_dns(self):
        from unittest.mock import patch
        from v2.shared_url_safe_probe import owner_iptv_scope,vetted_target,SafeFetchError
        from v2.shared_url_identity import url_hashes
        url="https://example.invalid/live"
        with owner_iptv_scope(url,url_hashes(url),{url}),patch("v2.shared_url_safe_probe.socket.getaddrinfo") as dns:
            with self.assertRaises(SafeFetchError):
                vetted_target("https://EXAMPLE.invalid:443/live")
            dns.assert_not_called()

    def test_unreviewed_dash_stops_before_read(self):
        from unittest.mock import Mock
        from v2.safe_dash_review import review_selected_dash
        read=Mock()
        with self.assertRaises(ValueError):
            review_selected_dash({"url":"https://example.invalid/live.mpd"},set(),read=read)
        read.assert_not_called()

    def test_missing_closure_evidence(self):
        from v2.package6_setup_security import review_closure_evidence
        state=json.loads((ROOT/"v2/tasks/state.json").read_text())
        result=review_closure_evidence(state,{})
        self.assertEqual(result["missing_evidence"],list(range(1,63)))
        self.assertFalse(result["closure_allowed"])

if __name__ == "__main__":
    unittest.main()
