import tempfile
import json
import unittest
from pathlib import Path
from v2.current_playlist_checkpoint import verify,sha
from v2.group3_locked_reconcile import reconcile

class Group3Tests(unittest.TestCase):
    def test_checkpoint_exact_bytes_and_no_write(self):
        record=b'#EXTINF:-1 group-title="YEDEKLER",Fixture\nhttps://example.org/a\n'
        raw=b'#EXTM3U\n'+record
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'0000.m3u').write_bytes(record)
            (p/'manifest.json').write_text(json.dumps({"header_hex":b'#EXTM3U\n'.hex(),"total_records":1,"entries":[{"file":"0000.m3u","group":"YEDEKLER","records":1,"sha256":sha(record)}]}))
            self.assertEqual(verify(raw,p),sha(raw))
            with self.assertRaises(ValueError): verify(raw+b'\n',p)
            self.assertEqual((p/'0000.m3u').read_bytes(),record)
    def test_locked_queue_conservation(self):
        rows=[{"channel_sha256":sha(str(i).encode()),"url_sha256":sha(f'https://example.org/{i}'.encode()),"live_retry_authorized":False} for i in range(685)]
        plan={"items":rows,"live_retry_authorized":False}
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER",Fixture\nhttps://example.org/0\n'
        report=reconcile(raw,plan)
        self.assertEqual(report["unique"],1)
        self.assertEqual(report["missing"],684)
        self.assertFalse(report["live_retry_authorized"])
        with self.assertRaises(ValueError): reconcile(raw,dict(plan,items=rows[:-1]))


    def test_final_four_requires_authorization_and_revision(self):
        from v2.final_four_integrations import prepare
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A",Fixture\nhttps://example.org/a\n'
        with self.assertRaises(ValueError):
            prepare(raw,[],sha(raw),b"invalid")
        with self.assertRaises(ValueError):
            prepare(raw,[],"0"*64,b"invalid",authorized=True)
        with self.assertRaises(ValueError):
            prepare(raw,[],sha(raw),b"invalid",authorized=True)

    def test_final_four_verified_metadata_proposal_preserves_records(self):
        from unittest.mock import patch
        from v2.final_four_integrations import prepare
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A" tvg-id="",Fixture\nhttps://example.org/a\n'
        operation={"position":1,"fields":{"tvg-id":{"old":"","new":"Fixture.tr"}}}
        with patch("v2.final_four_integrations.reconcile_artifact",return_value={"locked":685}), patch("v2.final_four_integrations.metadata_patch",return_value={"operations":[operation]}):
            result=prepare(raw,[],sha(raw),b"fixture",authorized=True)
            self.assertEqual(result["playlist"],raw.replace(b'tvg-id=""',b'tvg-id="Fixture.tr"'))
            self.assertEqual(result["locked_reconciliation"]["locked"],685)
            self.assertFalse(result["published"])
            self.assertEqual(result["manifest"]["total_records"],1)
            protected=raw.replace(b'group-title="A"',b'group-title="YABANCI AR\xc5\x9e\xc4\xb0V\xc4\xb0"')
            with self.assertRaises(ValueError):
                prepare(protected,[],sha(protected),b"fixture",authorized=True)

    def test_final_four_connector_requires_bound_revision(self):
        from v2.final_four_integrations import open_review
        from unittest.mock import Mock
        connector=Mock()
        proposal={"base_sha256":"a","result_sha256":"b"}
        with self.assertRaises(ValueError):
            open_review(connector,proposal,"c")
        connector.open_metadata_proposal.assert_not_called()
        connector.open_metadata_proposal.return_value={"base":"main","number":1,"head_sha":"head"}
        self.assertEqual(open_review(connector,proposal,"a")["status"],"PR_OPEN")


    def test_safe_closeout_preserves_unknown_and_encrypts_missing(self):
        from unittest.mock import patch
        from v2.final_safe_closeout import closeout
        from v2.secure_archive import decrypt
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="HABER" tvg-id="",Fixture\nhttps://example.org/a\n'
        block=raw.split(b"\n",1)[1]
        url=sha(b"https://example.org/a")
        rows=[{"channel_sha256":sha(str(i).encode()),"url_sha256":url if i==0 else sha(str(i).encode()),"live_retry_authorized":False} for i in range(685)]
        plan={"items":rows,"live_retry_authorized":False,"plan_sha256":"a"*64}
        candidates={"playlist_sha256":sha(raw),"candidates":[{"position":1,"record_sha256":sha(block),"url_sha256":url}]}
        proposals={"playlist_sha256":sha(raw),"proposals":[]}
        secret="fixture-only-secret-123"
        with patch("v2.final_safe_closeout.load_pinned_plan",return_value=plan):
            report,sealed=closeout(raw,candidates,proposals,b"fixture",secret)
            self.assertEqual(report["epg_preserved"][0]["status"],"EPG_YOK_KORUNDU")
            self.assertEqual(report["missing_reference_count"],684)
            self.assertFalse(report["playlist_modified"])
            self.assertFalse(report["production_accepted"])
            self.assertEqual(json.loads(decrypt(sealed,secret))["archive_namespace"],"DELETED_BROKEN_ARCHIVE")
            with self.assertRaises(ValueError):
                closeout(raw,dict(candidates,playlist_sha256="bad"),proposals,b"fixture",secret)

    def test_full_review_connector_gate_sequence(self):
        from unittest.mock import Mock
        from v2.final_four_integrations import open_review,finish_review
        c=Mock()
        head="a"*40
        c.open_metadata_proposal.return_value={"base":"main","number":1,"head_sha":head}
        c.get_pr.return_value={"number":1,"base":"main","head_sha":head,"state":"open","draft":False,"mergeable":True}
        c.get_runs.return_value=[{"name":n,"head_sha":head,"status":"completed","conclusion":"success"} for n in ("Offline CI","V2 Main Production Security Gate")]
        p=open_review(c,{"base_sha256":"a","result_sha256":"b"},"a")
        c.get_runs.return_value[1]["conclusion"]="failure"
        self.assertEqual(finish_review(c,p["number"],p["head_sha"])["status"],"WAITING_FOR_GATES")
        c.merge.assert_not_called()
        c.get_runs.return_value[1]["conclusion"]="success"
        c.merge.return_value={"merged":True,"sha":"b"*40}
        self.assertEqual(finish_review(c,p["number"],p["head_sha"])["status"],"MERGED")
        c.merge.assert_called_once_with(1,head)
