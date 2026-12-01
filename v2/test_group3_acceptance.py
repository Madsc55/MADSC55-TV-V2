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
