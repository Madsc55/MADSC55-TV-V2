import json
import tempfile
import unittest
from pathlib import Path
from v2.production_payload_bundle import build_payloads, validate_bundle, materialize_bundle, load_bundle
from v2.owner_physical_pr import PLAYLIST, PARTS, AUTH
from v2.playlist_parts_manager import checksum

class PublicationBundleTests(unittest.TestCase):
    def fixture(self):
        raw=b"#EXTM3U\n"+b"".join(f'#EXTINF:-1 group-title="GROUP {i}",OLD {i}\nhttps://example.invalid/{i}\n'.encode() for i in range(22))
        result=raw.replace(b",OLD 0\n",b",NEW 0\n")
        auth=dict(operation="rename",request="OWNER fixture exact rename",channels=["OLD 0"],base_sha256=checksum(raw),result_sha256=checksum(result))
        return raw,result,auth
    def test_exact_22_parts_and_readback(self):
        raw,result,auth=self.fixture()
        files=build_payloads(raw,result,auth,expected_parts=22)
        self.assertEqual(len(files),25)
        self.assertEqual(validate_bundle(files,checksum(raw),expected_parts=22),checksum(result))
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"proposal"
            materialize_bundle(path,files,checksum(raw),expected_parts=22)
            self.assertEqual(load_bundle(path,checksum(raw),expected_parts=22),files)
            with self.assertRaises(FileExistsError):
                materialize_bundle(path,files,checksum(raw))
    def test_tampering_and_stale_base_fail(self):
        raw,result,auth=self.fixture()
        files=build_payloads(raw,result,auth,expected_parts=22)
        for key in (PLAYLIST, AUTH, PARTS+"0001.m3u", PARTS+"manifest.json"):
            broken=dict(files)
            broken[key]+=b"CORRUPT"
            with self.assertRaises((ValueError,KeyError)):
                validate_bundle(broken,checksum(raw),expected_parts=22)
        with self.assertRaises(ValueError):
            validate_bundle(files,"0"*64)
        with self.assertRaises(ValueError):
            validate_bundle(dict(files,unexpected=b"x"),checksum(raw))
        with self.assertRaises(ValueError):
            validate_bundle(files,checksum(raw),expected_parts=21)
        with self.assertRaises(ValueError):
            build_payloads(raw,result,dict(auth,result_sha256="0"*64))


    def test_interruption_leaves_no_visible_partial_and_retry_works(self):
        from unittest.mock import patch
        from v2.secure_archive import atomic_write
        raw,result,auth=self.fixture()
        files=build_payloads(raw,result,auth,expected_parts=22)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"proposal"
            calls=[]
            def interrupted(name,data):
                calls.append(name)
                if len(calls)==2:
                    raise KeyboardInterrupt("fixture interruption")
                atomic_write(name,data)
            with patch("v2.production_payload_bundle.atomic_write",side_effect=interrupted):
                with self.assertRaises(KeyboardInterrupt):
                    materialize_bundle(path,files,checksum(raw),expected_parts=22)
            self.assertFalse(path.exists())
            self.assertEqual(list(Path(temp).iterdir()),[])
            materialize_bundle(path,files,checksum(raw),expected_parts=22)
            self.assertEqual(load_bundle(path,checksum(raw),expected_parts=22),files)

    def test_late_destination_collision_never_clobbers(self):
        from v2.production_payload_bundle import materialize_isolated_files
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"proposal"
            def verify(staged):
                self.assertFalse(path.exists())
                path.mkdir()
                (path/"keep").write_bytes(b"other writer")
                return {"fixture":(staged/"fixture").read_bytes()}
            with self.assertRaises(FileExistsError):
                materialize_isolated_files(path,{"fixture":b"new"},verify)
            self.assertEqual((path/"keep").read_bytes(),b"other writer")
            self.assertEqual(list(Path(temp).iterdir()),[path])


    def test_promotion_interruption_removes_reservation(self):
        from unittest.mock import patch
        raw,result,auth=self.fixture()
        files=build_payloads(raw,result,auth,expected_parts=22)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"proposal"
            with patch("os.replace",side_effect=KeyboardInterrupt("promotion interrupted")):
                with self.assertRaises(KeyboardInterrupt):
                    materialize_bundle(path,files,checksum(raw),expected_parts=22)
            self.assertFalse(path.exists())
            self.assertEqual(list(Path(temp).iterdir()),[])
            materialize_bundle(path,files,checksum(raw),expected_parts=22)
            self.assertEqual(load_bundle(path,checksum(raw),expected_parts=22),files)
