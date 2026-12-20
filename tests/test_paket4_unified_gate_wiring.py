import base64
import hashlib
import json
import unittest
from unittest.mock import patch
from v2.paket4_unified_gate_wiring import unified_gate
from v2.paket4_archive_exclusion_contract import LOCKS
from v2.paket4_discovery_resilience import OPTIONAL
from v2.shared_url_identity import url_hashes
from v2.mpts_program_evidence import program_key
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA

def inventory(*rows):
    return "#EXTM3U\n" + "".join(
        '#EXTINF:-1 tvg-id="TR" group-title="TR",TR TV\n'
        + (f"#EXTVLCOPT:program={number}\n" if number else "")
        + url + "\n" for url, number in rows)

class TestUnifiedGate(unittest.TestCase):
    def test_offline_wiring(self):
        fresh = "https://example.invalid/fresh"
        old = "https://example.invalid/old"
        mux = "https://example.invalid/mux"
        page = "https://www.youtube.com/watch?v=abcdefghijk"
        relay = "https://example.invalid/relay"
        common = dict(source_authorized=True, channel_identity_verified=True,
            two_sample_av_verified=True, target_scope_verified=True,
            tv_clear_stream_verified=True)
        sources = [dict(id="good", scope="TR"), dict(id="failed", scope="TR")]
        sources += [dict(id=p, connector=p, scope="TR") for p in sorted(OPTIONAL)]
        snapshots = dict.fromkeys(OPTIONAL)
        snapshots.update(good=inventory((fresh,None),(old,None),(mux,1),(mux,2),(page,None)),
                         failed=None)
        evidence = {
            ("good",fresh,None): common,
            ("good",mux,1): dict(common, kind="mpts", program_identity_verified=True,
                isolated_program_av_verified=True, program_evidence_key=program_key(mux,1)),
            ("good",mux,2): dict(common, kind="mpts", program_identity_verified=True,
                isolated_program_av_verified=True, program_evidence_key=program_key(mux,2)),
            ("good",page,None): dict(common, kind="youtube_relay", url=relay,
                official_publisher_verified=True, relay_authorized=True,
                platform_terms_compliant=True, live_metadata_verified=True,
                relay_av_verified=True, stable_relay_endpoint_verified=True,
                access_controls_respected=True)}
        raw = inventory(("https://example.invalid/main",None)).encode()
        backup = inventory(("https://example.invalid/backup",None)).encode()
        receipt = dict(restored_rows=28844, checkpoint_rows=28844)
        # Exercise both real authenticated archive readers with a scoped
        # program record; only historical restoration remains a fixture.
        secret = "local-regression-fixture-only"
        record = inventory((mux,1)).encode().split(b"\n",1)[1]
        entry = dict(record_b64=base64.b64encode(record).decode(),
            record_sha256=hashlib.sha256(record).hexdigest(),
            url_sha256=hashlib.sha256(mux.encode()).hexdigest(),
            program_key=program_key(mux,1),scope="PROGRAM",reason="OWNER_DELETED")
        deleted = encrypt(json.dumps(dict(schema=1,entries={"one":entry})).encode(),secret)
        dedup = encrypt(json.dumps(dict(schema=SCHEMA,entries={})).encode(),secret)
        kwargs = dict(deleted=deleted, dedup=dedup, secret=secret,
            checkpoint=b"c", decisions=b"r", observations=b"o", receipt=receipt,
            decision_sha256="fixture", evidence=evidence, locks=LOCKS.copy())
        with patch("v2.paket4_discovery_resilience.validate_sources", return_value=sources), \
             patch("v2.paket4_discovery_resilience.historical_index",
                   return_value=(set(url_hashes(old)),set(),{"historical_rows":28844})), \
             patch("v2.paket4_discovery_resilience.candidate_pool",
                   return_value=([dict(source="good",url=fresh),
                                  dict(source="good",url=old)],[])):
            result = unified_gate(sources,snapshots,dict.fromkeys(OPTIONAL,"BLOCKED"),
                                  raw,backup,**kwargs)
            self.assertEqual(result["outcomes"].count("DIAGNOSTIC_REVIEW_ONLY"),3)
            self.assertIn("EXCLUDED_PROGRAM",result["outcomes"])
            self.assertEqual(len(result["previously_seen_url_sha256"]),1)
            self.assertEqual(sum(r["status"]=="FETCH_FAILED" for r in result["source_audit"]),1)
            self.assertEqual(sum(r["status"]=="SKIPPED_PROVIDER_BLOCKED" for r in result["source_audit"]),7)
            for flag in ("discovery_started","publication_allowed","scheduler_enabled",
                         "playlist_modified","production_accepted"):
                self.assertIs(result[flag],False)
            # The program proof is bound to the URL+selector, but must not
            # override contradictory identity or explicit policy metadata.
            for conflict in (
                inventory((mux,2)).replace("TR TV", "Different TV"),
                inventory((mux,2)).replace('group-title="TR"', 'group-title="TR" drm="true"'),
                inventory((mux,2)).replace('group-title="TR"', 'group-title="TR" tvg-country="US"'),
            ):
                extra_snapshot = snapshots["good"] + conflict.split("\n",1)[1]
                # Check both claim orders; the unrelated program still receives
                # its archive decision, and ordinary candidates keep working.
                for mixed in (extra_snapshot, conflict + snapshots["good"].split("\n",1)[1]):
                    result = unified_gate(sources,dict(snapshots,good=mixed),
                                          dict.fromkeys(OPTIONAL,"BLOCKED"),raw,backup,**kwargs)
                    self.assertEqual(result["outcomes"].count("DIAGNOSTIC_REVIEW_ONLY"),2)
                    self.assertIn("EXCLUDED_PROGRAM",result["outcomes"])
            ambiguous = snapshots["good"] + inventory((mux,None)).split("\n",1)[1]
            result = unified_gate(sources,dict(snapshots,good=ambiguous),
                                  dict.fromkeys(OPTIONAL,"BLOCKED"),raw,backup,**kwargs)
            self.assertEqual(result["outcomes"].count("DIAGNOSTIC_REVIEW_ONLY"),2)
            self.assertFalse(result["publication_allowed"])
            with self.assertRaises(ValueError):
                unified_gate(sources,snapshots,dict.fromkeys(OPTIONAL,"BLOCKED"),
                             raw,backup,**dict(kwargs,locks=dict(LOCKS,records=18413)))

if __name__ == "__main__":
    unittest.main()
