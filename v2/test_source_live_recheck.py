import unittest
from unittest.mock import patch
from v2.source_live_readonly import provider_check, catalogue_check

class SourceLiveRecheckTests(unittest.TestCase):
    def test_reviewed_optional_connectivity_is_fixed_neutral_readonly(self):
        import json
        from pathlib import Path
        from unittest.mock import Mock
        from v2.source_live_readonly import reviewed_optional_connectivity
        root = Path(__file__).resolve().parents[1]
        inventory = json.loads((root / "v2/config/catalogue_access_inventory.json").read_bytes())
        api = Mock(side_effect=[b'{"ok":true,"data":[{"full_name":"forgejo/runner","private":false,"archived":false,"fork":false,"id":2,"owner":{"id":3,"login":"forgejo"}}]}',b'{"results":[{"url":"https://docs.example.invalid/"}]}'])
        reader = Mock(side_effect=AssertionError("Cancelled directory must not be fetched"))
        result = reviewed_optional_connectivity(inventory,api=api,reader=reader)
        self.assertEqual(result["forgejo"]["status"],"PUBLIC_NEUTRAL_JSON_API_VERIFIED")
        self.assertEqual(result["forgejo"]["neutral_repository_search"]["expected_repository"],"forgejo/runner")
        self.assertFalse(result["forgejo"]["neutral_repository_search"]["complete_coverage_verified"])
        self.assertEqual(result["searxng"]["status"],"PUBLIC_NEUTRAL_JSON_API_VERIFIED")
        self.assertEqual(result["independent-cy-north"]["status"],"OWNER_CANCELLED_SCOPE")
        reader.assert_not_called()
        self.assertTrue(all(not row["publication_allowed"] and not row["channel_discovery"] and
                            not row["configured_search_accepted"] and not row["stream_catalogue_verified"]
                            for row in result.values()))
        self.assertEqual(api.call_count,2)
        self.assertEqual(api.call_args_list[0].args,("https://code.forgejo.org/api/v1/repos/search?q=runner&uid=3&exclusive=true&private=false&archived=false&limit=5",{}))
        self.assertTrue(api.call_args_list[1].args[0].startswith("https://search.rhscz.eu/search?"))
        self.assertEqual(api.call_args_list[1].args[1],{})
        for row in inventory["providers"]:
            if row["provider"] in ("forgejo","searxng"):
                row["reviewed_instance_candidates"] = [{"origin":"https://unreviewed.example.invalid"}]
        inventory["country_coverage"]["CY_NORTH"]["reviewed_independent_directory"]["url"] = "https://unreviewed.example.invalid"
        api.reset_mock()
        reader = Mock()
        result = reviewed_optional_connectivity(inventory,api=api,reader=reader)
        self.assertTrue(all(result[p]["status"]=="UNREGISTERED_REVIEWED_ADDRESS" for p in ("forgejo","searxng")))
        self.assertEqual(result["independent-cy-north"]["status"],"OWNER_CANCELLED_SCOPE")
        api.assert_not_called()
        reader.assert_not_called()

    def test_forgejo_search_rejects_version_empty_private_and_duplicates(self):
        from v2.source_live_readonly import verified_forgejo_neutral_search
        from unittest.mock import Mock
        import json
        valid = dict(full_name="forgejo/runner", private=False, archived=False, fork=False, id=2, owner={"id":3,"login":"forgejo"})
        for doc in ({"version":"9.0.1"}, {"ok":True,"data":[]},
                    {"ok":False,"data":[valid]}, {"ok":True,"data":[dict(valid,private=True)]},
                    {"ok":True,"data":[valid,dict(valid,full_name="Forgejo/Runner")]},
                    {"ok":True,"data":[dict(valid,full_name="forgejo/other")]},
                    {"ok":True,"data":[dict(valid,id=99)]},
                    {"ok":True,"data":[dict(valid,fork=True)]},
                    {"ok":True,"data":[dict(valid,archived=True)]},
                    {"ok":True,"data":[dict(valid,owner={"id":99,"login":"forgejo"})]}):
            with self.subTest(doc=doc):
                api=Mock(return_value=json.dumps(doc).encode())
                with self.assertRaises(ValueError):
                    verified_forgejo_neutral_search(api,"https://code.forgejo.org")
                api.assert_called_once()

    def test_forgejo_forks_do_not_establish_official_search_identity(self):
        from v2.source_live_readonly import reviewed_optional_connectivity
        from unittest.mock import Mock
        import json
        from pathlib import Path
        inventory=json.loads((Path(__file__).parent/"config/catalogue_access_inventory.json").read_bytes())
        # Observed broad search returned 20 public forks/related repos; the
        # canonical runner could appear only as a nested parent. Never accept it.
        fork=dict(full_name="external/forgejo-runner",private=False,archived=False,fork=True,id=100,
                  owner={"id":111,"login":"external"},parent={"full_name":"forgejo/runner","id":2,"owner":{"id":3}})
        api=Mock(side_effect=[json.dumps({"ok":True,"data":[fork]}).encode(),
                              b'{"results":[{"url":"https://docs.example.invalid/"}]}'])
        result=reviewed_optional_connectivity(inventory,api=api)
        self.assertEqual(result["forgejo"]["status"],"UNVERIFIED_FORGEJO_SEARCH")
        self.assertEqual(result["forgejo"]["neutral_search_failure_reason"],"UNEXPECTED_OWNER")
        self.assertNotIn("neutral_repository_search",result["forgejo"])
        self.assertFalse(result["forgejo"]["configured_search_accepted"])

    def test_forgejo_neutral_search_429_respects_cooldown_without_claiming_acceptance(self):
        from v2.source_live_readonly import reviewed_optional_connectivity
        from urllib.error import HTTPError
        from unittest.mock import Mock
        import json
        from pathlib import Path
        inventory=json.loads((Path(__file__).parent/"config/catalogue_access_inventory.json").read_bytes())
        api=Mock(side_effect=[HTTPError("https://code.forgejo.org",429,"rate limited",{"Retry-After":"120"},None),
                              b'{"results":[{"url":"https://docs.example.invalid/"}]}'])
        cooldowns={}
        result=reviewed_optional_connectivity(inventory,api=api,cooldowns=cooldowns,clock=lambda:1798201400)
        self.assertEqual(result["forgejo"]["status"],"HTTP_429")
        self.assertEqual(cooldowns["forgejo"],1798201520)
        self.assertNotIn("neutral_repository_search",result["forgejo"])
        with patch.dict("os.environ",{"V2_FORGEJO_ORIGIN":"https://code.forgejo.org"},clear=True),patch("v2.source_live_readonly.api_read") as repeated:
            row=provider_check("forgejo",optional_receipts=result)
            self.assertFalse(row["configured_api_access_verified"])
            self.assertFalse(row["channel_search_verified"])
            repeated.assert_not_called()

    def test_common_setup_receipt_reused_without_search(self):
        from v2.package3_common_engine import reviewed_setup_metadata_batch
        from unittest.mock import Mock
        from pathlib import Path
        import json
        inventory=json.loads((Path(__file__).parent/"config/catalogue_access_inventory.json").read_text())
        api=Mock(side_effect=[b'{"ok":true,"data":[{"full_name":"forgejo/runner","private":false,"archived":false,"fork":false,"id":2,"owner":{"id":3,"login":"forgejo"}}]}', b'{"results":[{"url":"https://docs.example.invalid/"}]}'])
        reader = Mock(side_effect=AssertionError("Cancelled directory must not be fetched"))
        evidence=reviewed_setup_metadata_batch(inventory,api=api,reader=reader)
        reader.assert_not_called()
        with patch.dict("os.environ",{},clear=True),patch("v2.source_live_readonly.api_read") as network:
            for provider in ("forgejo","searxng"):
                row=provider_check(provider,optional_receipts=evidence)
                self.assertFalse(row["channel_search_verified"])
                self.assertFalse(row["configured_api_access_verified"])
            network.assert_not_called()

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
        self.assertEqual(google["status"],"RETIRED")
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

    def test_gitlab_snippet_listing_evidence_is_revision_bound_and_never_full_acceptance(self):
        from v2.source_live_readonly import search_credential_statuses
        import json
        head="a"*40
        doc=dict(head=head,channel_discovery=False,playlist_modified=False,publication_authorized=False,
                 credentials=[dict(provider="brave-search",presence={"BRAVE_SEARCH_API_KEY":False},status="OPTIONAL_KEY_NOT_CONFIGURED"),
                              dict(provider="gitlab-snippets",presence={"GITLAB_READ_API_TOKEN":True},status="PUBLIC_SNIPPET_LISTING_VERIFIED")])
        accepted=search_credential_statuses(json.dumps(doc).encode(),head)
        with patch("v2.source_live_readonly.check_provider",return_value={"status":"SETUP_FIXTURE_OK"}),patch("v2.source_live_readonly.api_read") as network:
            row=provider_check("gitlab-snippets",credential_statuses=accepted)
            network.assert_not_called()
        self.assertTrue(row["global_public_listing_verified"])
        self.assertFalse(row["full_snippets_api_acceptance"])
        self.assertFalse(row["channel_search_verified"])
        self.assertFalse(row["distribution_rights_verified"])
        for presence,status in ((False,"PUBLIC_SNIPPET_LISTING_VERIFIED"),(True,"ACCESS_VERIFIED")):
            doc["credentials"][1].update(presence={"GITLAB_READ_API_TOKEN":presence},status=status)
            with self.assertRaises(ValueError):
                search_credential_statuses(json.dumps(doc).encode(),head)

    def test_normalized_provider_http_failures_keep_primary_reason(self):
        # MAIN #1560 reported HTTP_403 for these two real providers
        # while primary_failure_reason was null. Never make another request
        # or infer successful access from this failure.
        for provider, adapter in (("disroot", "check_provider"), ("sphinxroot-iptv", "verify")):
            for status in ("HTTP_403", "HTTP_429", "HTTP_503"):
                with self.subTest(provider=provider, status=status), patch(
                    "v2.source_live_readonly." + adapter,
                    return_value={"status": status},
                ) as mocked:
                    result = provider_check(provider)
                    self.assertEqual(mocked.call_count, 1)
                    self.assertEqual(result["status"], status)
                    self.assertEqual(result["primary_failure_reason"], "HTTP_RESPONSE")
                    self.assertEqual(result["setup_disposition"], "EXTERNAL_ACCESS_PENDING")
                    self.assertFalse(result["distribution_rights_verified"])

    def test_normalized_read_error_is_not_claimed_as_dns_or_tls(self):
        with patch("v2.source_live_readonly.check_provider",
                   return_value={"status":"READ_OR_DECODE_ERROR"}):
            result = provider_check("disroot")
        self.assertEqual(result["primary_failure_reason"], "READ_OR_DECODE_UNVERIFIED")
        self.assertEqual(result["setup_disposition"], "EXTERNAL_ACCESS_PENDING")

    def test_google_missing_engine_is_not_network_failure(self):
        with patch.dict("os.environ",{"GOOGLE_CUSTOM_SEARCH_API_KEY":"fixture"},clear=True), \
             patch("v2.source_live_readonly.api_read") as read:
            self.assertEqual(provider_check("google-custom-search")["status"],"RETIRED")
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

    def test_huggingface_neutral_dataset_search_requires_exact_public_identity(self):
        from v2.source_live_readonly import reviewed_huggingface_dataset_search
        from unittest.mock import Mock
        import json
        row = dict(id="stanfordnlp/sst2", _id="62a7434b8780c6d7291f6774",
                   author="stanfordnlp", private=False, gated=False, disabled=False)
        read = Mock(return_value=json.dumps([row]).encode())
        result = reviewed_huggingface_dataset_search(read=read)
        self.assertEqual(result["status"], "PUBLIC_NEUTRAL_DATASET_SEARCH_VERIFIED")
        self.assertFalse(result["complete_coverage_verified"])
        self.assertFalse(result["channel_search_verified"])
        read.assert_called_once_with("https://huggingface.co/api/datasets?author=stanfordnlp&search=sst2&limit=5&full=true", {}, limit=256*1024)
        for bad in ([], [row,row], [dict(row,private=True)], [dict(row,gated=True)],
                    [dict(row,disabled=True)], [dict(row,_id="wrong")], [dict(row,id="stanfordnlp/other")]):
            with self.subTest(bad=bad):
                reader = Mock(return_value=json.dumps(bad).encode())
                self.assertEqual(reviewed_huggingface_dataset_search(read=reader)["status"],"UNVERIFIED_RESPONSE")
                reader.assert_called_once()

    def test_huggingface_neutral_dataset_search_never_retries_denial(self):
        from v2.source_live_readonly import reviewed_huggingface_dataset_search
        from urllib.error import HTTPError
        from unittest.mock import Mock
        for code in (403,429):
            reader = Mock(side_effect=HTTPError("https://huggingface.co",code,"blocked",
                {"Retry-After":"120"} if code==429 else {},None))
            with patch("v2.source_live_readonly.time.time",return_value=1798201400):
                result=reviewed_huggingface_dataset_search(read=reader)
            self.assertEqual(result["status"], "HTTP_"+str(code))
            self.assertFalse(result["channel_search_verified"])
            if code==429:
                self.assertEqual(result["retry_not_before"],1798201520)
            reader.assert_called_once()

    def test_huggingface_active_cooldown_does_not_probe_model_or_dataset(self):
        with patch("v2.source_live_readonly.time.time",return_value=1798201400), \
             patch("v2.source_live_readonly.api_read") as api, \
             patch("v2.source_live_readonly.verify") as verify, \
             patch("v2.source_live_readonly.public_diagnostic_evidence") as diagnostic:
            result=provider_check("hugging-face",neutral_dataset_probe=True,neutral_dataset_cooldown=1798201520)
        self.assertEqual(result["status"],"COOLDOWN_ACTIVE")
        self.assertEqual(result["item18_evidence"]["dataset_search"]["retry_not_before"],1798201520)
        self.assertFalse(result["channel_search_verified"])
        api.assert_not_called()
        verify.assert_not_called()
        diagnostic.assert_not_called()

    def test_launchpad_neutral_project_search_requires_public_canonical_rows(self):
        from v2.source_live_readonly import reviewed_launchpad_project_search
        from unittest.mock import Mock
        import json
        row = dict(name="bug-repo-syncer", private=False, active=True, information_type="Public",
                   self_link="https://api.launchpad.net/1.0/bug-repo-syncer",
                   web_link="https://launchpad.net/bug-repo-syncer",
                   resource_type_link="https://api.launchpad.net/1.0/#project")
        doc = dict(start=0,total_size=15,entries=[row],
                   next_collection_link="https://api.launchpad.net/1.0/projects?ws.start=5")
        read = Mock(return_value=json.dumps(doc).encode())
        result = reviewed_launchpad_project_search(read=read)
        self.assertEqual(result["status"],"PUBLIC_NEUTRAL_PROJECT_SEARCH_VERIFIED")
        self.assertEqual(result["reported_total"],15)
        self.assertFalse(result["complete_coverage_verified"])
        self.assertFalse(result["channel_search_verified"])
        read.assert_called_once_with("https://api.launchpad.net/1.0/projects?ws.op=search&text=launchpadlib&ws.size=5", {}, limit=256*1024)
        for bad in (dict(doc,start=5), dict(doc,start=False), dict(doc,total_size=0), dict(doc,total_size=True),
                    dict(doc,entries=[]), dict(doc,entries=[row]*6), dict(doc,entries=[row,row]),
                    dict(doc,entries=[dict(row,private=True)]), dict(doc,entries=[dict(row,active=False)]),
                    dict(doc,entries=[dict(row,information_type="Private")]),
                    dict(doc,entries=[dict(row,self_link="https://other.invalid/project")]),
                    dict(doc,entries=[dict(row,web_link="https://other.invalid/project")])):
            with self.subTest(bad=bad):
                reader = Mock(return_value=json.dumps(bad).encode())
                self.assertEqual(reviewed_launchpad_project_search(read=reader)["status"],"UNVERIFIED_RESPONSE")
                reader.assert_called_once()

    def test_launchpad_neutral_project_search_never_retries_denial(self):
        from v2.source_live_readonly import reviewed_launchpad_project_search
        from urllib.error import HTTPError
        from unittest.mock import Mock
        for code in (403,429,503):
            reader = Mock(side_effect=HTTPError("https://api.launchpad.net",code,"blocked",
                {"Retry-After":"120"},None))
            with patch("v2.source_live_readonly.time.time",return_value=1798201400):
                result=reviewed_launchpad_project_search(read=reader)
            self.assertEqual(result["status"], "HTTP_"+str(code))
            self.assertFalse(result["channel_search_verified"])
            if code==429:
                self.assertEqual(result["retry_not_before"],1798201520)
            reader.assert_called_once()

    def test_launchpad_active_cooldown_does_not_probe_distribution_or_project(self):
        with patch("v2.source_live_readonly.time.time",return_value=1798201400), \
             patch("v2.source_live_readonly.api_read") as api, \
             patch("v2.source_live_readonly.verify") as verify, \
             patch("v2.source_live_readonly.public_diagnostic_evidence") as diagnostic:
            result=provider_check("launchpad",neutral_project_probe=True,neutral_project_cooldown=1798201520)
        self.assertEqual(result["status"],"COOLDOWN_ACTIVE")
        self.assertEqual(result["item18_evidence"]["project_search"]["retry_not_before"],1798201520)
        self.assertFalse(result["channel_search_verified"])
        api.assert_not_called()
        verify.assert_not_called()
        diagnostic.assert_not_called()

    def test_sourceforge_rest_identity_requires_exact_public_active_project(self):
        from v2.source_live_readonly import reviewed_sourceforge_project_identity
        from unittest.mock import Mock
        import json
        row=dict(shortname="sevenzip",name="7-Zip",_id="50c218025fcbc909b58b271b",private=False,
                 status="active",moved_to_url="",url="https://sourceforge.net/p/sevenzip/",
                 tools=[{"url":"https://sourceforge.net/p/sevenzip/files/"}])
        read=Mock(return_value=json.dumps(row).encode())
        result=reviewed_sourceforge_project_identity(read=read)
        self.assertEqual(result["status"],"PUBLIC_PROJECT_REST_IDENTITY_VERIFIED")
        self.assertFalse(result["complete_coverage_verified"])
        self.assertFalse(result["channel_search_verified"])
        read.assert_called_once_with("https://sourceforge.net/rest/p/sevenzip",{},limit=256*1024)
        for bad in ([],dict(row,private=True),dict(row,status="inactive"),dict(row,moved_to_url="https://other.invalid/"),
                    dict(row,_id="wrong"),dict(row,shortname="other"),dict(row,name="Other"),
                    dict(row,url="https://other.invalid/")):
            with self.subTest(bad=bad):
                reader=Mock(return_value=json.dumps(bad).encode())
                self.assertEqual(reviewed_sourceforge_project_identity(read=reader)["status"],"UNVERIFIED_RESPONSE")
                reader.assert_called_once()

    def test_sourceforge_rest_denial_and_cooldown_do_not_fallback_to_html(self):
        from urllib.error import HTTPError
        from unittest.mock import Mock
        for code in (403,429,503):
            reader=Mock(side_effect=HTTPError("https://sourceforge.net",code,"blocked",{"Retry-After":"120"},None))
            with patch("v2.source_live_readonly.time.time",return_value=1798201400), \
                 patch("v2.source_live_readonly.api_read",reader), \
                 patch("v2.source_live_readonly.check_provider") as page, \
                 patch("v2.source_live_readonly.verify") as verify:
                result=provider_check("sourceforge",neutral_sourceforge_probe=True)
                self.assertEqual(result["status"],"HTTP_"+str(code))
                self.assertFalse(result["channel_search_verified"])
                self.assertFalse(result["configured_api_access_verified"])
                page.assert_not_called()
                verify.assert_not_called()
                reader.assert_called_once()
                if code == 429:
                    self.assertEqual(result["sourceforge_project_api"]["retry_not_before"],1798201520)
            with patch("v2.source_live_readonly.time.time",return_value=1798201400), \
                 patch("v2.source_live_readonly.api_read") as api, \
                 patch("v2.source_live_readonly.check_provider") as page:
                result=provider_check("sourceforge",neutral_sourceforge_probe=True,neutral_sourceforge_cooldown=1798201520)
            self.assertEqual(result["status"],"COOLDOWN_ACTIVE")
            self.assertEqual(result["sourceforge_project_api"]["retry_not_before"],1798201520)
            api.assert_not_called()
            page.assert_not_called()

    def test_pinned_delivery_exact_bytes_and_fixed_origins(self):
        from v2.source_live_readonly import reviewed_pinned_delivery, PINNED_DELIVERY_ORIGINS, PINNED_DELIVERY_PATHS
        from unittest.mock import Mock
        import hashlib
        body=b"neutral fixture\n"
        sha=hashlib.sha256(body).hexdigest()
        blob=hashlib.sha1(b"blob "+str(len(body)).encode("ascii")+b"\0"+body).hexdigest()
        with patch("v2.source_live_readonly.PINNED_DELIVERY_SIZE",len(body)), \
             patch("v2.source_live_readonly.PINNED_DELIVERY_SHA256",sha), \
             patch("v2.source_setup_pinned_file.SHA256",sha), \
             patch("v2.source_live_readonly.PINNED_DELIVERY_BLOB",blob):
            for provider in PINNED_DELIVERY_ORIGINS:
                reader=Mock(return_value=("text/plain",body))
                result=reviewed_pinned_delivery(provider,read=reader)
                self.assertEqual(result["status"],"PUBLIC_PINNED_DOCUMENT_BYTES_VERIFIED")
                self.assertFalse(result["channel_search_verified"])
                reader.assert_called_once_with(PINNED_DELIVERY_ORIGINS[provider]+PINNED_DELIVERY_PATHS[provider],max_bytes=4096)
                for bad in (("text/html",body),("text/plain",body+b"x"),("text/plain",b"x"*len(body))):
                    self.assertEqual(reviewed_pinned_delivery(provider,read=Mock(return_value=bad))["status"],"PINNED_DOCUMENT_UNVERIFIED")

    def test_pinned_delivery_cooldown_and_same_origin_alias_do_not_retry(self):
        from v2.source_live_readonly import reviewed_pinned_delivery
        from urllib.error import HTTPError
        from unittest.mock import Mock
        reader=Mock(side_effect=HTTPError("https://raw.githubusercontent.com",429,"limited",{"Retry-After":"120"},None))
        result=reviewed_pinned_delivery("github-raw",read=reader,clock=lambda:1798201400)
        self.assertEqual(result["retry_not_before"],1798201520)
        reader.assert_called_once()
        reader.reset_mock()
        result=reviewed_pinned_delivery("github-raw",read=reader,clock=lambda:1798201400,cooldown=1798201520)
        self.assertEqual(result["status"],"COOLDOWN_ACTIVE")
        reader.assert_not_called()
        with patch("v2.source_live_readonly.read_fixture") as network,patch("v2.source_live_readonly.check_provider") as fixture:
            alias=provider_check("githubusercontent",delivery_receipts={"github-raw":result})
            raw=provider_check("github-raw",delivery_receipts={"github-raw":result})
        self.assertEqual(alias["status"],raw["status"])
        self.assertEqual(alias["pinned_delivery"]["source_provider"],"github-raw")
        self.assertFalse(alias["pinned_delivery"]["independent_provider_probe"])
        self.assertTrue(raw["pinned_delivery"]["independent_provider_probe"])
        self.assertFalse(alias["channel_search_verified"])
        network.assert_not_called()
        fixture.assert_not_called()

    def test_grouped_pages_exact_deployment_and_cooldown(self):
        from v2.source_live_readonly import reviewed_pages_deployment,PAGES_DEPLOYMENT_ORIGINS
        from v2.source_pages_setup import FIXTURES
        from unittest.mock import Mock
        from urllib.error import HTTPError
        import hashlib
        for p in PAGES_DEPLOYMENT_ORIGINS:
            _,endpoint,title=FIXTURES[p]
            body=f"<html><head><title>{title}</title></head><body></body></html>".encode()
            reader=Mock(return_value=("text/html",body))
            result=reviewed_pages_deployment(p,read=reader)
            self.assertEqual(result["status"],"PAGES_DEPLOYMENT_OK")
            self.assertEqual(result["body_sha256"],hashlib.sha256(body).hexdigest())
            self.assertFalse(result["channel_search_verified"])
            reader.assert_called_once_with(endpoint,max_bytes=1_000_000)
            broken=Mock(return_value=("text/html",body.replace(b"<head>",b"<body>")))
            self.assertEqual(reviewed_pages_deployment(p,read=broken)["status"],"UNEXPECTED_PAGE")
            blocked=Mock(side_effect=HTTPError(endpoint,429,"limited",{"Retry-After":"120"},None))
            receipt=reviewed_pages_deployment(p,read=blocked,clock=lambda:1798201400)
            self.assertEqual(receipt["retry_not_before"],1798201520)
            blocked.assert_called_once()
            blocked.reset_mock()
            held=reviewed_pages_deployment(p,read=blocked,cooldown=1798201520,clock=lambda:1798201400)
            self.assertEqual(held["status"],"COOLDOWN_ACTIVE")
            blocked.assert_not_called()
            with patch("v2.source_live_readonly.check_provider") as fallback:
                observed=provider_check(p,grouped_setup_receipts={p:result})
            fallback.assert_not_called()
            self.assertEqual(observed["status"],"SETUP_FIXTURE_OK")
            self.assertFalse(observed["configured_api_access_verified"])
            for forged in (dict(result, endpoint="https://example.invalid/"), dict(result, body_sha256="bad"),
                           dict(result, channel_search_verified=True), dict(result, title="Wrong")):
                self.assertEqual(provider_check(p,grouped_setup_receipts={p:forged})["status"],"UNVERIFIED_RESPONSE")

    def test_grouped_peer_project_exact_public_identity_and_no_second_request(self):
        from v2.source_live_readonly import reviewed_public_project_identity
        from v2.source_setup_metadata_search import FIXTURES
        from unittest.mock import Mock
        from urllib.error import HTTPError
        import json
        cases={
          "codefloe":dict(full_name="codefloe/pages-example",id=1,private=False,archived=False,
                          owner={"login":"codefloe"},html_url="https://codefloe.com/codefloe/pages-example"),
          "gitgud":dict(id=47086,path_with_namespace="gitgud/ggdl.io",visibility="public",web_url="https://gitgud.io/gitgud/ggdl.io",
                        namespace={"id":145528,"full_path":"gitgud","kind":"group"}),
          "framagit":dict(id=74147,path_with_namespace="framasoft/framaforms",visibility="public"),
          "gitee":dict(id=10919030,full_name="openharmony/docs",private=False,public=True)}
        for p,body in cases.items():
            endpoint=FIXTURES[p+"-project"][1]
            reader=Mock(return_value=("application/json",json.dumps(body).encode()))
            result=reviewed_public_project_identity(p,read=reader)
            self.assertEqual(result["status"],"FIXED_PROJECT_IDENTITY_OK")
            reader.assert_called_once_with(endpoint,max_bytes=256*1024)
            if p=="gitgud":
                self.assertFalse(result["archival_status_verified"])
                active=Mock(return_value=("application/json",json.dumps(dict(body,archived=False)).encode()))
                self.assertTrue(reviewed_public_project_identity(p,read=active)["archival_status_verified"])
                for bad_gitgud in (dict(body,archived=True),dict(body,archived="false"),dict(body,namespace={"id":1,"full_path":"gitgud","kind":"group"})):
                    invalid=Mock(return_value=("application/json",json.dumps(bad_gitgud).encode()))
                    self.assertNotEqual(reviewed_public_project_identity(p,read=invalid)["status"],"FIXED_PROJECT_IDENTITY_OK")
            if p=="codefloe": bad=dict(body,private=True)
            elif p=="gitee": bad=dict(body,id=1)
            else: bad=dict(body,visibility="private")
            wrong=Mock(return_value=("application/json",json.dumps(bad).encode()))
            self.assertNotEqual(reviewed_public_project_identity(p,read=wrong)["status"],"FIXED_PROJECT_IDENTITY_OK")
            blocked=Mock(side_effect=HTTPError(endpoint,429,"limited",{"Retry-After":"120"},None))
            result=reviewed_public_project_identity(p,read=blocked,clock=lambda:1798201400)
            self.assertEqual(result["status"],"HTTP_429")
            self.assertEqual(result["retry_not_before"],1798201520)
            blocked.assert_called_once()
            blocked.reset_mock()
            held=reviewed_public_project_identity(p,read=blocked,cooldown=1798201520,clock=lambda:1798201400)
            self.assertEqual(held["status"],"COOLDOWN_ACTIVE")
            blocked.assert_not_called()
            with patch("v2.source_live_readonly.check_provider") as old_page:
                got=provider_check(p,grouped_setup_receipts={p:result})
            self.assertEqual(got["status"],"HTTP_429")
            self.assertFalse(got["channel_search_verified"])
            old_page.assert_not_called()

    def test_dpaste_current_docs_get_never_uses_post_creation_endpoint(self):
        from v2.source_paste_setup import public_paste_setup,reviewed_paste_checker,DP_CURRENT_DOCS
        from unittest.mock import Mock
        reader=Mock(side_effect=[("text/html",b"<html><title>dpaste</title></html>"),
                                 ("text/html",b"<html><title>API - Dpaste Documentation</title></html>")])
        row=public_paste_setup("dpaste",checker=lambda f:reviewed_paste_checker(f,reader=reader),current_docs=True)
        self.assertTrue(row["public_document_observed"])
        self.assertTrue(row["api_documentation_observed"])
        self.assertFalse(row["api_access_verified"])
        self.assertFalse(row["paste_read_or_created"])
        self.assertEqual([c.args[0] for c in reader.call_args_list],["https://dpaste.org/",DP_CURRENT_DOCS])

    def test_grouped_paste_documents_positive_secondary_and_same_origin_hold(self):
        from v2.source_paste_setup import public_paste_setup,reviewed_paste_checker
        from v2.source_provider_setup import FIXTURES
        from unittest.mock import Mock
        from urllib.error import HTTPError
        def checker(fixture):
            return {"provider":fixture,"endpoint":FIXTURES[fixture][0],
                    "status":"READ_OR_DECODE_ERROR" if fixture=="dpaste-connection" else "SETUP_FIXTURE_OK"}
        with patch("v2.source_live_readonly.check_provider",side_effect=checker):
            result=provider_check("dpaste")
        self.assertEqual(result["status"],"SETUP_FIXTURE_OK")
        self.assertTrue(result["paste_setup"]["api_documentation_observed"])
        self.assertFalse(result["paste_setup"]["api_access_verified"])
        endpoint=FIXTURES["dpaste-connection"][0]
        reader=Mock(side_effect=HTTPError(endpoint,429,"limited",{"Retry-After":"120"},None))
        result=public_paste_setup("dpaste",checker=lambda f:reviewed_paste_checker(f,reader=reader,clock=lambda:1798201400),clock=lambda:1798201400)
        self.assertEqual(result["retry_not_before"],1798201520)
        self.assertEqual(result["observations"][1]["status"],"COOLDOWN_ACTIVE")
        reader.assert_called_once()
        reader.reset_mock()
        hold=public_paste_setup("dpaste",checker=reader,cooldown=1798201520,clock=lambda:1798201400)
        self.assertFalse(hold["public_document_observed"])
        reader.assert_not_called()
        self.assertFalse(hold["paste_read_or_created"])

    def test_grouped_publisher_roster_exact_html_and_digest_only(self):
        from v2.source_live_readonly import publisher_check
        from v2.official_youtube_links import PUBLISHERS
        from unittest.mock import Mock
        from urllib.parse import urlsplit
        import hashlib
        row=PUBLISHERS[0]
        body=f'<html><a href="{row[2]}">official channel</a></html>'.encode()
        def reader(url,*,max_bytes,observation):
            observation.update(http_status=200,host=urlsplit(url).hostname)
            return "text/html",body
        result=publisher_check(row,reader=reader)
        self.assertEqual(result["status"],"PUBLISHER_LINK_VERIFIED")
        self.assertEqual(result["body_sha256"],hashlib.sha256(body).hexdigest())
        self.assertFalse(result["content_freshness_verified"])
        def wrong_mime(url,*,max_bytes,observation):
            observation.update(http_status=200,host=urlsplit(url).hostname)
            return "text/plain",body
        self.assertEqual(publisher_check(row,reader=wrong_mime)["status"],"PUBLISHER_DOCUMENT_UNVERIFIED")
        def wrong_host(url,*,max_bytes,observation):
            observation.update(http_status=200,host="unrelated.invalid")
            return "text/html",body
        self.assertFalse(publisher_check(row,reader=wrong_host)["publisher_domain_verified"])
        untouched=Mock()
        with self.assertRaises(ValueError):
            publisher_check((row[0],"https://unrelated.invalid/",row[2]),reader=untouched)
        untouched.assert_not_called()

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

    def test_setup_readers_pin_one_vetted_address_without_retry_or_dns_fallback(self):
        import socket
        from unittest.mock import Mock
        from v2.private_source_clients import api_read
        from v2.source_provider_setup import read_fixture
        from v2.sourcehut_head_setup import ENDPOINT, MIME
        from v2.shared_url_safe_probe import SafeFetchError
        v4 = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443))
        v6 = (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2606:4700:4700::1111", 443, 0, 0))
        private = (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("::1", 443, 0, 0))
        for read in (read_fixture, lambda url: api_read(url, {})):
            for answers, expected in (([v6, v4], "8.8.8.8"), ([v4, v6], "8.8.8.8"),
                                      ([v6], v6[4][0]), ([v4, private], None)):
                with patch("v2.shared_url_safe_probe.socket.getaddrinfo", return_value=answers) as dns, \
                     patch("v2.shared_url_safe_probe.PinnedHTTPS") as connection, \
                     patch("v2.private_source_clients.PinnedHTTPS", connection):
                    if expected is None:
                        with self.assertRaisesRegex(SafeFetchError, "PRIVATE_IP"):
                            read(ENDPOINT)
                        connection.assert_not_called()
                    else:
                        response = Mock(status=200)
                        response.getheader.side_effect = lambda name, default=None: default
                        response.read.return_value = b"{}"
                        connection.return_value.getresponse.return_value = response
                        read(ENDPOINT)
                        connection.assert_called_once()
                        self.assertEqual(connection.call_args.args[:3], ("git.sr.ht", 443, expected))
                        connection.return_value.request.assert_called_once()
                        if read is read_fixture:
                            headers = connection.return_value.request.call_args.kwargs["headers"]
                            self.assertEqual(headers["Accept"], MIME)
                            self.assertNotIn("Authorization", headers)
                        connection.return_value.close.assert_called_once()
                    dns.assert_called_once()

    def test_setup_transport_diagnostics_hide_address_details(self):
        import errno
        from v2.source_live_readonly import _diagnostic_failure
        for code, reason in ((errno.ENETUNREACH, "NETWORK_UNREACHABLE"),
                             (errno.EHOSTUNREACH, "HOST_UNREACHABLE"),
                             (errno.EAFNOSUPPORT, "ADDRESS_FAMILY_UNAVAILABLE")):
            self.assertEqual(_diagnostic_failure(OSError(code, "private address")),
                             ("UNVERIFIED_OSError", reason))

    def test_primary_validation_failure_is_not_transport_failure(self):
        with patch("v2.source_live_readonly.read_fixture", return_value=("text/html", b"<title>Wrong site</title>")), \
             patch("v2.source_live_readonly.public_diagnostic_evidence", return_value=("UNVERIFIED_SSLError", "TLS_FAILED")):
            result = provider_check("gitlab-pages")
        self.assertEqual(result["status"], "UNEXPECTED_RESPONSE")
        self.assertEqual(result["primary_failure_reason"], "RESPONSE_VALIDATION_FAILED")
        self.assertEqual(result["diagnostic_failure_reason"], "TLS_FAILED")

    def test_owner_cancelled_catalogues_are_not_read_or_counted(self):
        import json
        from pathlib import Path
        from unittest.mock import Mock
        from v2.owner_country_scope import cancelled_catalogue, CANCELLED_STATUS
        from v2.source_live_readonly import catalogue_check, acceptance_summary
        inventory=json.loads((Path(__file__).parent/"config/catalogue_access_inventory.json").read_text())
        cancelled=[r for r in inventory["catalogues"] if cancelled_catalogue(r)]
        self.assertEqual(len(cancelled), 8)
        reader=Mock(side_effect=AssertionError("Cancelled catalogue must not be fetched"))
        receipts=[catalogue_check(r,reader=reader) for r in cancelled]
        reader.assert_not_called()
        self.assertTrue(all(r["status"]==CANCELLED_STATUS for r in receipts))
        summary=acceptance_summary([],receipts+[{"status":"CATALOGUE_DOCUMENT_OBSERVED"}],[])
        self.assertEqual(summary["item28"]["active_catalogues"],1)
        self.assertTrue(summary["item28"]["document_access_complete"])

    def test_prior_main_provider_cooldown_and_expiry(self):
        import hashlib, json, tempfile
        from pathlib import Path
        from unittest.mock import Mock
        from v2.source_live_readonly import prior_optional_cooldowns, reviewed_optional_connectivity
        head="a"*40
        row=dict(status="HTTP_429", retry_not_before=1798201431,
                 configured_search_accepted=False, stream_catalogue_verified=False,
                 publication_allowed=False, channel_discovery=False,
                 origin="https://search.rhscz.eu")
        doc=dict(head=head, checked_at="2026-12-25T12:23:37+00:00",
                 channel_discovery=False,playlist_modified=False,publication_authorized=False,
                 readonly_setup_only=True, reviewed_optional_connectivity={"searxng":row})
        root=Path(__file__).parent
        inventory=json.loads((root/"config/catalogue_access_inventory.json").read_bytes())
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/"package-e-prior"; folder.mkdir()
            marker=folder/"source-provenance.json"; source=folder/"source-live-receipt.json"
            def write():
                raw=json.dumps(doc).encode()
                source.write_bytes(raw)
                marker.write_text(json.dumps(dict(head=head,run=123,sha256=hashlib.sha256(raw).hexdigest())))
            write()
            self.assertEqual(prior_optional_cooldowns(d,clock=lambda:1798201418),{"searxng":1798201431})
            self.assertEqual(prior_optional_cooldowns(d,clock=lambda:1798201431),{})
            api=Mock(return_value=b'{"ok":true,"data":[{"full_name":"forgejo/runner","private":false,"archived":false,"fork":false,"id":2,"owner":{"id":3,"login":"forgejo"}}]}')
            cooldowns=prior_optional_cooldowns(d,clock=lambda:1798201418)
            result=reviewed_optional_connectivity(inventory,api=api,cooldowns=cooldowns,clock=lambda:1798201418)
            self.assertEqual(result["searxng"]["status"],"COOLDOWN_ACTIVE")
            self.assertEqual(result["searxng"]["retry_not_before"],1798201431)
            api.assert_called_once_with("https://code.forgejo.org/api/v1/repos/search?q=runner&uid=3&exclusive=true&private=false&archived=false&limit=5",{})
            with patch.dict("os.environ",{"V2_SEARXNG_ORIGIN":"https://search.rhscz.eu/"},clear=True),patch("v2.source_live_readonly.api_read") as network:
                result2=provider_check("searxng",optional_receipts=result)
                self.assertEqual(result2["status"],"COOLDOWN_ACTIVE")
                self.assertEqual(result2["retry_not_before"],1798201431)
                self.assertFalse(result2["configured_api_access_verified"])
                self.assertFalse(result2["channel_search_verified"])
                network.assert_not_called()
            source.write_bytes(source.read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"changed"):
                prior_optional_cooldowns(d,clock=lambda:1798201418)
            row["origin"]="https://different.example.invalid"
            write()
            with self.assertRaisesRegex(ValueError,"cooldown"):
                prior_optional_cooldowns(d,clock=lambda:1798201418)
            row["origin"]="https://search.rhscz.eu"; doc["channel_discovery"]=True
            write()
            with self.assertRaisesRegex(ValueError,"scope"):
                prior_optional_cooldowns(d,clock=lambda:1798201418)

    def test_same_configured_origin_never_retries_neutral_429(self):
        from urllib.error import HTTPError
        from unittest.mock import Mock
        from pathlib import Path
        import json
        from v2.source_live_readonly import reviewed_optional_connectivity
        inventory=json.loads((Path(__file__).parent/"config/catalogue_access_inventory.json").read_bytes())
        api=Mock(side_effect=[b'{"ok":true,"data":[{"full_name":"forgejo/runner","private":false,"archived":false,"fork":false,"id":2,"owner":{"id":3,"login":"forgejo"}}]}',HTTPError("https://search.rhscz.eu",429,"rate limited",{"Retry-After":"120"},None)])
        cooldowns={}
        result=reviewed_optional_connectivity(inventory,api=api,cooldowns=cooldowns,clock=lambda:1798201400)
        self.assertEqual(result["searxng"]["status"],"HTTP_429")
        self.assertEqual(cooldowns["searxng"],1798201520)
        self.assertEqual(api.call_count,2)
        with patch.dict("os.environ",{"V2_SEARXNG_ORIGIN":"https://search.rhscz.eu"},clear=True),patch("v2.source_live_readonly.api_read") as repeated:
            row=provider_check("searxng",optional_receipts=result)
            self.assertEqual(row["status"],"HTTP_429")
            self.assertEqual(row["retry_not_before"],1798201520)
            self.assertFalse(row["configured_api_access_verified"])
            repeated.assert_not_called()

    def test_codeberg_prior_cooldown_rejects_tampering_and_expiry(self):
        import json,hashlib,tempfile
        from pathlib import Path
        from v2.package_e_prior_checkpoint import prior_codeberg_cooldown
        head="a"*40
        row=dict(provider="codeberg",status="COOLDOWN_ACTIVE",origin="https://codeberg.org",
                 retry_not_before=1001,full_coverage_verified=False,pages=0,rows_observed=0,continuation_verified=False)
        doc=dict(head=head,channel_discovery=False,playlist_modified=False,publication_authorized=False,providers=[row])
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/"package-e-prior";folder.mkdir()
            receipt=folder/"package-e-pagination.json"; marker=folder/"pagination-provenance.json"
            def write(value):
                data=json.dumps(value).encode();receipt.write_bytes(data)
                marker.write_text(json.dumps(dict(head=head,run=1,sha256=hashlib.sha256(data).hexdigest())))
            write(doc)
            self.assertEqual(prior_codeberg_cooldown(d,clock=lambda:1000),1001)
            self.assertEqual(prior_codeberg_cooldown(d,clock=lambda:1001),0)
            legacy=dict(provider="codeberg",status="HTTP_429",pages=0,rows_observed=0,full_coverage_verified=False)
            write(dict(doc,providers=[legacy]))
            self.assertEqual(prior_codeberg_cooldown(d,clock=lambda:1000),1060)
            receipt.write_bytes(b'{}')
            with self.assertRaises(ValueError):
                prior_codeberg_cooldown(d,clock=lambda:1000)
            for invalid in (dict(doc,playlist_modified=True),dict(doc,providers=[row,row]),
                            dict(doc,providers=[dict(row,origin="https://unrelated.invalid")]),
                            dict(doc,providers=[dict(row,full_coverage_verified=True)])):
                write(invalid)
                with self.assertRaises(ValueError):
                    prior_codeberg_cooldown(d,clock=lambda:1000)

    def test_codeberg_source_pass_reuses_preflight_and_holds_alias(self):
        with patch("v2.source_live_readonly.time.time",return_value=1000), \
             patch("v2.source_live_readonly.check_provider") as check, \
             patch("v2.source_live_readonly.read_fixture") as rf, \
             patch("v2.source_live_readonly.api_read") as api, \
             patch.dict("os.environ",{"V2_FORGEJO_ORIGIN":"https://codeberg.org"},clear=True):
            for p in ("codeberg","forgejo"):
                held=provider_check(p,codeberg_cooldown=1001,credential_statuses={"codeberg":"COOLDOWN_ACTIVE"})
                self.assertEqual(held["status"],"COOLDOWN_ACTIVE")
                self.assertEqual(held["retry_not_before"],1001)
                self.assertFalse(held["channel_search_verified"])
            reached=provider_check("codeberg",credential_statuses={"codeberg":"PUBLIC_ENDPOINT_VERIFIED"})
            self.assertEqual(reached["status"],"PUBLIC_ENDPOINT_VERIFIED")
            self.assertFalse(reached["configured_api_access_verified"])
            alias=provider_check("forgejo",credential_statuses={"codeberg":"PUBLIC_ENDPOINT_VERIFIED"})
            self.assertEqual(alias["status"],"CONFIGURED_ALIAS_HELD")
            check.assert_not_called()
            rf.assert_not_called()
            api.assert_not_called()

    def test_prior_checkpoint_marks_only_verified_main_ancestor_source_bytes(self):
        import hashlib, json, tempfile
        from pathlib import Path
        from unittest.mock import patch
        from v2.package_e_prior_checkpoint import main
        prior="a"*40; head="b"*40
        row=dict(head=prior,channel_discovery=False,playlist_modified=False,publication_authorized=False)
        source=b'{"readonly_setup_only":true}'
        baseline="6db9658330e74b321f7186790b833ed3632873af"
        responses=[
            {"workflow_runs":[{"id":123,"head_sha":prior,"head_branch":"main","event":"push","conclusion":"success"}]},
            {"head_sha":baseline,"head_branch":"main","event":"push","conclusion":"success"},
            {"status":"ahead"},{"artifacts":[]},{"status":"ahead"},
            {"artifacts":[{"name":"package-a-source-receipts","expired":False}]}
        ]
        with tempfile.TemporaryDirectory() as d:
            def download(args,timeout):
                folder=Path(args[-1]);folder.mkdir()
                (folder/"package-e-pagination.json").write_text(json.dumps(row))
                (folder/"source-live-receipt.json").write_bytes(source)
            env=dict(GITHUB_EVENT_NAME="push",GITHUB_REF="refs/heads/main",GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_SHA=head,RUNNER_TEMP=d)
            with patch.dict("os.environ",env,clear=True),patch("v2.package_e_prior_checkpoint.gh_json",side_effect=responses),patch("v2.package_e_prior_checkpoint.subprocess.check_call",side_effect=download):
                main()
            marker=json.loads((Path(d)/"package-e-prior/source-provenance.json").read_text())
            self.assertEqual(marker,dict(head=prior,run=123,sha256=hashlib.sha256(source).hexdigest()))
            folder=Path(d)/"package-e-prior"
            paginator=json.loads((folder/"pagination-provenance.json").read_text())
            self.assertEqual(paginator,dict(head=prior,run=123,sha256=hashlib.sha256((folder/"package-e-pagination.json").read_bytes()).hexdigest()))

    def test_catalogue_shared_host_backoff_and_bounded_retry(self):
        from urllib.error import HTTPError
        from unittest.mock import Mock
        from v2.source_live_readonly import catalogue_batch
        rows=[dict(id=str(i),connector="github-raw",url=f"https://raw.githubusercontent.com/reviewed/example/main/{i}.m3u") for i in range(3)]
        body=b'#EXTM3U\n#EXTINF:-1,Fixture\nhttps://fixture.invalid/live.m3u8\n'
        now=[100.0]; calls=[]
        def sleep(seconds): now[0]+=seconds
        def read(url, **kw):
            calls.append((url,now[0]))
            if len(calls)==1:
                raise HTTPError(url,503,"temporarily unavailable",{"Retry-After":"4"},None)
            if len(calls)==3:
                raise HTTPError(url,429,"rate limited",{"Retry-After":"60"},None)
            return "text/plain",body
        with patch("v2.source_live_readonly.allowed_source",return_value=True):
            result=catalogue_batch(rows,reader=read,sleeper=sleep,clock=lambda:now[0])
        self.assertEqual([r["status"] for r in result],["CATALOGUE_DOCUMENT_OBSERVED","HTTP_429","COOLDOWN_ACTIVE"])
        self.assertEqual(result[0]["http_attempts"],["HTTP_503","HTTP_200"])
        self.assertEqual(result[1]["retry_not_before"],164)
        self.assertEqual(calls,[(rows[0]["url"],100.0),(rows[0]["url"],104.0),(rows[1]["url"],104.0)])
        self.assertTrue(all(not r["distribution_rights_verified"] and not r["content_freshness_verified"] for r in result))

    def test_catalogue_long_maintenance_and_refusal_never_retry(self):
        from urllib.error import HTTPError
        from unittest.mock import Mock
        from v2.source_live_readonly import catalogue_batch
        rows=[dict(id=str(i),connector="github-raw",url=f"https://raw.githubusercontent.com/reviewed/example/main/{i}.m3u") for i in range(2)]
        sleeper=Mock()
        reader=Mock(side_effect=HTTPError(rows[0]["url"],503,"maintenance",{"Retry-After":"120"},None))
        with patch("v2.source_live_readonly.allowed_source",return_value=True):
            result=catalogue_batch(rows,reader=reader,sleeper=sleeper,clock=lambda:100.0)
        self.assertEqual([r["status"] for r in result],["HTTP_503","COOLDOWN_ACTIVE"])
        self.assertEqual(result[0]["retry_not_before"],220)
        reader.assert_called_once()
        sleeper.assert_not_called()
        reader=Mock(side_effect=HTTPError(rows[0]["url"],403,"refused",{},None))
        with patch("v2.source_live_readonly.allowed_source",return_value=True):
            result=catalogue_batch(rows[:1],reader=reader,sleeper=sleeper,clock=lambda:100.0)
        self.assertEqual(result[0]["status"],"HTTP_403")
        reader.assert_called_once()
        sleeper.assert_not_called()

class FixedPublicGitHeadTests(unittest.TestCase):
    def test_bounded_exact_advertisement_and_no_api_claim(self):
        from v2.source_public_git_heads import reviewed_public_git_head, ROUTES, MIME, LIMIT
        from v2.source_live_readonly import provider_check
        from v2.source_setup_contracts import neutral_observation
        from unittest.mock import Mock, patch
        def pkt(b): return ("%04x"%(len(b)+4)).encode()+b
        body=pkt(b"# service=git-upload-pack\n")+b"0000"+pkt(b"a"*40+b" HEAD\0symref=HEAD:refs/heads/master\n")+pkt(b"a"*40+b" refs/heads/master\n")+b"0000"
        for provider,(_,identity,endpoint) in ROUTES.items():
            reader=Mock(return_value=(MIME,body))
            row=reviewed_public_git_head(provider,read=reader)
            self.assertEqual(row["status"],"PUBLIC_GIT_HEAD_ADVERTISED")
            self.assertEqual(row["revision"],"a"*40)
            self.assertEqual(row["expected_identity"],identity)
            self.assertFalse(row["configured_api_access_verified"])
            self.assertFalse(row["repository_objects_fetched"])
            reader.assert_called_once_with(endpoint,max_bytes=LIMIT)
            with patch("v2.source_live_readonly.check_provider") as fallback:
                observed=provider_check(provider,grouped_setup_receipts={provider:row})
            fallback.assert_not_called()
            self.assertEqual(observed["scope"],"fixed_public_git_head_advertisement")
            self.assertFalse(observed["channel_search_verified"])
            self.assertFalse(observed["configured_api_access_verified"])
            forged=dict(row,revision="0"*40)
            self.assertEqual(provider_check(provider,grouped_setup_receipts={provider:forged})["status"],"UNVERIFIED_RESPONSE")
            reader.reset_mock()
            self.assertEqual(neutral_observation(provider,reader,lambda:100)["status"],"PUBLIC_GIT_HEAD_ADVERTISED")
            reader.assert_called_once_with(endpoint,max_bytes=LIMIT)
            self.assertNotEqual(reviewed_public_git_head(provider,read=lambda *_a,**_k:("text/html",body))["status"],"PUBLIC_GIT_HEAD_ADVERTISED")
            self.assertNotEqual(reviewed_public_git_head(provider,read=lambda *_a,**_k:(MIME,body[:-2]))["status"],"PUBLIC_GIT_HEAD_ADVERTISED")

    def test_cooldown_prevents_second_request(self):
        from v2.source_public_git_heads import reviewed_public_git_head, ROUTES
        from unittest.mock import Mock
        from urllib.error import HTTPError
        for provider,(_,_,endpoint) in ROUTES.items():
            reader=Mock(side_effect=HTTPError(endpoint,429,"limited",{"Retry-After":"120"},None))
            row=reviewed_public_git_head(provider,read=reader,clock=lambda:1798201400)
            self.assertEqual(row["status"],"HTTP_429")
            self.assertEqual(row["retry_not_before"],1798201520)
            reader.assert_called_once()
            reader.reset_mock()
            self.assertEqual(reviewed_public_git_head(provider,read=reader,cooldown=1798201520,clock=lambda:1798201400)["status"],"COOLDOWN_ACTIVE")
            reader.assert_not_called()
