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
                for n in ("Offline CI","V2 Main Production Security Gate","Package A source setup receipts")]
        self.assertTrue(exact_head_checks(head,runs))
        for missing in runs:
            self.assertFalse(exact_head_checks(head,[r for r in runs if r is not missing]))
        self.assertFalse(exact_head_checks("b"*40,runs))
        self.assertFalse(exact_head_checks(head,runs+[dict(runs[0],run_number=2,conclusion="failure")]))
        self.assertFalse(exact_head_checks(head,runs+[dict(runs[2],run_number=2,conclusion="failure")]))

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
        self.assertEqual(result["missing_evidence"],[i for i in range(1,63) if i not in (37,49,55)])
        self.assertEqual(result["inactive_ids"],[37,49,55])
        self.assertEqual(len(result["open_ids"]),59)
        state["owner_system_first_plan_20261208"]["items"][36]["status"]="pending"
        with self.assertRaises(ValueError):
            review_setup(state)
        self.assertFalse(result["closure_allowed"])

    def test_selected_media_dispatch_fail_closed(self):
        from unittest.mock import Mock
        from v2.shared_url_safe_probe import review_selected_media
        row=dict(candidate(),origin="TR",origin_review_verified=True,identity_evidence_verified=True,distribution_rights_verified=True)
        hls=Mock(return_value={"status":"fixture"})
        dash=Mock(return_value={"production_accepted":False})
        self.assertEqual(review_selected_media(row,set(),protocol="dash",review_hls=hls,review_dash=dash),{"production_accepted":False})
        hls.assert_not_called()
        dash.assert_called_once_with(row,set())
        with self.assertRaises(ValueError):
            review_selected_media(dict(row,distribution_rights_verified=False),set(),protocol="hls",review_hls=hls,review_dash=dash)
        hls.assert_not_called()

    def test_bundle_rejects_invalid_authorization_on_readback(self):
        from v2.production_payload_bundle import build_payloads,validate_bundle
        from v2.owner_physical_pr import AUTH
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n'
        result=raw.replace(b",One",b",Two")
        auth=dict(operation="rename",request="explicit fixture rename",channels=["One"],base_sha256=checksum(raw),result_sha256=checksum(result))
        files=build_payloads(raw,result,auth)
        files[AUTH]=json.dumps(dict(auth,operation="unknown")).encode()
        with self.assertRaises(ValueError):
            validate_bundle(files,checksum(raw))

    def test_individual_evidence_bytes_and_exact_head(self):
        from v2.package6_setup_security import verify_item_evidence
        state=json.loads((ROOT/"v2/tasks/state.json").read_text())
        head="a"*40
        runs=[dict(name=n,head_sha=head,status="completed",conclusion="success")
              for n in ("Offline CI","V2 Main Production Security Gate","Package A source setup receipts")]
        data=b"fixture evidence"
        evidence={"1":{"scope":"TECHNICAL_ACCEPTANCE","head_sha":head,"artifacts":[{"ref":"fixture","sha256":checksum(data)}]}}
        result=verify_item_evidence(state,evidence,read_artifact=lambda _:data,read_runs=lambda _:runs)
        self.assertEqual(result["verified_bytes_count"],1)
        self.assertFalse(result["technical_closure"])
        self.assertEqual(verify_item_evidence(state,evidence,read_artifact=lambda _:b"wrong",read_runs=lambda _:runs)["items"]["1"],"INVALID_EVIDENCE")


    def test_corrupt_recovery_receipt_never_creates_output(self):
        raw=b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/live\n"
        secret="offline-recovery-secret"
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"setup-recovery.enc"
            dst=Path(tmp)/"setup-recovered.m3u8"
            receipt=save_recovery(raw,src,secret,checksum(raw))
            for key in ("source_sha256","recovery_sha256"):
                with self.assertRaises(ValueError):
                    recover_to_isolated_file(src,dst,secret,dict(receipt,**{key:"0"*64}))
                self.assertFalse(dst.exists())

    def test_dash_decoder_uses_pipe_only_fixture(self):
        from unittest.mock import Mock
        from v2.safe_dash_review import decode_track
        for kind in ("video","audio"):
            runner=Mock(return_value=Mock(returncode=0,stderr=b""))
            decode_track(b"synthetic fixture",kind,runner=runner)
            cmd=runner.call_args.args[0]
            self.assertEqual(cmd[cmd.index("-protocol_whitelist")+1],"pipe")
            self.assertEqual(cmd[cmd.index("-i")+1],"pipe:0")
            self.assertEqual(runner.call_args.kwargs["input"],b"synthetic fixture")


    def test_exact_required_jobs_reject_stale_or_skipped_results(self):
        from v2.package6_setup_security import exact_head_job_checks
        head="a"*40
        runs=[dict(name=n,id=i,head_sha=head,status="completed",conclusion="success",run_attempt=2)
              for i,n in enumerate(("Offline CI","V2 Main Production Security Gate","Package A source setup receipts"),1)]
        names={1:"offline-tests",2:"Verify suspended publishers, no cron and immutable IBO",3:"offline-contract"}
        def jobs(i):
            return [dict(name=names[i],run_id=i,run_attempt=2,head_sha=head,status="completed",conclusion="success")]
        self.assertTrue(exact_head_job_checks(head,runs,jobs))
        for change in (dict(run_attempt=1),dict(head_sha="b"*40),dict(run_id=99),
                       dict(conclusion="skipped"),dict(conclusion="failure"),dict(status="in_progress")):
            self.assertFalse(exact_head_job_checks(head,runs,lambda i:[dict(jobs(i)[0],**change)]))
        self.assertFalse(exact_head_job_checks(head,runs,lambda i:[]))
        self.assertFalse(exact_head_job_checks(head,runs,lambda i:jobs(i)*2))
        self.assertFalse(exact_head_job_checks(head,runs,lambda i:[] if i==3 else jobs(i)))
        for change in (dict(conclusion="failure"),dict(status="in_progress")):
            self.assertFalse(exact_head_job_checks(
                head,runs,lambda i:[dict(jobs(i)[0],**change)] if i==3 else jobs(i)))

    def test_package4_three_ledgers_and_unsubstantiated_acceptance(self):
        from v2.package6_setup_security import reconcile_package4_ledgers
        state=json.loads((ROOT/"v2/tasks/state.json").read_text())
        continuation=(ROOT/"DEVAM_NOTU.md").read_text()
        order=(ROOT/"v2/tasks/REMAINING_EXECUTION_ORDER.md").read_text()
        report=reconcile_package4_ledgers(state,continuation,order)
        self.assertEqual(report["items"],25)
        self.assertEqual(report["inactive"],[49,55])
        self.assertFalse(report["production_accepted"])
        with self.assertRaises(ValueError):
            reconcile_package4_ledgers(state,continuation,"")
        row=state["package4_offline_reconciliation_20261210"]["items"]["52"]
        row["accepted"]=True
        with self.assertRaises(ValueError):
            reconcile_package4_ledgers(state,continuation,order)

if __name__ == "__main__":
    unittest.main()
