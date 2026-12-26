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


    def test_empty_destination_collision_never_replaced(self):
        from v2.production_payload_bundle import materialize_isolated_files
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"proposal"
            inode=[]
            def verify(staged):
                path.mkdir()
                inode.append(path.stat().st_ino)
                return {"fixture":(staged/"fixture").read_bytes()}
            with self.assertRaises(FileExistsError):
                materialize_isolated_files(path,{"fixture":b"new"},verify)
            self.assertEqual(path.stat().st_ino,inode[0])
            self.assertEqual(list(path.iterdir()),[])
            self.assertEqual(list(Path(temp).iterdir()),[path])

    def test_real_kill_restart_cleans_only_owned_stage(self):
        import multiprocessing
        import os
        import signal
        from v2.production_payload_bundle import materialize_isolated_files, _staging_identity
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            path=root/"proposal"
            files={"fixture":b"bounded regression bytes"}
            prefix,_=_staging_identity(path)
            unrelated=root/(prefix+"unrecognized")
            unrelated.mkdir(mode=0o700)
            (unrelated/"keep").write_bytes(b"do not delete")
            context=multiprocessing.get_context("fork")
            ready=context.Event()
            def verify(staged):
                result={"fixture":(staged/"fixture").read_bytes()}
                ready.set()
                signal.pause()
                return result
            p=context.Process(target=materialize_isolated_files,args=(path,files,verify))
            p.start()
            try:
                self.assertTrue(ready.wait(10))
                self.assertFalse(path.exists())
                os.kill(p.pid,signal.SIGKILL)
                p.join(5)
                self.assertEqual(p.exitcode,-signal.SIGKILL)
                self.assertEqual(len(list(root.glob(prefix+"*"))),2)
                materialize_isolated_files(path,files,
                    lambda staged:{"fixture":(staged/"fixture").read_bytes()})
                self.assertEqual((path/"fixture").read_bytes(),files["fixture"])
                self.assertEqual((unrelated/"keep").read_bytes(),b"do not delete")
                self.assertEqual(list(root.glob(prefix+"*")),[unrelated])
            finally:
                if p.is_alive():
                    p.kill()
                    p.join(5)

    def test_promotion_interruption_removes_reservation(self):
        from unittest.mock import patch
        raw,result,auth=self.fixture()
        files=build_payloads(raw,result,auth,expected_parts=22)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"proposal"
            with patch("v2.production_payload_bundle._promote_no_replace",side_effect=KeyboardInterrupt("promotion interrupted")):
                with self.assertRaises(KeyboardInterrupt):
                    materialize_bundle(path,files,checksum(raw),expected_parts=22)
            self.assertFalse(path.exists())
            self.assertEqual(list(Path(temp).iterdir()),[])
            materialize_bundle(path,files,checksum(raw),expected_parts=22)
            self.assertEqual(load_bundle(path,checksum(raw),expected_parts=22),files)

    def test_explicit_recovery_after_atomic_promotion_preserves_exact_target(self):
        import multiprocessing
        import os
        import signal
        from v2 import production_payload_bundle as bundle
        raw,result,auth=self.fixture()
        files=build_payloads(raw,result,auth,expected_parts=22)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"proposal"
            def child():
                original=bundle._promote_no_replace
                def after_rename(*args):
                    original(*args)
                    os.kill(os.getpid(),signal.SIGKILL)
                bundle._promote_no_replace=after_rename
                materialize_bundle(path,files,checksum(raw),expected_parts=22)
            p=multiprocessing.get_context("fork").Process(target=child)
            p.start()
            p.join(15)
            if p.is_alive():
                p.kill()
                p.join(5)
                self.fail("Child timeout")
            self.assertEqual(p.exitcode,-signal.SIGKILL)
            self.assertEqual(load_bundle(path,checksum(raw),expected_parts=22),files)
            inode=path.stat().st_ino
            with self.assertRaises(FileExistsError):
                materialize_bundle(path,files,checksum(raw),expected_parts=22)
            receipt=materialize_bundle(path,files,checksum(raw),expected_parts=22,resume_exact=True)
            self.assertEqual(receipt["status"],"EXACT_PROMOTED_PAYLOAD_RECONCILED")
            self.assertEqual(path.stat().st_ino,inode)
            self.assertEqual(list(Path(temp).iterdir()),[path])
            (path/"unexpected").mkdir()
            with self.assertRaises(ValueError):
                materialize_bundle(path,files,checksum(raw),expected_parts=22,resume_exact=True)
            self.assertTrue((path/"unexpected").is_dir())
            (path/"unexpected").rmdir()
            damaged=path/PLAYLIST
            damaged.write_bytes(result+b"corrupt")
            with self.assertRaises(ValueError):
                materialize_bundle(path,files,checksum(raw),expected_parts=22,resume_exact=True)
            self.assertEqual(damaged.read_bytes(),result+b"corrupt")
