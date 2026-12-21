import unittest
from unittest.mock import patch
from v2.source_live_readonly import provider_check, catalogue_check

class SourceLiveRecheckTests(unittest.TestCase):
    def test_revision_bound_search_receipt_reused_without_network(self):
        import json
        from v2.source_live_readonly import search_credential_statuses
        head="a"*40
        doc=dict(head=head, channel_discovery=False, playlist_modified=False, publication_authorized=False,
                 credentials=[
                     dict(provider="brave-search", presence={"BRAVE_SEARCH_API_KEY": True}, status="ACCESS_VERIFIED"),
                     dict(provider="google-custom-search", presence={"GOOGLE_CUSTOM_SEARCH_API_KEY": True, "GOOGLE_CUSTOM_SEARCH_ENGINE_ID": False}, status="OPTIONAL_KEY_NOT_CONFIGURED"),
                 ])
        statuses=search_credential_statuses(json.dumps(doc).encode(),head)
        with patch("v2.source_live_readonly.api_read") as read:
            brave=provider_check("brave-search",credential_statuses=statuses)
            google=provider_check("google-custom-search",credential_statuses=statuses)
        read.assert_not_called()
        self.assertEqual(brave["status"],"ACCESS_VERIFIED")
        self.assertEqual(brave["scope"],"revision_bound_neutral_credential_receipt")
        self.assertFalse(brave["distribution_rights_verified"])
        self.assertEqual(google["status"],"APPROVED_ENGINE_ID_PENDING")
        with self.assertRaises(ValueError):
            search_credential_statuses(json.dumps(doc).encode(),"b"*40)
        doc["credentials"].append(doc["credentials"][0])
        with self.assertRaises(ValueError):
            search_credential_statuses(json.dumps(doc).encode(),head)

    def test_credential_probe_does_not_override_public_failure_or_grant_access(self):
        import json
        from v2.source_live_readonly import search_credential_statuses
        head = "b"*40
        doc = dict(head=head, channel_discovery=False, playlist_modified=False, publication_authorized=False,
                   credentials=[
                       dict(provider="brave-search", presence={"BRAVE_SEARCH_API_KEY": False},
                            status="OPTIONAL_KEY_NOT_CONFIGURED"),
                       dict(provider="google-custom-search", presence={"GOOGLE_CUSTOM_SEARCH_API_KEY": False,
                            "GOOGLE_CUSTOM_SEARCH_ENGINE_ID": False}, status="OPTIONAL_KEY_NOT_CONFIGURED"),
                       dict(provider="github", presence={"GITHUB_READ_API_TOKEN": True},
                            status="REPOSITORY_METADATA_ACCESS_VERIFIED"),
                       dict(provider="codeberg", presence={"CODEBERG_READ_API_TOKEN": False},
                            status="PUBLIC_ENDPOINT_VERIFIED")])
        statuses = search_credential_statuses(json.dumps(doc).encode(), head)
        with patch.dict("os.environ", {}, clear=True), patch(
                "v2.source_live_readonly.check_provider", return_value={"status":"HTTP_403"}), patch(
                "v2.source_live_readonly.api_read") as api:
            row = provider_check("github", credential_statuses=statuses)
        api.assert_not_called()
        self.assertEqual(row["status"], "HTTP_403")
        self.assertEqual(row["credential_probe_status"], "REPOSITORY_METADATA_ACCESS_VERIFIED")
        self.assertFalse(row["channel_search_verified"])
        self.assertFalse(row["distribution_rights_verified"])
        self.assertNotIn("GITHUB_READ_API_TOKEN", repr(row))
        for status in ("ACCESS_VERIFIED", "unexpected body"):
            doc["credentials"][-1]["status"] = status
            with self.assertRaises(ValueError):
                search_credential_statuses(json.dumps(doc).encode(), head)

    def test_google_missing_engine_is_not_network_failure(self):
        with patch.dict("os.environ",{"GOOGLE_CUSTOM_SEARCH_API_KEY":"fixture"},clear=True), \
             patch("v2.source_live_readonly.api_read") as read:
            self.assertEqual(provider_check("google-custom-search")["status"],"APPROVED_ENGINE_ID_PENDING")
        read.assert_not_called()

    def test_dpaste_uses_readable_public_page(self):
        from v2.source_provider_setup import FIXTURES
        def receipt(name):
            return {"provider":name,"endpoint":FIXTURES[name][0],
                    "status":"SETUP_FIXTURE_OK" if name=="dpaste-connection" else "HTTP_403"}
        with patch("v2.source_live_readonly.check_provider",side_effect=receipt) as check:
            result=provider_check("dpaste")
        self.assertEqual([call.args[0] for call in check.call_args_list],["dpaste-connection","dpaste"])
        self.assertFalse(result["distribution_rights_verified"])
        self.assertTrue(result["paste_setup"]["public_document_observed"])
        self.assertFalse(result["paste_setup"]["api_documentation_observed"])
        self.assertFalse(result["paste_setup"]["api_access_verified"])
        self.assertEqual(result["setup_disposition"],"PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING")

    def test_item18_huggingface_and_launchpad_require_exact_metadata(self):
        import json
        cases=(("hugging-face",{"id":"openai-community/gpt2","private":True,"gated":False},
                {"id":"openai-community/gpt2","private":False,"gated":False}),
               ("launchpad",{"self_link":"https://api.launchpad.net/1.0/ubuntu"},
                {"self_link":"https://api.launchpad.net/1.0/ubuntu","name":"ubuntu",
                 "resource_type_link":"https://api.launchpad.net/1.0/#distribution"}))
        for provider,bad,good in cases:
            with patch("v2.source_live_readonly.public_diagnostic_evidence",return_value=("METADATA_IDENTITY_OK",None)), \
                 patch("v2.source_live_readonly.read_fixture",return_value=("application/json",json.dumps(bad).encode())):
                result=provider_check(provider)
                self.assertEqual(result["status"],"UNEXPECTED_METADATA")
                self.assertFalse(result["configured_api_access_verified"])
            with patch("v2.source_live_readonly.public_diagnostic_evidence",return_value=("METADATA_IDENTITY_OK",None)), \
                 patch("v2.source_live_readonly.read_fixture",return_value=("application/json",json.dumps(good).encode())):
                result=provider_check(provider)
                self.assertEqual(result["status"],"METADATA_IDENTITY_OK")
                self.assertFalse(result["configured_api_access_verified"])

    def test_framagit_preserves_separate_project_and_homepage_evidence(self):
        import json
        from v2.source_setup_metadata_search import FIXTURES
        body={"id":74147,"path_with_namespace":"framasoft/framaforms","visibility":"public"}
        with patch("v2.source_live_readonly.read_fixture",return_value=("application/json",json.dumps(body).encode())) as read, \
             patch("v2.source_live_readonly.check_provider",return_value={"status":"HTTP_403"}):
            result=provider_check("framagit")
            self.assertEqual(result["status"],"METADATA_IDENTITY_OK")
            self.assertEqual(result["item18_evidence"]["public_page_status"],"HTTP_403")
            self.assertEqual(read.call_args.args[0],FIXTURES["framagit-project"][1])
            self.assertFalse(result["configured_api_access_verified"])

    def test_pagure_remains_retired_without_io(self):
        with patch("v2.source_live_readonly.read_fixture") as read,patch("v2.source_live_readonly.check_provider") as check:
            result=provider_check("pagure")
        read.assert_not_called()
        check.assert_not_called()
        self.assertEqual(result["status"],"RETIRED")
        self.assertFalse(result["channel_search_verified"])

    def test_bitbucket_uses_reviewed_identity(self):
        with patch("v2.source_live_readonly.verify",return_value={"status":"METADATA_IDENTITY_OK"}) as verify:
            result=provider_check("bitbucket")
        verify.assert_called_once_with("bitbucket-python-diagnostic")
        self.assertFalse(result["credential_presence_verified"])

    def test_missing_instance_does_not_make_network_request(self):
        with patch.dict("os.environ",{},clear=True),patch("v2.source_live_readonly.api_read") as read,patch("v2.source_live_readonly.public_diagnostic",return_value="UNVERIFIED"):
            self.assertEqual(provider_check("searxng")["status"],"APPROVED_INSTANCE_PENDING")
            self.assertEqual(provider_check("forgejo")["status"],"APPROVED_INSTANCE_PENDING")
        read.assert_not_called()

    def test_forgejo_version_does_not_certify_search_access(self):
        with patch.dict("os.environ", {"V2_FORGEJO_ORIGIN": "https://forge.example.invalid"}, clear=True), \
             patch("v2.source_live_readonly.api_read", return_value=b'{"version":"9.0.1"}') as read, \
             patch("v2.source_live_readonly.public_diagnostic", return_value="METADATA_IDENTITY_OK"):
            result = provider_check("forgejo")
        self.assertEqual(result["status"], "APPROVED_INSTANCE_METADATA_ONLY")
        self.assertEqual(result["scope"], "approved_instance_version_only")
        self.assertEqual(result["setup_disposition"], "PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING")
        read.assert_called_once_with("https://forge.example.invalid/api/v1/version", {})

    def test_catalogue_http_success_is_not_rights_or_freshness(self):
        row={"id":"example","connector":"github-raw","url":"https://raw.githubusercontent.com/example/example/main/list.m3u"}
        with patch("v2.source_live_readonly.read_fixture",return_value=("text/plain",b'#EXTM3U\n#EXTINF:-1,Fixture\nhttps://fixture.invalid/live.m3u8\n')):
            result=catalogue_check(row)
        self.assertEqual(result["status"],"CATALOGUE_DOCUMENT_OBSERVED")
        self.assertFalse(result["distribution_rights_verified"])
        self.assertFalse(result["content_freshness_verified"])

    def test_summary_does_not_infer_rights_from_http(self):
        from v2.source_live_readonly import acceptance_summary
        result=acceptance_summary([], [{"status":"CATALOGUE_DOCUMENT_OBSERVED"}], [{"publisher_domain_verified":True}])
        self.assertTrue(result["item28"]["document_access_complete"])
        self.assertFalse(result["item28"]["discovery_coverage_verified"])
        self.assertFalse(result["item29"]["distribution_rights_verified"])
        self.assertFalse(result["item30"]["full_publisher_acceptance"])

    def test_primary_failure_is_separate_from_public_diagnostic_success(self):
        import socket
        from urllib.error import HTTPError

        fixtures = (
            ("gitea", socket.gaierror(socket.EAI_NONAME, "private detail"), "READ_ERROR", "DNS_UNVERIFIED"),
            ("notabug", TimeoutError("private detail"), "READ_OR_DECODE_ERROR", "TIMEOUT"),
            ("sourcehut", HTTPError("https://example.test/", 429, "private detail", {}, None), "HTTP_429", "HTTP_RESPONSE"),
        )
        for provider, error, status, reason in fixtures:
            with self.subTest(provider=provider), patch.dict("os.environ", {}, clear=True), \
                 patch("v2.source_live_readonly.read_fixture", side_effect=error) as primary, \
                 patch("v2.source_live_readonly.public_diagnostic_evidence", return_value=("PUBLIC_PAGE_OBSERVED", None)):
                result = provider_check(provider)
                primary.assert_called_once()
                self.assertEqual(result["status"], status)
                self.assertEqual(result["primary_failure_reason"], reason)
                self.assertEqual(result["setup_disposition"], "PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING")
                self.assertIsNone(result["diagnostic_failure_reason"])
                self.assertNotIn("private detail", repr(result))
                self.assertFalse(result["distribution_rights_verified"])

    def test_primary_validation_failure_is_not_transport_failure(self):
        with patch("v2.source_live_readonly.read_fixture", return_value=("text/html", b"<title>Wrong site</title>")), \
             patch("v2.source_live_readonly.public_diagnostic_evidence", return_value=("UNVERIFIED_SSLError", "TLS_FAILED")):
            result = provider_check("gitlab-pages")
        self.assertEqual(result["status"], "UNEXPECTED_RESPONSE")
        self.assertEqual(result["primary_failure_reason"], "RESPONSE_VALIDATION_FAILED")
        self.assertEqual(result["diagnostic_failure_reason"], "TLS_FAILED")
