"""Offline V2 fixtures and read-only canonical revision checks."""
import base64
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from v2.playlist_parts_manager import PLAYLIST,PARTS,verified_parts,checksum
from v2.v2_setup_reconciliation import collision_plan,connector_contract_inventory,isolated_pair_receipt
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.ibo_package_acceptance import package,verify_package
from v2.test_ibo_package_acceptance import fixture

class V2SetupTests(unittest.TestCase):
    def test_canonical_collision_plan_read_only(self):
        raw=PLAYLIST.read_bytes()
        reconstructed,manifest=verified_parts(PARTS)
        self.assertEqual(raw,reconstructed)
        self.assertEqual(manifest["total_records"],18435)
        self.assertEqual(len(manifest["entries"]),22)
        plan=collision_plan(raw,checksum(raw))
        self.assertEqual(plan["records"],18435)
        self.assertEqual(plan["groups"],len(plan["collisions"]))
        ids=[r["proposed_tvg_id"] for g in plan["collisions"] for r in g["occurrences"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertFalse(plan["publication_authorized"])
        self.assertEqual(PLAYLIST.read_bytes(),raw)

    def test_collision_fixture_is_stable_and_bound(self):
        raw=b'#EXTM3U\n#EXTINF:-1 tvg-id="a" group-title="HABER",A\nhttps://example.invalid/a\n#EXTINF:-1 tvg-id="A" group-title="YEDEKLER",A\nhttps://example.invalid/b\n'
        first=collision_plan(raw,checksum(raw),expected_count=2,expected_groups=1)
        self.assertTrue(first["group_count_matches"])
        self.assertEqual(first,collision_plan(raw,checksum(raw),expected_count=2,expected_groups=1))
        with self.assertRaises(ValueError):
            collision_plan(raw,"0"*64,expected_count=2)

    def test_packages_exact_readback_and_tamper(self):
        text,evidence=fixture(2500)
        for size in (1000,2000,2500):
            with self.subTest(size=size):
                output,manifest=package(text,size,evidence)
                self.assertEqual(manifest["records"],size)
                self.assertEqual(verify_package(text,size,evidence,output.encode(),manifest)["status"],"OFFLINE_PACKAGE_EXACT_MATCH")
                with self.assertRaises(ValueError):
                    verify_package(text,size,evidence,output.encode()+b"tamper",manifest)

    def test_all_registered_source_boundaries_without_network(self):
        with patch("socket.create_connection",side_effect=AssertionError("network forbidden")):
            result=connector_contract_inventory()
        self.assertEqual({r["item"] for r in result.values()},set(range(13,28)))
        self.assertTrue(all(r["rejected_unapproved_origin"] and not r["live_verified"] for r in result.values()))

    def test_nonempty_archive_pair_lossless_isolated_restore(self):
        secret="offline-v2-fixture-passphrase"
        record=b'#EXTINF:-1 group-title="YEDEKLER",Fixture\nhttps://example.invalid/a\n'
        entry=dict(record_b64=base64.b64encode(record).decode(),record_sha256=checksum(record),
                   url_sha256=checksum(b"https://example.invalid/a"),reason="OWNER_DELETED")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            sources,copies,expected={},{},{}
            for kind,schema in (("DELETED_BROKEN_ARCHIVE",1),("DEDUP_ARCHIVE",SCHEMA)):
                blob=encrypt(json.dumps(dict(schema=schema,entries={"fixture":entry})).encode(),secret)
                sources[kind]=root/(kind+".source")
                copies[kind]=root/(kind+".copy")
                sources[kind].write_bytes(blob)
                copies[kind].write_bytes(blob)
                expected[kind]=checksum(blob)
            receipt=isolated_pair_receipt(sources,copies,expected,root/"isolated",secret)
            self.assertTrue(receipt["plaintext_exact"])
            self.assertTrue(receipt["source_bytes_unchanged"])
            self.assertFalse(receipt["external_storage_verified"])
