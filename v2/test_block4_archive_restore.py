import json
import unittest
from v2.block4_archive_restore import SCHEMAS,verify_bundle,restore_bundle
from v2.secure_archive import encrypt

class RestoreAcceptanceTests(unittest.TestCase):
    def test_three_independent_archives(self):
        keys={n:"fixture-"+n for n in SCHEMAS}
        blobs={n:encrypt(json.dumps({f:s,c:{}}).encode(),keys[n]) for n,(f,s,c) in SCHEMAS.items()}
        backup,hashes=verify_bundle(blobs,keys,"backup-fixture-key-2026")
        self.assertEqual(set(hashes),set(SCHEMAS))
        self.assertEqual(restore_bundle(backup,keys,"backup-fixture-key-2026"),blobs)
        with self.assertRaises(Exception): restore_bundle(backup,keys,"wrong")
        with self.assertRaises(Exception): restore_bundle(backup[:-1]+bytes([backup[-1]^1]),keys,"backup-fixture-key-2026")
        with self.assertRaises(ValueError): verify_bundle({},keys,"backup-fixture-key-2026")
