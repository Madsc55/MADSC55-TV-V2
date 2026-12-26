import unittest
from unittest.mock import patch
from v2.package_b_readonly_acceptance import decision_coverage, main
from v2.package_a_credentials import credential_receipt

class PackageBReadOnlyAcceptanceTests(unittest.TestCase):
    def test_decision_missing_fails_closed(self):
        with self.assertRaises(ValueError):
            decision_coverage({})
    def test_authenticated_decision_receipt_uses_runtime_decoder(self):
        import base64
        from hashlib import sha256
        from v2.secure_archive import encrypt

        secret = "local-test-passphrase"
        plaintext = ('{"schema":"MADSC55-COMMON-DECISIONS-1",'
                     '"decisions":{"' + 'a' * 64 + '":"REJECT"}}').encode()
        ciphertext = encrypt(plaintext, secret)
        env = {
            "V2_COMMON_DECISIONS_B64": base64.b64encode(ciphertext).decode(),
            "V2_COMMON_DECISIONS_SHA256": sha256(ciphertext).hexdigest(),
            "V2_ARCHIVE_PASSPHRASE": secret,
        }
        receipt = decision_coverage(env)
        self.assertEqual(receipt["decision_count"], 1)
        self.assertFalse(receipt["runtime_integration_accepted"])
        self.assertNotIn("a" * 64, str(receipt))
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            decision_coverage({**env, "V2_COMMON_DECISIONS_SHA256": "0" * 64})

    def test_runtime_readback_failure_preserves_authenticated_input_evidence(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        summary = {"status": "AUTHENTICATED_DECISION_INDEX", "decision_count": 1,
                   "runtime_integration_accepted": False}
        for input_valid in (True, False):
            with self.subTest(input_valid=input_valid), TemporaryDirectory() as tmp:
                env = {"GITHUB_EVENT_NAME": "push", "GITHUB_REF": "refs/heads/main", "RUNNER_TEMP": tmp}
                with (
                    patch.dict("os.environ", env, clear=True),
                    patch("v2.package_b_readonly_acceptance.archive_inputs", side_effect=ValueError),
                    patch("v2.package_b_readonly_acceptance.decision_coverage",
                          return_value=summary, side_effect=None if input_valid else ValueError),
                    patch("v2.package_b_readonly_acceptance.decision_runtime_roundtrip",
                          side_effect=OSError("private detail")) as readback,
                ):
                    main()
                report = json.loads((Path(tmp) / "package-b-acceptance.json").read_text())
                result = report["decision_runtime_readback"]
                if input_valid:
                    readback.assert_called_once()
                    self.assertEqual(report["decisions"], summary)
                    self.assertEqual(result["status"], "ISOLATED_RUNTIME_READBACK_UNVERIFIED")
                else:
                    readback.assert_not_called()
                    self.assertEqual(report["decisions"]["status"], "MISSING_OR_UNVERIFIED_INPUT")
                    self.assertEqual(result["status"], "NOT_ATTEMPTED_UNVERIFIED_INPUT")
                self.assertFalse(result["historical_28844_import_verified"])
                self.assertFalse(result["runtime_integration_accepted"])
                self.assertNotIn("private detail", str(report))


    def test_authenticated_runtime_filter_rejects_real_decrypted_fixture_inputs(self):
        import base64
        import hashlib
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from v2.backup_runtime_acceptance import decision_filter_receipt
        from v2.dedup_archive import SCHEMA
        from v2.playlist_parts_manager import PLAYLIST,checksum
        from v2.secure_archive import encrypt
        secret="local-test-passphrase"
        def record(n):
            return f'#EXTINF:-1 tvg-country="TR" group-title="TÜRK",Fixture {n}\nhttps://example.invalid/{n}\n'.encode()
        def archive(schema,n):
            raw=record(n)
            url=f"https://example.invalid/{n}"
            row={"record_b64":base64.b64encode(raw).decode(),"record_sha256":checksum(raw),
                 "url_sha256":hashlib.sha256(url.encode()).hexdigest(),"reason":"HISTORICAL_SNAPSHOT"}
            return encrypt(json.dumps({"schema":schema,"entries":{str(n):row}}).encode(),secret),row["url_sha256"]
        first,h1=archive(1,1)
        second,h2=archive(SCHEMA,2)
        def env(extra=False):
            decisions={h1:"REJECT",h2:"REJECT"}
            if extra:
                decisions["a"*64]="REJECT"
            encrypted=encrypt(json.dumps({"schema":"MADSC55-COMMON-DECISIONS-1","decisions":decisions}).encode(),secret)
            return {"V2_ARCHIVE_PASSPHRASE":secret,"DELETED_BROKEN_ARCHIVE_SHA256":checksum(first),
                    "DEDUP_ARCHIVE_SHA256":checksum(second),"V2_COMMON_DECISIONS_B64":base64.b64encode(encrypted).decode(),
                    "V2_COMMON_DECISIONS_SHA256":checksum(encrypted)}
        with TemporaryDirectory() as directory:
            root=Path(directory)
            canonical=b"#EXTM3U\n"+record(3)
            backup=b"#EXTM3U\n"+record(4)
            (root/PLAYLIST.name).write_bytes(canonical)
            (root/"YEDEKLER_PLAYLISTESI.m3u8").write_bytes(backup)
            result=decision_filter_receipt(first,second,env(),root)
            self.assertEqual(result["status"],"AUTHENTICATED_RUNTIME_FILTER_ENFORCEMENT_VERIFIED")
            self.assertEqual(result["decision_filter_rejected_occurrences"],2)
            self.assertEqual(result["isolated_candidate_pool_decision_rejected"],2)
            self.assertEqual(result["current_production_pool_escaped_archive_records"],0)
            self.assertFalse(result["runtime_integration_accepted"])
            self.assertEqual(result["network_requests"],0)
            self.assertNotIn("example.invalid",str(result))
            self.assertEqual((root/PLAYLIST.name).read_bytes(),canonical)
            self.assertEqual((root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes(),backup)
            partial=decision_filter_receipt(first,second,env(True),root)
            self.assertFalse(partial["all_decisions_linked"])
            self.assertFalse(partial["read_only_runtime_filter_accepted"])
            with self.assertRaises(ValueError):
                decision_filter_receipt(first,second,dict(env(),DEDUP_ARCHIVE_SHA256="0"*64),root)

    def test_pr_cannot_read_private_inputs(self):
        with patch.dict("os.environ",{"GITHUB_EVENT_NAME":"pull_request","GITHUB_REF":"refs/heads/main"},clear=True):
            with self.assertRaises(SystemExit):
                main()
    def test_installation_token_does_not_certify_gist(self):
        from unittest.mock import Mock
        read=Mock(return_value=b'[{"id":"abc123","public":true}]')
        result=credential_receipt("gist",{"GIST_READ_API_TOKEN":"ghs_fixture"},read)
        self.assertEqual(result["status"],"PUBLIC_ENDPOINT_VERIFIED")
        read.assert_called_once_with("https://api.github.com/gists/public?per_page=1", {})
        self.assertNotIn("ghs_fixture",str(result))

    def test_gist_public_endpoint_denial_is_not_success(self):
        from unittest.mock import Mock
        from urllib.error import HTTPError
        read=Mock(side_effect=HTTPError("https://api.github.com/gists/public",403,"denied",{},None))
        result=credential_receipt("gist",{"GIST_READ_API_TOKEN":"ghs_fixture"},read)
        self.assertEqual(result["status"],"HTTP_403")
        read.assert_called_once_with("https://api.github.com/gists/public?per_page=1", {})

    def test_gist_missing_token_requires_public_evidence(self):
        from unittest.mock import Mock
        read=Mock(return_value=b'[]')
        result=credential_receipt("gist",{},read)
        self.assertEqual(result["status"],"UNVERIFIED_RESPONSE")
        read.assert_called_once_with("https://api.github.com/gists/public?per_page=1", {})


    def test_isolated_runtime_readback_does_not_claim_historical_import(self):
        import base64
        import json
        from hashlib import sha256
        from v2.secure_archive import encrypt
        from v2.package_b_readonly_acceptance import decision_runtime_roundtrip
        secret = "local-test-passphrase"
        data = encrypt(json.dumps({"schema":"MADSC55-COMMON-DECISIONS-1",
                                  "decisions":{"a"*64:"REJECT"}}).encode(), secret)
        env = dict(V2_COMMON_DECISIONS_B64=base64.b64encode(data).decode(),
                   V2_COMMON_DECISIONS_SHA256=sha256(data).hexdigest(),
                   V2_ARCHIVE_PASSPHRASE=secret)
        result = decision_runtime_roundtrip(env)
        self.assertEqual(result["status"], "ISOLATED_RUNTIME_READBACK_VERIFIED")
        self.assertEqual(result["decision_count"], 1)
        self.assertFalse(result["historical_28844_import_verified"])
        self.assertFalse(result["runtime_integration_accepted"])
        self.assertFalse(result["discovery_ran"])
        with self.assertRaises(ValueError):
            decision_runtime_roundtrip(dict(env,V2_COMMON_DECISIONS_SHA256="0"*64))


    def test_historical_migrator_preserves_positive_and_failure_without_new_rejects(self):
        from v2.decision_memory_migrator import migrate, digest, canonical
        from v2.scan_checkpoint import SCHEMA, checkpoint_row
        from v2.secure_archive import encrypt
        from v2.package3_common_engine import decode_decisions
        secret = "historical-fixture-secret"
        urls = ["https://EXAMPLE.invalid:443/a", "https://example.invalid/b",
                "https://example.invalid/c"]
        positive = dict(decoded_av_verified=True,decode_status="DECODED_AV",
                        verified_quality={"av_verified":True})
        rows = [checkpoint_row(url, positive if i==1 else None, {},
                               checked_at=100) for i,url in enumerate(urls)]
        checkpoint = encrypt(canonical(dict(schema=SCHEMA,worldwide=True,rows=rows)),secret)
        observations = encrypt(b"fixture unmatched observation bytes",secret)
        decisions = encrypt(canonical(dict(schema="MADSC55-COMMON-DECISIONS-1",
                    decisions={digest(urls[0].encode()):"REJECT"})),secret)
        receipt=dict(checkpoint_sha256=digest(checkpoint),observations_sha256=digest(observations),
                     restored_rows=3,prior_positive_rows_preserved=1)
        opts=dict(receipt=receipt,decision_sha256=digest(decisions))
        first, report = migrate(checkpoint,decisions,observations,secret,**opts)
        second, again = migrate(checkpoint,decisions,observations,secret,**opts)
        self.assertEqual(report,again)
        self.assertEqual(decode_decisions(first,secret),decode_decisions(second,secret))
        self.assertEqual(set(decode_decisions(first,secret)),{digest(urls[0].encode()),
                         digest(b"https://example.invalid/a")})
        self.assertEqual(report["historical_rows"],3)
        self.assertEqual(report["historical_positive_rows"],1)
        self.assertFalse(report["publication_authorized"])
        with self.assertRaises(ValueError):
            migrate(checkpoint,decisions,observations,secret,
                    receipt=dict(receipt,checkpoint_sha256="0"*64),decision_sha256=digest(decisions))
        with self.assertRaises(ValueError):
            migrate(checkpoint,decisions,observations,secret,
                    receipt=dict(receipt,restored_rows=4),decision_sha256=digest(decisions))
