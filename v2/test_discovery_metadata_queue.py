import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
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
    def test_invalid_pending_queue_cannot_be_published(self):
        rows = queue_candidates(
            ["https://example.com:99999/bad", "https://example.com/good"], [], {}, {},
        )
        self.assertEqual(len(rows), 1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "queue.enc"
            secret = "fixture-only-long-passphrase"
            with self.assertRaisesRegex(ValueError, "Duplicate queue identity"):
                write_queue(path, rows * 2, secret)
            bad = "https://example.com/bad address"
            with self.assertRaisesRegex(ValueError, "Invalid pending record"):
                write_queue(path, [{"url": bad, "url_sha256": sha(bad), "status": "AV_UNVERIFIED"}], secret)
            self.assertFalse(path.exists())

    def test_write_stops_consuming_at_row_limit(self):
        consumed = []
        def rows():
            for i in range(10):
                consumed.append(i)
                address = f"https://example.com/{i}"
                yield {"url": address, "url_sha256": sha(address), "status": "AV_UNVERIFIED"}

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "queue.enc"
            with patch("v2.discovery_metadata_queue.MAX_QUEUE_ROWS", 2):
                with self.assertRaisesRegex(ValueError, "Queue row limit"):
                    write_queue(path, rows(), "fixture-only-long-passphrase")
            self.assertEqual(consumed, [0, 1, 2])
            self.assertFalse(path.exists())

    def test_oversize_transport_is_rejected_before_zip_decode(self):
        from v2.discovery_metadata_queue import restore_queue_file
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "queue.zip"
            archive.write_bytes(b"x" * 17)
            destination = root / "restored.enc"
            with patch("v2.discovery_metadata_queue.MAX_QUEUE_ZIP_BYTES", 16), patch(
                    "v2.discovery_metadata_queue.restore_queue_zip") as decode:
                with self.assertRaisesRegex(ValueError, "exceeds maximum size"):
                    restore_queue_file(archive, "a" * 64, destination, "fixture-only-long-passphrase")
                decode.assert_not_called()
            self.assertFalse(destination.exists())

    def test_metadata_requires_three_real_rounds(self):
        key=sha("https://example.com/a")
        rounds=[{"started":i*180,"finished":i*180+60,"healthy_60s":True,"evidence":[{"full_sample":True,"video":True,"audio":True}]} for i in range(3)]
        row={"url_sha256":key,"classification":"AV_60S_VERIFIED","rounds":rounds}
        self.assertEqual(positive_av([row]),{key})
        self.assertEqual(positive_av([{**row,"rounds":rounds[:2]}]),set())
        rounds[1]["evidence"][0]["audio"]=False
        self.assertEqual(positive_av([row]),set())

    def test_independent_zip_restore_and_tamper(self):
        import hashlib
        import io
        from zipfile import ZipFile
        from v2.discovery_metadata_queue import restore_queue_zip
        secret="fixture-only-long-passphrase"
        rows=queue_candidates(["https://example.com/fixture"],[],{}, {})
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            source=root/"source.enc"
            write_queue(source,rows,secret)
            buf=io.BytesIO()
            with ZipFile(buf,"w") as archive:
                archive.writestr("discovery-queue.enc",source.read_bytes())
            blob=buf.getvalue()
            digest=hashlib.sha256(blob).hexdigest()
            destination=root/"independent.enc"
            self.assertEqual(restore_queue_zip(blob,digest,destination,secret),1)
            self.assertEqual(source.read_bytes(),destination.read_bytes())
            self.assertEqual(read_queue(destination,secret),rows)
            with self.assertRaises(ValueError):
                restore_queue_zip(blob+b"x",digest,root/"bad.enc",secret)
            self.assertFalse((root/"bad.enc").exists())

    def test_duplicate_queue_fields_are_rejected_on_disk_and_in_restore(self):
        import hashlib
        import io
        from zipfile import ZipFile
        from v2.discovery_metadata_queue import restore_queue_zip
        from v2.secure_archive import encrypt

        secret = "fixture-only-long-passphrase"
        cipher = encrypt(b'{"schema":1,"pending":[{}],"pending":[]}', secret)
        buffer = io.BytesIO()
        with ZipFile(buffer, "w") as archive:
            archive.writestr("discovery-queue.enc", cipher)
        blob = buffer.getvalue()
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.enc"
            source.write_bytes(cipher)
            destination = Path(directory) / "restored.enc"
            with self.assertRaisesRegex(ValueError, "Duplicate queue JSON key"):
                read_queue(source, secret)
            with self.assertRaisesRegex(ValueError, "Duplicate queue JSON key"):
                restore_queue_zip(blob, hashlib.sha256(blob).hexdigest(), destination, secret)
            self.assertFalse(destination.exists())

    def test_parser_preserves_one_invalid_record(self):
        from v2.stage1_metadata_refresh import playlist_rows
        from v2.playlist_parts_manager import split_records
        import hashlib
        raw=(b'#EXTM3U\n#EXTINF:-1 group-title="Test",Valid\nhttps://example.com/a\n'
             b'#EXTINF:-1 group-title="Test" tvg-id="a" tvg-id="b",Ambiguous\nhttps://example.com/b\n'
             b'#EXTINF:-1 group-title="Test",Valid2\nhttps://example.com/c\n')
        rows=playlist_rows(raw)
        self.assertEqual(len(rows),3)
        self.assertEqual([r["position"] for r in rows if r.get("invalid")],[2])
        self.assertEqual(rows[1]["record_sha256"],hashlib.sha256(split_records(raw)[1][1]).hexdigest())
        header,blocks=split_records(raw)
        self.assertEqual(header+b"".join(blocks),raw)

    def test_prior_artifact_selection(self):
        from v2.discovery_metadata_queue import select_previous_artifact
        base={"event":"push","head_branch":"main","status":"completed","actor":{"login":"Madsc55"}}
        runs=[dict(base,id=1),dict(base,id=2,status="in_progress"),dict(base,id=3,head_branch="other")]
        item={"name":"encrypted-discovery-queue","digest":"sha256:"+"a"*64,"expired":False}
        self.assertEqual(select_previous_artifact(runs,4,lambda _: [item]),item)
        with self.assertRaises(ValueError):
            select_previous_artifact(runs,4,lambda _: [dict(item,expired=True)])

        with self.assertRaisesRegex(ValueError, "Previous queue unavailable"):
            select_previous_artifact(runs, 4, lambda _: [dict(item, digest="sha256:incomplete")])
