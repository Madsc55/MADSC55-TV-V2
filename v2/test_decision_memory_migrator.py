"""Synthetic authenticated inputs only; no production archives or network."""
import hashlib
import json
import unittest

from v2.decision_memory_migrator import migrate
from v2.package3_common_engine import decode_decisions
from v2.scan_checkpoint import SCHEMA
from v2.secure_archive import encrypt, decrypt

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

SECRET="fixture-only-decision-migration"
A="https://EXAMPLE.invalid:443/channel?token=one#old"
B="https://example.invalid/channel?token=one#new"
CANONICAL="https://example.invalid/channel?token=one"
OTHER="https://example.invalid/channel?token=two"
FAILED="https://example.invalid/failed"
UNRELATED="https://example.invalid/explicit-unrelated"
POSITIVE=dict(decoded_av_verified=True,decode_status="DECODED_AV",
              verified_quality={"av_verified":True})

def make_row(url,result=None):
    return dict(url=url,url_sha256=sha(url.encode()),result=result,
                diagnostics={},checked_at=1,recovery_attempts=0)

def inputs(rows, rejects):
    checkpoint=encrypt(json.dumps(dict(schema=SCHEMA,worldwide=True,rows=rows)).encode(),SECRET)
    observations=encrypt(b"synthetic historical observation bytes",SECRET)
    decisions=encrypt(json.dumps(dict(schema="MADSC55-COMMON-DECISIONS-1",
        decisions={sha(u.encode()):"REJECT" for u in rejects})).encode(),SECRET)
    receipt=dict(checkpoint_sha256=sha(checkpoint),observations_sha256=sha(observations),
                 restored_rows=len(rows),prior_positive_rows_preserved=sum(r.get("result") is not None for r in rows))
    return checkpoint,decisions,observations,receipt

def apply(bundle):
    checkpoint,decisions,observations,receipt=bundle
    return migrate(checkpoint,decisions,observations,SECRET,receipt=receipt,decision_sha256=sha(decisions))

class DecisionMemoryMigrationTests(unittest.TestCase):
    def test_exact_rejection_alias_closure_and_order_independence(self):
        rows=[make_row(A),make_row(B,POSITIVE),make_row(OTHER),make_row(FAILED)]
        expected={sha(u.encode()):"REJECT" for u in (A,B,CANONICAL,UNRELATED)}
        for order in (rows,list(reversed(rows))):
            bundle=inputs(order,[A,UNRELATED])
            encrypted,report=apply(bundle)
            self.assertEqual(decode_decisions(encrypted,SECRET),expected)
            self.assertEqual(report["normalized_rejections_added"],2)
            self.assertEqual(report["historical_positive_rows"],1)
            self.assertEqual(report["historical_rows"],4)
            self.assertFalse(report["publication_authorized"])
            self.assertFalse(report["production_accepted"])
            replay=apply((bundle[0],encrypted,bundle[2],bundle[3]))
            self.assertEqual(decrypt(encrypted,SECRET),decrypt(replay[0],SECRET))
            self.assertEqual(replay[1]["normalized_rejections_added"],0)
    def test_failed_or_positive_observations_do_not_create_rejections(self):
        encrypted,report=apply(inputs([make_row(A),make_row(B,POSITIVE),make_row(FAILED)],[UNRELATED]))
        self.assertEqual(decode_decisions(encrypted,SECRET),{sha(UNRELATED.encode()):"REJECT"})
        self.assertEqual(report["normalized_rejections_added"],0)
    def test_historical_scale_without_real_private_history(self):
        rows, rejected, expected = [], [], set()
        for i in range(14422):
            canonical=f"https://example.invalid/{i}?token=fixture"
            a=f"https://EXAMPLE.invalid:443/{i}?token=fixture#old"
            b=canonical+"#new"
            rows.extend([make_row(b,POSITIVE),make_row(a)])
            if i%2==0:
                rejected.append(a)
                expected.update(sha(u.encode()) for u in (canonical,a,b))
        encrypted,report=apply(inputs(rows,rejected))
        self.assertEqual(report["historical_rows"],28844)
        self.assertEqual(report["historical_positive_rows"],14422)
        self.assertEqual(report["existing_rejections"],7211)
        self.assertEqual(report["result_rejections"],21633)
        self.assertEqual(set(decode_decisions(encrypted,SECRET)),expected)
        self.assertFalse(report["production_accepted"])

    def test_interrupted_materialization_leaves_no_partial_result(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from v2 import decision_memory_migrator as module
        with TemporaryDirectory() as directory:
            root = Path(directory)
            bundle = root / "inputs"
            bundle.mkdir()
            checkpoint = b"fixture checkpoint bytes"
            observations = b"fixture observation bytes"
            decisions = b"fixture current decision bytes"
            (bundle / "ibo-scan-progress.enc").write_bytes(checkpoint)
            (bundle / "fresh-observations.zip.enc").write_bytes(observations)
            current = root / "current.enc"
            current.write_bytes(decisions)
            output = root / "result"
            migrated, summary = b"fixture migrated bytes", {"production_accepted": False}
            from v2 import production_payload_bundle as materializer
            real_write = materializer.atomic_write
            def interrupted(path, data):
                if path.name == "receipt.json":
                    raise OSError("simulated interrupted write")
                real_write(path, data)
            with patch.object(module, "migrate", return_value=(migrated, summary)):
                with patch.object(materializer, "atomic_write", side_effect=interrupted):
                    with self.assertRaises(OSError):
                        module.run(bundle,current,output,SECRET,decision_sha256=sha(decisions))
                self.assertFalse(output.exists())
                self.assertEqual(list(root.glob(".owner-proposal-*")), [])
                self.assertEqual(module.run(bundle,current,output,SECRET,decision_sha256=sha(decisions)),summary)
                self.assertEqual((output / "receipt.json").read_bytes(), module.canonical(summary))
                self.assertEqual((output / "common-decisions.enc").read_bytes(), migrated)
                self.assertEqual((output / "original-common-decisions.enc").read_bytes(), decisions)
                self.assertEqual((output / "ibo-scan-progress.enc").read_bytes(), checkpoint)
                self.assertEqual((output / "fresh-observations.zip.enc").read_bytes(), observations)
                with self.assertRaises(ValueError):
                    module.run(bundle,current,output,SECRET,decision_sha256=sha(decisions))

    def test_invalid_rows_and_mismatched_pin_fail_closed(self):
        for rows in ([make_row(A),make_row(A)],
                     [dict(make_row(A),url_sha256="0"*64)],
                     [dict(make_row(A),result={"decoded_av_verified":True})]):
            with self.assertRaises(ValueError):
                apply(inputs(rows,[A]))
        cp,dec,obs,receipt=inputs([make_row(A)],[A])
        with self.assertRaises(ValueError):
            apply((cp,dec,obs,dict(receipt,checkpoint_sha256="0"*64)))
        with self.assertRaises(ValueError):
            apply((cp,dec,obs,dict(receipt,prior_positive_rows_preserved=1)))

if __name__=="__main__":
    unittest.main()
