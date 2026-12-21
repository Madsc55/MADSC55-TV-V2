import json
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError
from v2.package2_provider_routing import capability_plan, search_metadata, configured_candidates
from v2.package2_connectors import registry
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA

ENV=dict(GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_REF="refs/heads/main",GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",GITHUB_TRIGGERING_ACTOR="Madsc55")
STATE={"owner_system_first_plan_20261208":dict(channel_search_enabled=True,section2_enabled=True,owner_section2_authorized=True,owner_authorized_package=7,scheduler_enabled=False)}
def playlist(url):
    return ('#EXTM3U\n#EXTINF:-1 tvg-country="TR",Türk Fixture\n'+url+'\n').encode()

class ProviderRoutingTests(unittest.TestCase):
    def test_safe_transport_rejections_and_maintenance_cooldown(self):
        from v2.package2_provider_routing import paginated_metadata
        from v2.shared_url_safe_probe import SafeFetchError
        from urllib.error import HTTPError
        env=dict(ENV,GITHUB_READ_API_TOKEN="fixture")
        for route in (search_metadata,paginated_metadata):
            with self.subTest(route=route.__name__):
                read=Mock(side_effect=SafeFetchError("DNS_UNVERIFIED"))
                report=route("github","TR M3U8",env,STATE,cooldowns={},read=read)
                self.assertEqual(report["status"],"TRANSPORT_INCOMPLETE")
                self.assertEqual(report["rows"],[])
                cooldown={}
                read=Mock(side_effect=HTTPError("https://api.github.com/",503,"service",{"Retry-After":"180"},None))
                report=route("github","TR M3U8",env,STATE,cooldowns=cooldown,clock=lambda:100,read=read)
                self.assertEqual(report["status"],"HTTP_503")
                self.assertEqual(cooldown["github"],280)
                held=route("github","TR M3U8",env,STATE,cooldowns=cooldown,clock=lambda:101,read=read)
                self.assertEqual(held["status"],"COOLDOWN_ACTIVE")
                read.assert_called_once()

    def test_inventory(self):
        plan=capability_plan()
        self.assertEqual(set(plan),set(registry()))
        self.assertEqual({row["item"] for row in plan.values()},set(range(13,28)))
        self.assertEqual(plan["pagure"]["mode"],"RETIRED")
        self.assertTrue(all(not row["live_verified"] for row in plan.values()))

    def test_lock_and_missing_token_before_io(self):
        read=Mock()
        with self.assertRaises(ValueError):
            search_metadata("github","TR M3U8",ENV,STATE,cooldowns={},read=read)
        held={"owner_system_first_plan_20261208":dict(STATE["owner_system_first_plan_20261208"],section2_enabled=False)}
        with self.assertRaises(ValueError):
            search_metadata("github","TR M3U8",dict(ENV,GITHUB_READ_API_TOKEN="fixture"),held,cooldowns={},read=read)
        read.assert_not_called()

    def test_scoped_forge_and_rate_limit(self):
        env=dict(ENV,GITEA_READ_API_TOKEN="fixture")
        read=Mock(return_value=b'{"ok":true,"data":[{"private":false,"archived":false},{"private":true}]}')
        result=search_metadata("gitea","TR M3U8",env,STATE,cooldowns={},read=read)
        self.assertEqual(len(result["rows"]),1)
        self.assertTrue(read.call_args.args[0].startswith("https://gitea.com/api/v1/repos/search?"))
        self.assertFalse(result["publication_allowed"])
        cooldown={}
        read=Mock(side_effect=HTTPError("https://gitea.com/",429,"rate",{"Retry-After":"120"},None))
        self.assertEqual(search_metadata("gitea","TR M3U8",env,STATE,cooldowns=cooldown,clock=lambda:100,read=read)["status"],"RATE_LIMITED")
        self.assertEqual(search_metadata("gitea","TR M3U8",env,STATE,cooldowns=cooldown,clock=lambda:101,read=read)["status"],"COOLDOWN_ACTIVE")
        self.assertEqual(read.call_count,1)

    def test_reviewed_catalogue_pipeline(self):
        secret="offline-provider-routing-fixture"
        a,b=[encrypt(json.dumps({"schema":schema,"entries":{}}).encode(),secret) for schema in (1,SCHEMA)]
        main=playlist("https://example.invalid/main")
        backup=playlist("https://example.invalid/backup")
        source=playlist("https://EXAMPLE.invalid:443/backup")+playlist("https://example.invalid/backup?program=2")
        read=Mock(return_value=source)
        args=dict(deleted=a,dedup=b,secret=secret,env=ENV,state=STATE,cooldowns={},reader=read,decisions={})
        self.assertEqual([x["url"] for x in configured_candidates("github-pages","https://fixture.github.io/list.m3u","TR",main,backup,**args)],["https://example.invalid/backup?program=2"])
        read.reset_mock()
        with self.assertRaises(ValueError):
            configured_candidates("github-pages","https://fixture.github.io/list.m3u","TR",main,None,**args)
        with self.assertRaisesRegex(ValueError, "Incomplete exclusion inventory"):
            configured_candidates("github-pages","https://fixture.github.io/list.m3u","TR",
                                  main, backup + b"#EXTINF:-1,Missing address\n", **args)
        read.assert_not_called()

    def test_pagination_bound_and_public_only(self):
        from v2.package2_provider_routing import paginated_metadata
        env=dict(ENV,GITHUB_READ_API_TOKEN="fixture")
        page=[dict(id=i,private=False,archived=False,disabled=False) for i in range(50)]
        second=[dict(id=50,private=False,archived=False,disabled=False),dict(id=51,private=True)]
        read=Mock(side_effect=[json.dumps(dict(incomplete_results=False,items=page)).encode(),json.dumps(dict(incomplete_results=False,items=second)).encode()])
        result=paginated_metadata("github","TR M3U8",env,STATE,cooldowns={},read=read)
        self.assertTrue(result["pagination_complete"])
        self.assertEqual(len(result["rows"]),51)
        self.assertIn("page=2",read.call_args.args[0])
        read=Mock(return_value=json.dumps(dict(incomplete_results=False,items=page)).encode())
        result=paginated_metadata("github","TR M3U8",env,STATE,cooldowns={},max_pages=1,read=read)
        self.assertFalse(result["pagination_complete"])
        self.assertEqual(result["rows"],[])

    def test_reviewed_gist_and_snippet_token_boundary(self):
        from v2.package2_provider_routing import reviewed_snippet
        read=Mock(return_value=b'{"id":"abc123","public":true,"files":{}}')
        self.assertEqual(reviewed_snippet("gist","abc123",ENV,STATE,read=read)["status"],"PUBLIC_IDENTITY_ONLY")
        self.assertEqual(read.call_args.args[1],{})
        read.reset_mock()
        with self.assertRaises(ValueError):
            reviewed_snippet("gitlab-snippets","123",ENV,STATE,read=read)
        read.assert_not_called()

    def test_codeberg_cooldown_expires_and_transport_failure_is_incomplete(self):
        env=dict(ENV,CODEBERG_READ_API_TOKEN="fixture")
        cooldown={}
        read=Mock(side_effect=[HTTPError("https://codeberg.org/",429,"rate",{"Retry-After":"120"},None),b'{"ok":true,"data":[]}',TimeoutError()])
        self.assertEqual(search_metadata("codeberg","TR M3U8",env,STATE,cooldowns=cooldown,clock=lambda:100,read=read)["status"],"RATE_LIMITED")
        self.assertEqual(search_metadata("codeberg","TR M3U8",env,STATE,cooldowns=cooldown,clock=lambda:101,read=read)["status"],"COOLDOWN_ACTIVE")
        self.assertEqual(search_metadata("codeberg","TR M3U8",env,STATE,cooldowns=cooldown,clock=lambda:10000,read=read)["status"],"METADATA_PAGE_ONLY")
        self.assertEqual(search_metadata("codeberg","TR M3U8",env,STATE,cooldowns=cooldown,clock=lambda:10001,read=read)["status"],"TRANSPORT_INCOMPLETE")
        self.assertEqual(read.call_count,3)

    def test_search_error_or_duplicate_envelope_never_certifies_access(self):
        from v2.package_a_credentials import credential_receipt
        from v2.package2_provider_routing import paginated_metadata
        env = dict(ENV, BRAVE_SEARCH_API_KEY="fixture", YOUTUBE_DATA_API_KEY="fixture",
                   GOOGLE_CUSTOM_SEARCH_API_KEY="fixture", GOOGLE_CUSTOM_SEARCH_ENGINE_ID="fixture",
                   V2_SEARXNG_ORIGIN="https://search.example.invalid")
        fixtures = {
            "brave-search": b'{"web":{"results":[]},"error":{}}',
            "youtube": b'{"items":[],"items":[]}',
            "google-custom-search": b'{"items":[],"queries":{},"errors":[]}',
            "searxng": b'{"results":[],"error":{}}',
        }
        for provider, body in fixtures.items():
            with self.subTest(provider=provider):
                read = Mock(return_value=body)
                with self.assertRaisesRegex(ValueError, "API"):
                    search_metadata(provider,"TR M3U8",env,STATE,cooldowns={},read=read)
                if provider != "searxng":
                    with self.assertRaisesRegex(ValueError, "API"):
                        paginated_metadata(provider,"TR M3U8",env,STATE,cooldowns={},read=read)
        ambiguous = b'{"web":{"results":[{"url":"https://docs.example.invalid"}]},"web":{"results":[{"url":"https://docs.example.invalid"}]}}'
        self.assertEqual(credential_receipt("brave-search",env,Mock(return_value=ambiguous))["status"],
                         "UNVERIFIED_RESPONSE")

    def test_youtube_key_not_in_url(self):
        read=Mock(return_value=b'{"items":[]}')
        search_metadata("youtube","TR M3U8",dict(ENV,YOUTUBE_DATA_API_KEY="fixture-secret"),STATE,cooldowns={},read=read)
        self.assertNotIn("fixture-secret",read.call_args.args[0])
        self.assertEqual(read.call_args.args[1]["X-Goog-Api-Key"],"fixture-secret")

    def test_pagination_discards_partial_transport_results(self):
        from v2.package2_provider_routing import paginated_metadata
        page=[dict(id=i,private=False,archived=False,disabled=False) for i in range(50)]
        read=Mock(side_effect=[json.dumps(dict(incomplete_results=False,items=page)).encode(),TimeoutError()])
        result=paginated_metadata("github","TR M3U8",dict(ENV,GITHUB_READ_API_TOKEN="fixture"),STATE,cooldowns={},read=read)
        self.assertEqual(result["status"],"TRANSPORT_INCOMPLETE")
        self.assertEqual(result["rows"],[])
        self.assertFalse(result["publication_allowed"])

    def test_all_provider_search_routes_hold_before_io(self):
        from v2.package2_provider_routing import paginated_metadata, reviewed_snippet
        held={"owner_system_first_plan_20261208":dict(STATE["owner_system_first_plan_20261208"],section2_enabled=False)}
        read=Mock()
        for provider in registry():
            for route in (search_metadata,paginated_metadata):
                with self.subTest(provider=provider,route=route.__name__),self.assertRaises(ValueError):
                    route(provider,"TR M3U8",ENV,held,cooldowns={},read=read)
            with self.assertRaises(ValueError):
                reviewed_snippet(provider,"123",ENV,held,read=read)
        read.assert_not_called()

    def test_gitee_authenticated_pagination_keeps_target_query(self):
        from urllib.parse import urlsplit, parse_qs
        from v2.package2_provider_routing import paginated_metadata
        read=Mock(return_value=b'[]')
        result=paginated_metadata("gitee","TR M3U8",dict(ENV,GITEE_READ_API_TOKEN="fixture"),STATE,cooldowns={},read=read)
        params=parse_qs(urlsplit(read.call_args.args[0]).query)
        self.assertEqual(params["q"],["TR M3U8"])
        self.assertEqual(params["per_page"],["50"])
        self.assertTrue(result["pagination_complete"])
        self.assertFalse(result["publication_allowed"])

    def test_youtube_repeated_cursor_does_not_certify_coverage(self):
        from v2.package2_provider_routing import paginated_metadata
        docs=[{"items":[],"nextPageToken":c} for c in ("a","b","a")]
        read=Mock(side_effect=[json.dumps(d).encode() for d in docs])
        result=paginated_metadata("youtube","TR M3U8",dict(ENV,YOUTUBE_DATA_API_KEY="fixture"),STATE,cooldowns={},read=read)
        self.assertEqual(result["status"],"METADATA_PAGES_PARTIAL")
        self.assertEqual(result["rows"],[])
        self.assertEqual(read.call_count,3)

    def test_permanent_decision_blocks_reviewed_catalogue_alias(self):
        from v2.shared_url_identity import url_hashes
        secret="offline-decision-routing"
        a,b=[encrypt(json.dumps({"schema":schema,"entries":{}}).encode(),secret) for schema in (1,SCHEMA)]
        main=playlist("https://example.invalid/main")
        backup=playlist("https://example.invalid/backup")
        source=playlist("https://EXAMPLE.invalid:443/rejected")
        read=Mock(return_value=source)
        decisions={h:"REJECT" for h in url_hashes("https://example.invalid/rejected")}
        args=dict(deleted=a,dedup=b,secret=secret,env=ENV,state=STATE,cooldowns={},reader=read)
        self.assertEqual(configured_candidates("github-pages","https://fixture.github.io/list.m3u","TR",main,backup,decisions=decisions,**args),[])
        read.reset_mock()
        with self.assertRaises(ValueError):
            configured_candidates("github-pages","https://fixture.github.io/list.m3u","TR",main,backup,decisions={"bad":"REJECT"},**args)
        read.assert_not_called()

    def test_common_metadata_complete_pages_and_unavailable_route(self):
        from v2.package3_common_engine import reviewed_metadata
        env=dict(ENV,GITHUB_READ_API_TOKEN="fixture")
        first=[dict(id=i,private=False,archived=False,disabled=False) for i in range(50)]
        second=[dict(id=50,private=False,archived=False,disabled=False)]
        read=Mock(side_effect=[json.dumps(dict(incomplete_results=False,items=first)).encode(),
                               json.dumps(dict(incomplete_results=False,items=second)).encode()])
        result=reviewed_metadata("github","TR M3U8",env,STATE,cooldowns={},read=read,complete_pages=True)
        self.assertTrue(result["pagination_complete"])
        self.assertEqual(len(result["rows"]),51)
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["channel_acceptance"])
        read.reset_mock()
        result=reviewed_metadata("gist","abc123",env,STATE,cooldowns={},read=read,complete_pages=True)
        self.assertEqual(result["status"],"PAGINATION_UNAVAILABLE")
        self.assertEqual(result["rows"],[])
        read.assert_not_called()
        held={"owner_system_first_plan_20261208":dict(STATE["owner_system_first_plan_20261208"],section2_enabled=False)}
        with self.assertRaises(ValueError):
            reviewed_metadata("github","TR M3U8",env,held,cooldowns={},read=read,complete_pages=True)
        read.assert_not_called()

    def test_access_inventory_distinguishes_configuration_and_public_routes(self):
        plan=capability_plan()
        self.assertEqual(plan["brave-search"]["access"],"PRIVATE_CONFIGURATION_REQUIRED")
        self.assertEqual(plan["internet-archive"]["access"],"PUBLIC_METADATA")
        self.assertEqual(plan["github-pages"]["access"],"APPROVED_CATALOGUE_REQUIRED")
        self.assertEqual(plan["searxng"]["access"],"REVIEWED_INSTANCE_REQUIRED")
        self.assertEqual(plan["pagure"]["access"],"RETIRED")
        self.assertEqual(plan["google-custom-search"]["required_keys"],
                         ("GOOGLE_CUSTOM_SEARCH_API_KEY","GOOGLE_CUSTOM_SEARCH_ENGINE_ID"))

    def test_common_route_rejects_short_page_with_larger_advertised_total(self):
        from v2.package3_common_engine import reviewed_metadata
        row=dict(id=1,private=False,archived=False,disabled=False)
        read=Mock(return_value=json.dumps(dict(incomplete_results=False,total_count=80,items=[row])).encode())
        result=reviewed_metadata("github","TR M3U8",dict(ENV,GITHUB_READ_API_TOKEN="fixture"),
                                 STATE,cooldowns={},read=read,complete_pages=True)
        self.assertFalse(result["pagination_complete"])
        self.assertEqual(result["rows"],[])
        self.assertFalse(result["publication_allowed"])
        self.assertEqual(result["source_access"],"PRIVATE_CONFIGURATION_REQUIRED")
        read.assert_called_once()

    def test_archive_missing_total_or_repeated_identity_is_partial(self):
        from v2.package2_provider_routing import paginated_metadata
        from unittest.mock import Mock
        for doc in ({"response":{"docs":[{"identifier":"fixture","mediatype":"collection"}]}},
                    {"response":{"numFound":2,"docs":[{"identifier":"fixture","mediatype":"collection"},
                                                      {"identifier":"fixture","mediatype":"collection","title":"changed"}]}}):
            read=Mock(return_value=json.dumps(doc).encode())
            result=paginated_metadata("internet-archive","TR M3U8",ENV,STATE,cooldowns={},read=read)
            self.assertFalse(result["pagination_complete"])
            self.assertEqual(result["rows"],[])

    def test_gitee_repeat_id_with_changed_fields_is_partial(self):
        from v2.package2_provider_routing import paginated_metadata
        rows=[dict(id=i,full_name="fixture/repo"+str(i),private=False,public=True) for i in range(1,51)]
        second=[dict(rows[0],description="changed")]
        read=Mock(side_effect=[json.dumps(rows).encode(),json.dumps(second).encode()])
        result=paginated_metadata("gitee","TR M3U8",dict(ENV,GITEE_READ_API_TOKEN="fixture"),STATE,cooldowns={},read=read)
        self.assertFalse(result["pagination_complete"])
        self.assertEqual(result["rows"],[])

    def test_public_archive_metadata_common_route(self):
        from v2.package3_common_engine import reviewed_metadata
        read=Mock(return_value=b'{"response":{"numFound":1,"docs":[{"identifier":"fixture","mediatype":"collection"}]}}')
        result=reviewed_metadata("internet-archive","TR M3U8",ENV,STATE,cooldowns={},read=read,complete_pages=True)
        self.assertTrue(result["pagination_complete"])
        self.assertEqual(result["source_access"],"PUBLIC_METADATA")
        self.assertEqual(read.call_args.args[1],{})
        self.assertFalse(result["channel_acceptance"])

    def test_catalogue_access_inventory_complete_and_no_false_acceptance(self):
        from pathlib import Path
        from v2.discover import validate_sources
        from v2.package3_common_engine import reviewed_provider_inventory
        config=Path(__file__).parent/"config"
        inventory=json.loads((config/"catalogue_access_inventory.json").read_text())
        sources=json.loads((config/"sources.json").read_text())["sources"]
        aliases = inventory["catalogue_aliases"]
        self.assertEqual(aliases, {"iptv-org-gitlab-tur":"iptv-org-tur-language", "iptv-org-gitlab-tr":"iptv-org-tr"})
        self.assertEqual([r for r in inventory["catalogues"] if r["id"] not in aliases], sources)
        self.assertEqual(len(validate_sources(sources)),37)
        self.assertEqual(len(inventory["catalogues"]),39)
        for alias, canonical in aliases.items():
            self.assertEqual(inventory["readonly_catalogue_dispositions"][alias], "PASSIVE_ALIAS")
            self.assertIn(canonical, {r["id"] for r in sources})
            self.assertNotIn(alias, {r["id"] for r in sources})
        from v2.paket4_sources import PUBLIC_LIST_DOCUMENTS
        for country in ('tm','kz','uz','kg'):
            row=next(x for x in sources if x['id']=='iptv-org-'+country)
            self.assertIn(row['url'],PUBLIC_LIST_DOCUMENTS)
            self.assertEqual(row['scope'],country.upper())
        rows={r["provider"]:r for r in inventory["providers"]}
        self.assertEqual(len(rows),44)
        self.assertEqual(set(rows),set(registry()))
        self.assertFalse(inventory["external_acceptance"])
        runtime=reviewed_provider_inventory(sources,{}, {})
        for provider,row in rows.items():
            self.assertEqual([i for i in row["catalogues"] if i not in aliases],runtime[provider]["catalogues"])
            self.assertFalse(row["live_verified"])
            self.assertFalse(runtime[provider]["publication_allowed"])
            if runtime[provider]["required_keys"]:
                self.assertEqual(row["status"],"API Anahtarı Bekliyor")
                self.assertEqual(row["required_configuration"],list(runtime[provider]["required_keys"]))

    def test_pagination_rejects_changed_or_disappearing_total(self):
        from v2.package2_provider_routing import paginated_metadata
        env=dict(ENV,GITHUB_READ_API_TOKEN="fixture")
        first=[dict(id=i,private=False,archived=False,disabled=False) for i in range(50)]
        second=[dict(id=50,private=False,archived=False,disabled=False)]
        for metadata in ({"total_count":51}, {}):
            read=Mock(side_effect=[
                json.dumps(dict(incomplete_results=False,total_count=80,items=first)).encode(),
                json.dumps(dict(incomplete_results=False,items=second,**metadata)).encode()])
            result=paginated_metadata("github","TR M3U8",env,STATE,cooldowns={},read=read)
            self.assertFalse(result["pagination_complete"])
            self.assertEqual(result["rows"],[])
            self.assertFalse(result["publication_allowed"])

    def test_explicit_external_acceptance_statuses(self):
        from pathlib import Path
        from v2.source_metadata_adapters import CATALOGUE_REPOSITORIES
        inventory=json.loads((Path(__file__).parent/"config/catalogue_access_inventory.json").read_text())
        plan=capability_plan()
        for row in inventory["providers"]:
            provider=row["provider"]
            if row["required_configuration"]:
                self.assertEqual(row["acceptance_status"],"API Anahtarı / Canlı Kabul Bekliyor")
            if plan[provider]["required_keys"]:
                self.assertEqual(plan[provider]["acceptance_status"],row["acceptance_status"])
            if provider in ("legal-iptv","sphinxroot-iptv"):
                self.assertEqual(row["identity_endpoint"],"https://api.github.com/repos/"+CATALOGUE_REPOSITORIES[provider])
                self.assertFalse(row["live_verified"])
        self.assertEqual(inventory["country_coverage"]["CY_NORTH"]["scope"],"CY-NORTH")
        self.assertTrue(all(not row["live_verified"] for row in inventory["country_coverage"].values()))


    def test_bitbucket_reviewed_repository_identity(self):
        from v2.package2_provider_routing import reviewed_repository_identity
        identity="fixture/public-repo"
        doc=dict(full_name=identity,is_private=False,type="repository",uuid="{fixture}")
        read=Mock(return_value=json.dumps(doc).encode())
        result=reviewed_repository_identity("bitbucket",identity,ENV,STATE,read=read)
        self.assertEqual(result["status"],"PUBLIC_IDENTITY_ONLY")
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["channel_acceptance"])
        self.assertTrue(read.call_args.args[0].startswith("https://api.bitbucket.org/2.0/repositories/fixture/public-repo"))
        for bad in (dict(doc,is_private=True),dict(doc,full_name="other/repo")):
            with self.assertRaises(ValueError):
                reviewed_repository_identity("bitbucket",identity,ENV,STATE,read=Mock(return_value=json.dumps(bad).encode()))
        held={"owner_system_first_plan_20261208":dict(STATE["owner_system_first_plan_20261208"],section2_enabled=False)}
        read.reset_mock()
        with self.assertRaises(ValueError):
            reviewed_repository_identity("bitbucket",identity,ENV,held,read=read)
        read.assert_not_called()

    def test_existing_catalogue_cy_tur_scope_regression(self):
        from pathlib import Path
        from v2.discover import candidate_pool
        sources=json.loads((Path(__file__).parent/"config/sources.json").read_text())["sources"]
        self.assertEqual(len(sources),37)
        cy = next(r for r in sources if r["id"] == "iptv-org-cy-turkish-filtered")
        self.assertEqual(cy["url"], "https://iptv-org.github.io/iptv/countries/cy.m3u")
        self.assertEqual(cy["scope"], "world")
        self.assertFalse(cy["independent_cy_north"])
        scopes={s["id"]:s["scope"] for s in sources}
        def row(name,country,lang,path,extra=""):
            return '#EXTINF:-1 tvg-country="'+country+'" tvg-language="'+lang+'" '+extra+','+name+'\nhttps://example.invalid/'+path+'\n'
        text="#EXTM3U\n"+row("Fixture KKTC TV","CY","tur","north")+row("Foreign TV","CY","ell","south")+row("Unknown TV","CY","","unknown")+row("Fixture KKTC Radyo","CY","tur","radio")+row("Fixture KKTC TV","CY","tur","encrypted",'drm="true"')
        live="#EXTM3U\n"
        for source in ("iptv-org","iptv-org-tur-language","iptv-org-cy-turkish-filtered"):
            pool,_=candidate_pool([(source,text)],live,scopes,blocked=set(),backup_text=live)
            self.assertEqual([x["url"] for x in pool],["https://example.invalid/north"])


    def test_fixed_catalogue_and_forge_identity_adapters(self):
        from v2.package2_provider_routing import reviewed_repository_identity
        from v2.source_metadata_adapters import CATALOGUE_REPOSITORIES, CATALOGUE_REPOSITORY_IDS
        for provider, identifier in CATALOGUE_REPOSITORIES.items():
            doc=dict(full_name=identifier,private=False,visibility="public",archived=False,disabled=False,id=CATALOGUE_REPOSITORY_IDS.get(provider,1))
            read=Mock(return_value=json.dumps(doc).encode())
            result=reviewed_repository_identity(provider,identifier,ENV,STATE,read=read)
            self.assertFalse(result["publication_allowed"])
            self.assertEqual(result["identifier"],identifier)
            self.assertEqual(result["status"],"PUBLIC_IDENTITY_ONLY" if provider in CATALOGUE_REPOSITORY_IDS else "METADATA_IDENTITY_UNPINNED")
            if provider in CATALOGUE_REPOSITORY_IDS:
                with self.assertRaises(ValueError):
                    reviewed_repository_identity(provider,identifier,ENV,STATE,read=Mock(return_value=json.dumps(dict(doc,id=1)).encode()))
            read.reset_mock()
            with self.assertRaises(ValueError):
                reviewed_repository_identity(provider,"other/repo",ENV,STATE,read=read)
            read.assert_not_called()
        for provider in ("codeberg","gitea","disroot"):
            doc=dict(full_name="fixture/repo",private=False,archived=False,id=1)
            read=Mock(return_value=json.dumps(doc).encode())
            result=reviewed_repository_identity(provider,"fixture/repo",ENV,STATE,read=read)
            self.assertFalse(result["channel_acceptance"])
            with self.assertRaises(ValueError):
                reviewed_repository_identity(provider,"fixture/repo",ENV,STATE,read=Mock(return_value=json.dumps(dict(doc,private=True)).encode()))


    def test_google_bounded_pagination(self):
        from v2.package2_provider_routing import paginated_metadata
        env=dict(ENV,GOOGLE_CUSTOM_SEARCH_API_KEY="fixture",GOOGLE_CUSTOM_SEARCH_ENGINE_ID="fixture")
        first=dict(queries={"nextPage":[{"startIndex":11}]},searchInformation={"totalResults":"11"},
                   items=[{"link":"https://example.invalid/"+str(i)} for i in range(10)])
        last=dict(queries={},searchInformation={"totalResults":"11"},items=[{"link":"https://example.invalid/10"}])
        read=Mock(side_effect=[json.dumps(x).encode() for x in (first,last)])
        result=paginated_metadata("google-custom-search","TR M3U8",env,STATE,cooldowns={},read=read)
        self.assertTrue(result["pagination_complete"])
        self.assertEqual(len(result["rows"]),11)
        self.assertFalse(result["publication_allowed"])
        self.assertIn("start=11",read.call_args.args[0])
        self.assertNotIn("key=fixture",read.call_args.args[0])
        for bad in (dict(first,queries={"nextPage":[{"startIndex":99}]}),dict(first,queries={})):
            read=Mock(return_value=json.dumps(bad).encode())
            result=paginated_metadata("google-custom-search","TR M3U8",env,STATE,cooldowns={},read=read)
            self.assertFalse(result["pagination_complete"])
            self.assertEqual(result["rows"],[])
            self.assertEqual(read.call_count,1)

    def test_additional_repository_identity_routes(self):
        from v2.package2_provider_routing import reviewed_repository_identity
        env=dict(ENV,GITLAB_READ_API_TOKEN="fixture",FRAMAGIT_READ_API_TOKEN="fixture",
                 GITGUD_READ_API_TOKEN="fixture",V2_FORGEJO_ORIGIN="https://forge.example.invalid")
        identity="fixture/repo"
        gitlab=dict(path_with_namespace=identity,visibility="public",archived=False,id=1)
        for provider in ("gitlab","framagit","gitgud"):
            read=Mock(return_value=json.dumps(gitlab).encode())
            result=reviewed_repository_identity(provider,identity,env,STATE,read=read)
            self.assertEqual(result["identifier"],identity)
            self.assertFalse(result["publication_allowed"])
            self.assertIn("fixture%2Frepo",read.call_args.args[0])
            self.assertEqual(read.call_args.args[1]["PRIVATE-TOKEN"],"fixture")
        for provider,doc in (
            ("forgejo",dict(full_name=identity,private=False,archived=False,id=1)),
            ("gitee",dict(full_name=identity,private=False,public=True,id=1)),
            ("hugging-face",dict(id=identity,private=False,gated=False))):
            read=Mock(return_value=json.dumps(doc).encode())
            result=reviewed_repository_identity(provider,identity,env,STATE,read=read)
            self.assertEqual(result["identifier"],identity)
            self.assertFalse(result["channel_acceptance"])
            with self.assertRaises(ValueError):
                reviewed_repository_identity(provider,identity,env,STATE,read=Mock(return_value=json.dumps(dict(doc,private=True)).encode()))


    def test_collection_and_github_identity_routes(self):
        from v2.package2_provider_routing import reviewed_collection_identity, reviewed_repository_identity
        identity="fixture/repo"
        doc=dict(full_name=identity,private=False,visibility="public",archived=False,disabled=False,id=1)
        result=reviewed_repository_identity("github",identity,ENV,STATE,read=Mock(return_value=json.dumps(doc).encode()))
        self.assertEqual(result["identifier"],identity)
        self.assertFalse(result["publication_allowed"])
        for provider,identifier,doc in (
            ("internet-archive","fixture",{"metadata":{"identifier":"fixture","mediatype":"collection"}}),
            ("launchpad","https://api.launchpad.net/1.0/ubuntu",{"self_link":"https://api.launchpad.net/1.0/ubuntu","name":"ubuntu","resource_type_link":"https://api.launchpad.net/1.0/#distribution"})):
            result=reviewed_collection_identity(provider,identifier,ENV,STATE,read=Mock(return_value=json.dumps(doc).encode()))
            self.assertEqual(result["identifier"],identifier)
            self.assertFalse(result["channel_acceptance"])

    def test_direct_provider_contracts(self):
        from v2.package2_provider_routing import reviewed_source_contract, DIRECT_ONLY, INSTANCE
        from v2.package2_connectors import registry
        for provider in DIRECT_ONLY:
            target=registry()[provider]["target"]
            env=dict(ENV)
            if provider in INSTANCE:
                target="fixture.example.invalid"
                env["V2_"+provider.upper().replace("-","_")+"_ORIGIN"]="https://"+target
            target=target.replace("*.","fixture.")
            url="https://"+target+"/list.m3u"
            row=dict(id=provider,kind="m3u",scope="TR",url=url)
            approved={provider:row}
            result=reviewed_source_contract(provider,url,approved,env)
            self.assertFalse(result["live_verified"])
            self.assertFalse(result["publication_allowed"])
            with self.assertRaises(ValueError):
                reviewed_source_contract(provider,url+"?changed=1",approved,env)
            with self.assertRaises(ValueError):
                reviewed_source_contract(provider,url,{},env)



class HuggingFacePaginationTests(unittest.TestCase):
    def test_scoped_link_continuation_and_terminal_page(self):
        from v2.package2_provider_routing import paginated_metadata
        next_url="https://huggingface.co/api/datasets?search=TR+M3U8&limit=50&cursor=fixture"
        first=[dict(id="public/one",private=False,gated=False),
               dict(id="private/one",private=True,gated=False)]
        second=[dict(id="public/two",private=False,gated=False),
                dict(id="gated/two",private=False,gated=True)]
        read=Mock(side_effect=[(json.dumps(first).encode(),{"link":f'<{next_url}>; rel="next"'}),
                               (json.dumps(second).encode(),{})])
        result=paginated_metadata("hugging-face","TR M3U8",ENV,STATE,cooldowns={},read=read)
        self.assertTrue(result["pagination_complete"])
        self.assertEqual([row["id"] for row in result["rows"]],["public/one","public/two"])
        read.assert_called_with(next_url,{},with_headers=True)
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["channel_acceptance"])

    def test_unsafe_cursor_and_page_budget_never_accept_partial(self):
        from v2.package2_provider_routing import paginated_metadata
        body=b'[{"id":"fixture","private":false,"gated":false}]'
        for url in ("https://other.invalid/api/datasets?search=TR+M3U8&limit=50&cursor=x",
                    "https://huggingface.co/api/datasets?search=other&limit=50&cursor=x",
                    "https://huggingface.co/api/datasets?search=TR+M3U8&limit=50&cursor=x"):
            read=Mock(return_value=(body,{"link":f'<{url}>; rel="next"'}))
            result=paginated_metadata("hugging-face","TR M3U8",ENV,STATE,cooldowns={},
                                      read=read,max_pages=1 if "cursor=x" in url and "search=TR" in url and "huggingface.co" in url else 3)
            self.assertFalse(result["pagination_complete"])
            self.assertEqual(result["rows"],[])
            read.assert_called_once()

    def test_repeated_cursor_rejected(self):
        from v2.package2_provider_routing import paginated_metadata
        link='<https://huggingface.co/api/datasets?search=TR+M3U8&limit=50&cursor=x>; rel="next"'
        read=Mock(side_effect=[(b'[{"id":"a","private":false,"gated":false}]',{"link":link}),
                               (b'[{"id":"b","private":false,"gated":false}]',{"link":link})])
        result=paginated_metadata("hugging-face","TR M3U8",ENV,STATE,cooldowns={},read=read)
        self.assertFalse(result["pagination_complete"])
        self.assertEqual(result["rows"],[])
        self.assertEqual(read.call_count,2)
