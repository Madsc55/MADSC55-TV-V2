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
