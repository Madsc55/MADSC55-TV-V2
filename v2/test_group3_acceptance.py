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
    def test_mixed_part_checkpoint_after_interrupted_write(self):
        first = b'#EXTINF:-1 group-title="A",A\nhttps://example.invalid/a\n'
        second = first.replace(b'"A"', b'"B"')
        part = first + second
        header = b"#EXTM3U\n"
        raw = header + part
        entry = dict(file="0000.m3u", group="A", groups=["A", "B"], records=2, sha256=sha(part))
        manifest = dict(header_hex=header.hex(), source_sha256=sha(raw), total_records=2, entries=[entry])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / entry["file"]
            (root / "manifest.json").write_text(json.dumps(manifest))
            path.write_bytes(first)
            with self.assertRaises(ValueError):
                verify(raw, root)
            path.write_bytes(part)
            self.assertEqual(verify(raw, root), sha(raw))
            entry["groups"].reverse()
            (root / "manifest.json").write_text(json.dumps(manifest))
            with self.assertRaises(ValueError):
                verify(raw, root)

    def test_locked_queue_conservation(self):
        rows=[{"channel_sha256":sha(str(i).encode()),"url_sha256":sha(f'https://example.org/{i}'.encode()),"live_retry_authorized":False} for i in range(685)]
        plan={"items":rows,"live_retry_authorized":False}
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER",Fixture\nhttps://example.org/0\n'
        report=reconcile(raw,plan)
        self.assertEqual(report["unique"],1)
        self.assertEqual(report["missing"],684)
        self.assertFalse(report["live_retry_authorized"])
        with self.assertRaises(ValueError): reconcile(raw,dict(plan,items=rows[:-1]))


    def test_exact_url_alternatives_and_incomplete_records_keep_locks(self):
        urls = [f"https://fixture.invalid/{i}".encode() for i in range(685)]
        plan = {"live_retry_authorized": False, "items": [
            {"channel_sha256": sha(str(i).encode()), "url_sha256": sha(url),
             "live_retry_authorized": False} for i, url in enumerate(urls)
        ]}
        record = b'#EXTINF:-1 group-title="YEDEKLER",Fixture\r\n'
        raw = (b"#EXTM3U\r\n" + record + b"  " + urls[0] + b" \r\n" +
               record.replace(b"YEDEKLER", b"HABER") + urls[0] + b"\r\n" +
               record + urls[1] + b"\r\n" +
               record + urls[2] + b"\r\nhttps://fixture.invalid/ambiguous\r\n")
        report = reconcile(raw, plan)
        self.assertEqual((report["unique"], report["multiple"], report["missing"]), (1, 1, 683))
        self.assertEqual(report["playlist_sha256"], sha(raw))
        self.assertFalse(report["live_retry_authorized"])
        self.assertFalse(report["playlist_modified"])

    def test_historical_plan_hash_mismatch_never_reconciles(self):
        from unittest.mock import patch
        from v2.group3_locked_reconcile import reconcile_artifact
        with patch("v2.group3_locked_reconcile.reconcile") as compare:
            with self.assertRaisesRegex(ValueError, "Historical artifact digest mismatch"):
                reconcile_artifact(b"fixture", b"unrelated ZIP")
            compare.assert_not_called()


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
