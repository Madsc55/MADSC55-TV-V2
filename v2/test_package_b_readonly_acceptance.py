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
