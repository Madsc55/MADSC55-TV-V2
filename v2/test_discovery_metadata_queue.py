import tempfile
import unittest
from pathlib import Path
from v2.discovery_metadata_queue import queue_candidates, positive_av, sha, write_queue, read_queue

class DiscoveryQueueTests(unittest.TestCase):
    def test_all_history_and_replay(self):
        a,b,c,d,e = ["https://example.com/"+x for x in "abcde"]
        rows=queue_candidates([a,b,c,d,d], [a], {b:{}}, {sha(c):{}}, [{"url":e,"url_sha256":sha(e),"status":"AV_UNVERIFIED"}])
        self.assertEqual({r["url"] for r in rows},{d,e})
        self.assertTrue(all(r["status"]=="AV_UNVERIFIED" for r in rows))
        self.assertEqual(queue_candidates([d], [a], {b:{}}, {sha(c):{}}, rows),rows)
        self.assertEqual(len(queue_candidates([], [d], {}, {}, rows)),1)
    def test_encrypted_roundtrip(self):
        rows=queue_candidates(["https://example.com/private"],[],{}, {})
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"queue.enc"
            secret="fixture-only-long-passphrase"
            write_queue(p,rows,secret)
            self.assertNotIn(b"example.com",p.read_bytes())
            self.assertEqual(read_queue(p,secret),rows)
            with self.assertRaises(FileExistsError):
                write_queue(p,[],secret)
    def test_metadata_requires_three_real_rounds(self):
        key=sha("https://example.com/a")
        rounds=[{"started":i*180,"finished":i*180+60,"healthy_60s":True,"evidence":[{"full_sample":True,"video":True,"audio":True}]} for i in range(3)]
        row={"url_sha256":key,"classification":"AV_60S_VERIFIED","rounds":rounds}
        self.assertEqual(positive_av([row]),{key})
        self.assertEqual(positive_av([{**row,"rounds":rounds[:2]}]),set())
        rounds[1]["evidence"][0]["audio"]=False
        self.assertEqual(positive_av([row]),set())
