import tempfile
import unittest
from pathlib import Path
from v2.repair_solution_b import execute
from v2.playlist_parts_manager import checksum

class RepairBatchTests(unittest.TestCase):
    def setUp(self):
        self.env=dict(GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",GITHUB_TRIGGERING_ACTOR="Madsc55",GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_REF="refs/heads/main")
        self.state={"owner_system_first_plan_20261208":dict(existing_turkish_repair_enabled=True,repair_publication_enabled=False,channel_search_enabled=False,channel_transfer_enabled=False,section2_enabled=False,scheduler_enabled=False)}
        self.record=b'#EXTINF:-1 tvg-country="TR" group-title="HABER",TEST TV\nhttps://example.invalid/a\n'
        self.raw=b"#EXTM3U\n"+self.record*2
    def request(self):
        return dict(playlist_sha256=checksum(self.raw),operations=[dict(operation="dedup",position=2,keep_position=1,record_sha256=checksum(self.record),evidence=dict(playlist_sha256=checksum(self.raw),record_sha256=checksum(self.record),multiprogram=False,origin="TR",identity_verified=True,decoded_video=True,decoded_audio=True))])
    def run_batch(self,req,folder):
        return execute(self.raw,self.state,self.env,req,blocked=set(),authenticate=lambda x:True,logo_registry=b'{"version":1,"records":{}}',read_logo=lambda *a:None,staging=folder)
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            result=self.run_batch(self.request(),folder)
            self.assertEqual((Path(folder)/"before.m3u").read_bytes(),self.raw)
            self.assertEqual((Path(folder)/"candidate.m3u").read_bytes(),b"#EXTM3U\n"+self.record)
            self.assertFalse(result["publication_authorized"])
    def test_mpts_and_stale(self):
        for field,value in (("multiprogram",True),("record_sha256","0"*64)):
            req=self.request()
            req["operations"][0]["evidence"][field]=value
            with tempfile.TemporaryDirectory() as folder:
                with self.assertRaises(ValueError):
                    self.run_batch(req,folder)
                self.assertFalse(list(Path(folder).iterdir()))
