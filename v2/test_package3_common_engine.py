import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError
import socket
import json
from unittest.mock import patch
from v2.package3_common_engine import run_catalogues, failure, load_decisions
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.shared_url_identity import url_hashes

SECRET = "offline-common-engine-fixture"
SOURCES = [{"id": "a", "url": "https://example.invalid/a.m3u", "scope": "TR"},
           {"id": "b", "url": "https://example.invalid/b.m3u", "scope": "TR"}]
TEXT = '#EXTM3U\n#EXTINF:-1 tvg-country="TR",Türk Fixture\nhttps://example.invalid/live\n'
RAW = TEXT.replace("/live", "/existing-main").encode()


class CommonEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "common-discovery.enc"
        self.deleted, self.dedup = [encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), SECRET)
                                    for schema in (1, SCHEMA)]

    def run_engine(self, adapters, **kwargs):
        options = dict(deleted=self.deleted, dedup=self.dedup, secret=SECRET,
                       checkpoint=self.path, decisions={}, backup_raw=TEXT.replace("/live", "/backup").encode(), clock=lambda: 100, sleep=lambda _: None)
        options.update(kwargs)
        return run_catalogues(SOURCES, adapters, RAW, **options)

    def test_resume_and_normalized_pool(self):
        calls = []
        def reader(source):
            calls.append(source["id"])
            return TEXT
        adapters = dict(a=reader, b=reader)
        result = self.run_engine(adapters)
        self.assertEqual(len(result["candidates"]), 1)
        self.assertEqual(result["status"], "METADATA_COMPLETE")
        self.assertEqual(self.run_engine(adapters)["status"], "METADATA_COMPLETE")
        self.assertEqual(calls, ["a", "b"])
        self.assertFalse(result["scheduler_enabled"])
        from v2 import package3_common_engine
        self.assertFalse(hasattr(package3_common_engine, "prepare_" + "hourly_receipt"))

    def test_empty_main_before_io(self):
        with self.assertRaises(ValueError):
            run_catalogues(SOURCES,dict(a=lambda _:self.fail("network"),b=lambda _:self.fail("network")),b"#EXTM3U\n",deleted=self.deleted,dedup=self.dedup,secret=SECRET,checkpoint=self.path,decisions={},backup_raw=TEXT.encode())
        self.assertFalse(self.path.exists())

    def test_missing_backup_before_io(self):
        with self.assertRaisesRegex(ValueError, "YEDEKLER"):
            self.run_engine(dict(a=lambda _: self.fail("network"), b=lambda _: self.fail("network")), backup_raw=None)

    def test_missing_archive_before_io(self):
        with self.assertRaises((ValueError, KeyError)):
            self.run_engine(dict(a=lambda _: self.fail("network"), b=lambda _: self.fail("network")), deleted=None)

    def test_failure_and_cooldown(self):
        def throttled(_):
            raise HTTPError("https://example.invalid/a", 429, "rate", {"Retry-After": "120"}, None)
        result = self.run_engine(dict(a=throttled, b=lambda _: self.fail("cooldown")))
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["source_audit"][1]["status"], "COOLDOWN_PENDING")

    def test_dns_policy_failure_does_not_stop_unrelated_source(self):
        from v2.shared_url_safe_probe import SafeFetchError
        calls=[]
        def blocked(source):
            calls.append(source["id"])
            raise SafeFetchError("DNS_UNVERIFIED")
        def good(source):
            calls.append(source["id"])
            return TEXT
        sources=[SOURCES[0],dict(SOURCES[1],url="https://other.invalid/b.m3u")]
        result=run_catalogues(sources,dict(a=blocked,b=good),RAW,deleted=self.deleted,dedup=self.dedup,
            secret=SECRET,checkpoint=self.path,decisions={},backup_raw=TEXT.replace("/live","/backup").encode(),
            clock=lambda:100,sleep=lambda _:self.fail("DNS policy must not retry"))
        self.assertEqual(calls,["a","b"])
        self.assertEqual(result["source_audit"][0]["reason"],"DNS")
        self.assertEqual(result["source_audit"][1]["status"],"PARSED_NOT_PLAYBACK_VERIFIED")
        self.assertEqual(result["candidates"],[])
        self.assertFalse(result["publication_allowed"])

    def test_service_retry_after_defers_same_host_without_sleep(self):
        def unavailable(_):
            raise HTTPError("https://example.invalid/a",503,"maintenance",{"Retry-After":"180"},None)
        result=self.run_engine(dict(a=unavailable,b=lambda _:self.fail("host cooldown")),
                               sleep=lambda _:self.fail("must not sleep through server cooldown"))
        self.assertEqual(result["source_audit"][0]["reason"],"HTTP_503")
        self.assertEqual(result["source_audit"][1]["status"],"COOLDOWN_PENDING")
        self.assertEqual(result["candidates"],[])

    def test_failure_classes(self):
        for status in (401, 403, 404, 503):
            reason, _, retry = failure(HTTPError("https://example.invalid", status, "", {}, None), 100)
            self.assertEqual(reason, "HTTP_" + str(status))
            self.assertEqual(retry, status == 503)
        self.assertEqual(failure(URLError(socket.gaierror()), 100), ("DNS", 0, False))
        self.assertEqual(failure(TimeoutError(), 100), ("TIMEOUT", 0, True))

    def test_decision_and_source_loss(self):
        adapters = dict(a=lambda _: TEXT, b=lambda _: TEXT)
        result = self.run_engine(adapters, decisions={h: "REJECT" for h in url_hashes("https://example.invalid/live")})
        self.assertEqual(result["candidates"], [])
        baseline = {"source_audit": [{"source": "a", "entries": 10}]}
        self.assertEqual(self.run_engine(adapters, baseline=baseline)["status"], "INCOMPLETE")

    def test_backup_binding_and_exclusion(self):
        adapters = dict(a=lambda _: TEXT, b=lambda _: TEXT)
        self.assertEqual(self.run_engine(adapters, backup_raw=TEXT.encode())["candidates"], [])
        with self.assertRaisesRegex(ValueError, "Checkpoint revision mismatch"):
            self.run_engine(adapters, backup_raw=TEXT.replace("/live", "/other").encode())

    def test_invalid_decision_rejected_before_io(self):
        with self.assertRaises(ValueError):
            self.run_engine(dict(a=lambda _: self.fail("network"),b=lambda _: self.fail("network")),decisions={"bad":"REJECT"})

    def test_connector_propagates_http_status(self):
        from v2.package2_connectors import read_catalogue
        def reader(*args):
            raise HTTPError("https://fixture.github.io/list.m3u",503,"unavailable",{},None)
        with self.assertRaises(HTTPError) as error:
            read_catalogue("github-pages","https://fixture.github.io/list.m3u",cooldowns={},reader=reader,propagate_errors=True)
        self.assertEqual(error.exception.code,503)

    def test_production_entrypoint_stops_on_hold_before_inputs(self):
        from v2.package3_common_engine import production_snapshot
        root=Path(self.temp.name)
        (root/"v2/tasks").mkdir(parents=True)
        (root/"v2/tasks/state.json").write_text(json.dumps({"owner_system_first_plan_20261208":{"section2_enabled":False}}))
        with self.assertRaises(ValueError):
            production_snapshot(root,{},deleted=None,dedup=None,reader=lambda _:self.fail("network"))

    def test_corrupt_authenticated_checkpoint_rejected_before_io(self):
        from v2.secure_archive import decrypt
        self.run_engine(dict(a=lambda _:TEXT,b=lambda _:TEXT))
        doc=json.loads(decrypt(self.path.read_bytes(),SECRET))
        doc["rows"]["a"]["checked_at"]="invalid"
        self.path.write_bytes(encrypt(json.dumps(doc).encode(),SECRET))
        with self.assertRaisesRegex(ValueError,"Invalid checkpoint source record"):
            self.run_engine(dict(a=lambda _:self.fail("network"),b=lambda _:self.fail("network")))

    def test_symlinked_checkpoint_parent_rejected(self):
        alias=Path(self.temp.name)/"alias"
        real=Path(self.temp.name)/"real"
        real.mkdir()
        alias.symlink_to(real,target_is_directory=True)
        with self.assertRaises(ValueError):
            self.run_engine(dict(a=lambda _:self.fail("network"),b=lambda _:self.fail("network")),checkpoint=alias/"common-discovery.enc")

    def test_missing_decision_ledger(self):
        with self.assertRaises(ValueError):
            load_decisions(Path(self.temp.name) / "common-decisions.enc", SECRET)



    def test_bounded_retry_and_resume_without_candidate_leak(self):
        calls=[]
        def interrupted(source):
            calls.append(source["id"])
            raise TimeoutError()
        result=self.run_engine(dict(a=lambda _:TEXT,b=interrupted))
        self.assertEqual(calls,["b","b","b"])
        self.assertEqual(result["status"],"INCOMPLETE")
        self.assertEqual(result["candidates"],[])
        resumed=self.run_engine(dict(a=lambda _:self.fail("fresh checkpoint must be reused"),b=lambda _:TEXT))
        self.assertEqual(resumed["status"],"METADATA_COMPLETE")
        self.assertEqual(len(resumed["candidates"]),1)
        self.assertFalse(resumed["publication_allowed"])

    def test_all_fixed_catalogue_adapters_share_filtered_pool(self):
        from v2.package3_common_engine import run_configured,reviewed_provider_inventory
        from v2.package2_connectors import registry
        sources=[]
        for provider,row in registry().items():
            if row["mode"]=="retired" or not row["target"]:
                continue
            host=row["target"].replace("*.", "fixture.",1)
            sources.append(dict(id=provider,connector=provider,scope="TR",
                                url="https://"+host+"/"+provider+".m3u"))
        inventory=reviewed_provider_inventory(sources,{}, {})
        self.assertEqual(set(inventory),set(registry()))
        calls=[]
        payload=(TEXT+TEXT.replace("/live","/existing-main")
                 +TEXT.replace("/live","/backup")
                 +TEXT.replace("/live","/rejected")
                 +TEXT.replace("/live","/radio").replace("Türk Fixture","TRT Radyo")
                 +TEXT.replace("/live","/drm").replace("Türk Fixture","Şifreli TV")).encode()
        def reader(url,limit,timeout):
            calls.append(url)
            return payload
        result=run_configured(sources,RAW,reader=reader,deleted=self.deleted,dedup=self.dedup,
                              secret=SECRET,checkpoint=self.path,backup_raw=TEXT.replace("/live","/backup").encode(),
                              decisions={h:"REJECT" for h in url_hashes("https://example.invalid/rejected")},
                              clock=lambda:100,sleep=lambda _:None)
        self.assertEqual(result["status"],"METADATA_COMPLETE")
        self.assertEqual(len(calls),len(sources))
        self.assertEqual([r["url"] for r in result["candidates"]],["https://example.invalid/live"])
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["scheduler_enabled"])

    def test_mixed_provider_review_reports_every_registry_route_without_using_metadata_as_channels(self):
        from v2.package3_common_engine import review_all_sources
        from v2.package2_connectors import registry
        from v2.test_package2_provider_routing import ENV, STATE
        from urllib.parse import urlsplit
        from unittest.mock import Mock
        sources=[dict(id="a",connector="github-pages",scope="TR",url="https://fixture.github.io/a.m3u"),
                 dict(id="b",connector="github-raw",scope="TR",url="https://raw.githubusercontent.com/example/b/main/list.m3u")]
        requests={p:dict(target="TR M3U8",complete_pages=False) for p in ("github","codeberg","searxng","youtube")}
        requests["gist"]=dict(target="abc",complete_pages=False)
        env=dict(ENV,GITHUB_READ_API_TOKEN="fixture",CODEBERG_READ_API_TOKEN="fixture",YOUTUBE_DATA_API_KEY="fixture")
        def metadata(url,headers):
            host=urlsplit(url).hostname
            if host=="codeberg.org":
                raise HTTPError(url,429,"limited",{"Retry-After":"60"},None)
            if "/gists/" in url:
                return b'{"id":"abc","public":true,"files":{"a":{}}}'
            if host=="api.github.com":
                return b'{"incomplete_results":false,"items":[{"private":false,"archived":false,"disabled":false,"url":"https://not-a-catalogue.invalid/live.m3u8"}]}'
            if host=="www.googleapis.com":
                return b'{"items":[]}'
            if host=="search.rhscz.eu":
                raise HTTPError(url,429,"limited",{"Retry-After":"60"},None)
            self.fail("Unexpected provider request")
        cooldowns={}
        result=review_all_sources(sources,RAW,env,STATE,metadata_requests=requests,metadata_reader=metadata,
            cooldowns=cooldowns,catalogue_reader=lambda *a:TEXT.encode(),clock=lambda:100,
            deleted=self.deleted,dedup=self.dedup,secret=SECRET,checkpoint=self.path,
            decisions={},backup_raw=TEXT.replace("/live","/backup").encode(),sleep=lambda _:None)
        inventory=result["provider_inventory"]
        self.assertEqual(set(inventory),set(registry()))
        self.assertEqual(inventory["github"]["metadata_observation"]["row_count"],1)
        self.assertEqual(inventory["codeberg"]["metadata_observation"]["status"],"RATE_LIMITED")
        self.assertEqual(cooldowns["codeberg"],160)
        self.assertEqual(inventory["searxng"]["metadata_observation"]["status"],"RATE_LIMITED")
        self.assertEqual(inventory["gist"]["metadata_observation"]["status"],"PUBLIC_IDENTITY_ONLY")
        self.assertEqual(inventory["youtube"]["metadata_observation"]["status"],"METADATA_PAGE_ONLY")
        self.assertEqual(inventory["pagure"]["mode"],"RETIRED")
        self.assertTrue(inventory["github-pages"]["configured_catalogues_observed"])
        self.assertEqual([r["url"] for r in result["candidates"]],["https://example.invalid/live"])
        self.assertTrue(all(not r["full_provider_acceptance"] for r in inventory.values()))
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["scheduler_enabled"])
        forbidden=Mock()
        requests["github"]["target"]="IPTV"
        with self.assertRaises(ValueError):
            review_all_sources(sources,RAW,env,STATE,metadata_requests=requests,metadata_reader=forbidden,
                               catalogue_reader=forbidden,cooldowns={},clock=lambda:100)
        forbidden.assert_not_called()

    def test_common_identity_batch_validates_before_read_and_stays_metadata_only(self):
        from unittest.mock import Mock
        from v2.package3_common_engine import reviewed_metadata_batch
        from v2.test_package2_provider_routing import ENV, STATE
        env = dict(ENV, V2_FORGEJO_ORIGIN="https://forge.example.invalid")
        read = Mock()
        def batch(requests, state=STATE):
            return reviewed_metadata_batch(requests, env, state, cooldowns={}, read=read)
        first = {"bitbucket": {"identity": "example/project"}}
        for provider, spec in [
            ("pagure", {"identity": "owner/name"}),
            ("launchpad", {"identity": "https://example.invalid"}),
            ("free-tv", {"identity": "other/repo"}),
            ("gitea", {"identity": "org/.."}),
            ("forgejo", {"identity": "org/name", "complete_pages": True}),
        ]:
            with self.assertRaises(ValueError):
                batch({**first, provider: spec})
        held = {"owner_system_first_plan_20261208": dict(
            STATE["owner_system_first_plan_20261208"], section2_enabled=False)}
        with self.assertRaises(ValueError):
            batch(first, held)
        read.assert_not_called()
        read.side_effect = [
            b'{"full_name":"example/project","is_private":false,"type":"repository","uuid":"abc"}',
            b'{"metadata":{"identifier":"example","mediatype":"collection"}}',
            b'{"full_name":"org/name","private":false,"archived":false,"id":1}',
            b'{"full_name":"org/name","private":false,"archived":false,"id":1,"errors":[]}',
            TimeoutError("private detail"),
            socket.gaierror(socket.EAI_NONAME, "private detail"),
        ]
        rows = batch({**first, "internet-archive": {"identity": "example"},
                      **{p: {"identity": "org/name"} for p in ("forgejo","gitea","disroot","codeberg")}})
        self.assertEqual([r["status"] for r in rows.values()],
                         ["PUBLIC_IDENTITY_ONLY"]*3 + ["METADATA_UNVERIFIED","TIMEOUT","DNS"])
        self.assertTrue(all(r["row_count"] == 0 and not r["pagination_complete"] for r in rows.values()))
        self.assertNotIn("private detail", repr(rows))
        self.assertNotIn("org/name", repr(rows))

    def test_common_metadata_quota_covers_api_aliases_only(self):
        from unittest.mock import Mock
        from v2.package3_common_engine import reviewed_metadata_batch
        from v2.test_package2_provider_routing import ENV, STATE
        read = Mock(side_effect=[HTTPError("https://example.invalid", 429, "quota",
                                          {"Retry-After": "120"}, None),
                                 b'{"visibility":"public","id":123}'])
        requests = {"github": {"identity": "owner/name"}, "free-tv": {"identity": "Free-TV/IPTV"},
                    "gist": {"target": "abc", "complete_pages": False},
                    "gitlab-snippets": {"target": "123", "complete_pages": False}}
        cooldowns = {}
        result = reviewed_metadata_batch(requests, dict(ENV, GITLAB_READ_API_TOKEN="fixture"),
                                         STATE, cooldowns=cooldowns, read=read, clock=lambda:100)
        self.assertEqual(read.call_count, 2)
        self.assertEqual(cooldowns["github"], 220)
        self.assertEqual([r["status"] for r in result.values()],
                         ["RATE_LIMITED","COOLDOWN_ACTIVE","COOLDOWN_ACTIVE","PUBLIC_IDENTITY_ONLY"])

    def test_fixed_routes_require_owner_and_only_return_setup_status(self):
        from unittest.mock import Mock
        from v2.package3_common_engine import reviewed_metadata_batch
        from v2.test_package2_provider_routing import ENV, STATE
        from v2.source_setup_contracts import NEUTRAL_ROUTES
        from v2.source_setup_metadata_search import FIXTURES
        from v2.sourcehut_head_setup import ENDPOINT
        api, setup = Mock(), Mock()
        cooldowns = {}
        def batch(requests, state=STATE, reader=setup):
            return reviewed_metadata_batch(requests, ENV, state, cooldowns=cooldowns,
                                           read=api, setup_reader=reader, clock=lambda:100)
        request = {"neutral_setup": True}
        plan = dict.fromkeys(NEUTRAL_ROUTES, request)
        self.assertEqual(len(plan), 17)
        offline = Mock(side_effect=TimeoutError("private"))
        unavailable = batch(plan, reader=offline)
        self.assertEqual(set(unavailable), set(plan))
        self.assertEqual(offline.call_count, len(plan))
        self.assertNotIn("private", repr(unavailable))
        self.assertTrue(all(0 < c.kwargs["max_bytes"] <= 1_000_000 for c in offline.call_args_list))
        for provider, invalid in (("pagure", request), ("sourceforge", {"neutral_setup": 1}),
                                  ("sourcehut", dict(request, url="https://example.invalid"))):
            with self.assertRaises(ValueError):
                batch({**plan, provider: invalid})
        with self.assertRaises(ValueError):
            batch(plan, reader=None)
        with self.assertRaises(ValueError):
            batch(plan, {"owner_system_first_plan_20261208": dict(
                STATE["owner_system_first_plan_20261208"], section2_enabled=False)})
        setup.assert_not_called()
        setup.side_effect = [
            ("application/json", b'{"name":"7-Zip","shortname":"sevenzip","url":"private"}'),
            HTTPError(ENDPOINT, 503, "private", {"Retry-After": "120"}, None),
        ]
        rows = batch({"sourceforge": request, "sourcehut": request})
        self.assertEqual([call.args[0] for call in setup.call_args_list],
                         [FIXTURES["sourceforge"][1], ENDPOINT])
        self.assertEqual(rows["sourceforge"]["status"], "FIXED_PROJECT_IDENTITY_OK")
        self.assertEqual(rows["sourcehut"]["status"], "SERVICE_COOLDOWN")
        self.assertEqual(cooldowns["sourcehut"], 220)
        self.assertNotIn("private", repr(rows))
        self.assertTrue(all(not r["pagination_complete"] and not r["row_count"] for r in rows.values()))
        self.assertEqual(batch({"sourcehut": request})["sourcehut"]["status"], "COOLDOWN_ACTIVE")
        self.assertEqual(setup.call_count, 2)
        api.assert_not_called()

    def test_setup_deadlines_apply_to_reviewed_metadata_aliases(self):
        from unittest.mock import Mock
        from v2.package3_common_engine import reviewed_metadata_batch
        from v2.test_package2_provider_routing import ENV, STATE
        api = Mock()
        rows = reviewed_metadata_batch(
            {p: {"identity": "org/project"} for p in ("codeberg", "gitea", "bitbucket", "disroot", "gitlab")},
            ENV, STATE, read=api, clock=lambda:100,
            cooldowns=dict.fromkeys(("codeberg-repository", "gitea-owned", "bitbucket-project",
                                     "disroot-forgejo-version", "gitlab-api"), 150))
        self.assertTrue(all(row["status"] == "COOLDOWN_ACTIVE" for row in rows.values()))
        api.assert_not_called()

    def test_common_metadata_routes_all_held_before_io(self):
        from v2.package3_common_engine import reviewed_metadata
        from v2.package2_connectors import registry
        from v2.test_package2_provider_routing import ENV,STATE
        from unittest.mock import Mock
        held={"owner_system_first_plan_20261208":dict(STATE["owner_system_first_plan_20261208"],section2_enabled=False)}
        reader=Mock()
        for provider in registry():
            with self.subTest(provider=provider),self.assertRaises(ValueError):
                reviewed_metadata(provider,"TR M3U8",ENV,held,cooldowns={},read=reader)
        reader.assert_not_called()

    def test_duplicate_decision_ledger_fails_closed(self):
        path=Path(self.temp.name)/"common-decisions.enc"
        key="a"*64
        raw=('{"schema":"MADSC55-COMMON-DECISIONS-1","decisions":{"'+key+'":"REJECT","'+key+'":"REJECT"}}').encode()
        path.write_bytes(encrypt(raw,SECRET))
        with self.assertRaisesRegex(ValueError,"Duplicate checkpoint key"):
            load_decisions(path,SECRET)


    def test_independent_source_review(self):
        from v2.package3_common_engine import independent_source_review, digest
        candidate={"url":"https://stream.example.com/live.m3u8","name":"TRT Fixture","source_ids":["a"]}
        key=digest(candidate["url"].encode())
        grant={"url_sha256":key,"publisher_page":"https://publisher.example.com/tv",
               "authorization_reference":"fixture-grant","expires_at":200,
               "distribution_rights_verified":True}
        source="https://catalogue.example.org/list"
        proof={"url_sha256":key,"source_page":source,
               "publisher_page":grant["publisher_page"],"authorization_reference":"fixture-grant",
               "checked_at":90,"publisher_identity_verified":True,"source_origin_verified":True,
               "distribution_rights_verified":True,"source_id":"a",
               "catalogue_sha256":"a"*64,"observed_channel_name":"TRT Fixture"}
        record=dict(source="a",status="PARSED_NOT_PLAYBACK_VERIFIED",
                    source_url_sha256=digest(source.encode()),catalogue_sha256="a"*64,checked_at=80)
        def review(row=candidate, evidence=proof, audit=None, now=100):
            return independent_source_review(row,{key:grant},{key:evidence},now=now,
                                             source_audit=[record] if audit is None else audit)
        self.assertTrue(review())
        for change in ({"publisher_identity_verified":False},{"checked_at":101},
                       {"source_page":grant["publisher_page"]},{"source_page":"https://publisher.example.com./index"},
                       {"source_page":"https://mirror.publisher.example.com/index"},
                       {"authorization_reference":"other"},{"source_id":"b"},
                       {"source_page":"https://unrelated.example.org/list"},
                       {"catalogue_sha256":"b"*64},{"observed_channel_name":"Other TV"}):
            self.assertFalse(review(evidence=dict(proof,**change)))
        for broken in ([],[record,record],[dict(record,checked_at=-1800)],
                       [dict(record,checked_at=101)],[dict(record,catalogue_sha256="b"*64)]):
            self.assertFalse(review(audit=broken))
        self.assertFalse(review(row=dict(candidate,source_ids=["other"])))
        self.assertFalse(review(now=201))
        self.assertFalse(independent_source_review(candidate,{key:grant},{},now=100,source_audit=[record]))

    def test_snapshot_rechecks_pinned_independent_evidence_before_proposal(self):
        from v2.package3_common_engine import review_snapshot_candidates, digest
        row = {"url":"https://stream.example.com/live.m3u8","name":"TRT Fixture","source_ids":["a"]}
        key = digest(row["url"].encode())
        rights = {key:dict(url_sha256=key,publisher_page="https://publisher.example.com/tv",
                           authorization_reference="fixture",expires_at=4000,distribution_rights_verified=True)}
        source="https://catalogue.example.org/list"
        proof = dict(url_sha256=key,source_page=source,
                     publisher_page=rights[key]["publisher_page"],authorization_reference="fixture",
                     checked_at=90,publisher_identity_verified=True,source_origin_verified=True,
                     distribution_rights_verified=True,source_id="a",catalogue_sha256="a"*64,
                     observed_channel_name="TRT Fixture")
        record=dict(source="a",status="PARSED_NOT_PLAYBACK_VERIFIED",
                    source_url_sha256=digest(source.encode()),catalogue_sha256="a"*64,checked_at=80)
        evidence = {key:proof}
        snapshot = dict(candidates=[row], sources=[record], evidence_sha256=digest(json.dumps(evidence,sort_keys=True).encode()))
        self.assertEqual(review_snapshot_candidates(snapshot,rights,evidence,now=100),[row])
        self.assertEqual(review_snapshot_candidates(snapshot,rights,evidence,now=1900),[])
        self.assertEqual(review_snapshot_candidates(snapshot,rights,evidence,now=4000),[])
        changed=dict(snapshot,sources=[dict(record,catalogue_sha256="b"*64)])
        self.assertEqual(review_snapshot_candidates(changed,rights,evidence,now=100),[])
        modified = {key:dict(proof,checked_at=91)}
        for supplied in ({},modified):
            with self.assertRaisesRegex(ValueError,"Stale independent source evidence"):
                review_snapshot_candidates(snapshot,rights,supplied,now=100)
        with self.assertRaisesRegex(ValueError,"Stale independent source evidence"):
            review_snapshot_candidates({"candidates":[row]},rights,evidence,now=100)

    def test_source_observation_includes_exact_content_and_fetch_time(self):
        from v2.package3_common_engine import digest
        report=self.run_engine(dict(a=lambda _:TEXT,b=lambda _:TEXT))
        for row,source in zip(report["source_audit"],SOURCES):
            self.assertEqual(row["source_url_sha256"],digest(source["url"].encode()))
            self.assertEqual(row["catalogue_sha256"],digest(TEXT.encode()))
            self.assertEqual(row["checked_at"],100)

    def test_independent_evidence_authenticated(self):
        from v2.package3_common_engine import load_independent_source_evidence
        path=Path(self.temp.name)/"common-independent-evidence.enc"
        path.write_bytes(encrypt(json.dumps({"schema":"MADSC55-INDEPENDENT-SOURCE-1","evidence":{}}).encode(),SECRET))
        self.assertEqual(load_independent_source_evidence(path,SECRET),{})
        path.write_bytes(b"invalid")
        with self.assertRaises(Exception):
            load_independent_source_evidence(path,SECRET)

    def test_owner_proposal_hold_before_publication(self):
        from v2.package7_production_proposal import prepare, publish
        root=Path(self.temp.name)
        (root/"v2/tasks").mkdir(parents=True)
        (root/"v2/tasks/state.json").write_text(json.dumps({"owner_system_first_plan_20261208":{"section2_enabled":False}}))
        for operation in (prepare,publish):
            with self.assertRaises(ValueError):
                operation(root,{})



    def test_no_unapproved_scheduled_github_workflow(self):
        import yaml
        from v2.main_actions_security_gate import audit_one
        workflows=Path(__file__).resolve().parents[1]/".github/workflows"
        scheduled=[]
        for path in sorted(workflows.iterdir()):
            if path.suffix not in {".yml",".yaml"}:
                continue
            text=path.read_text(encoding="utf-8")
            doc=yaml.safe_load(text)
            triggers=doc.get("on",doc.get(True,{}))
            events=triggers if isinstance(triggers,(dict,list)) else [triggers]
            if path.name!="stream-health-monitor.yml":
                self.assertNotIn("schedule",events,path.name)
                continue
            # The OWNER-approved exception is exact and read-only. No general
            # discovery/publishing schedule, no push/PR/dispatch trigger.
            scheduled.append(path.name)
            self.assertEqual(audit_one(path.name,text),[])
            self.assertEqual(triggers,{"schedule":[{"cron":"23 5 * * *"}]})
            self.assertEqual(doc["permissions"],{"contents":"read","actions":"read"})
            self.assertEqual(set(doc["jobs"]),{"observe","archive-diagnostic"})
            for job in doc["jobs"].values():
                self.assertTrue(job["if"].startswith("github.repository == "))
                self.assertIn("vars.STREAM_HEALTH_DRY_RUN_ENABLED == 'true'",job["if"])
                self.assertIn("github.event_name == 'schedule'",job["if"])
                self.assertIn("github.ref == 'refs/heads/main'",job["if"])
            self.assertNotIn("pull_request_target",text)
        self.assertEqual(scheduled,["stream-health-monitor.yml"])



    def test_paginated_metadata_and_authenticated_decisions_stay_separate_from_admission(self):
        from unittest.mock import Mock
        from v2.package3_common_engine import reviewed_metadata
        from v2.test_package2_provider_routing import ENV, STATE
        env = dict(ENV, GITHUB_READ_API_TOKEN="fixture")
        first = [dict(id=i, private=False, archived=False, disabled=False) for i in range(50)]
        second = [dict(id=50, private=False, archived=False, disabled=False)]
        read = Mock(side_effect=[
            json.dumps(dict(incomplete_results=False, items=first)).encode(),
            json.dumps(dict(incomplete_results=False, items=second)).encode(),
        ])
        metadata = reviewed_metadata("github", "TR M3U8", env, STATE,
                                     cooldowns={}, read=read, complete_pages=True)
        self.assertTrue(metadata["pagination_complete"])
        self.assertEqual(len(metadata["rows"]), 51)
        self.assertFalse(metadata["publication_allowed"])
        self.assertFalse(metadata["channel_acceptance"])
        ledger = Path(self.temp.name) / "common-decisions.enc"
        decisions = {h: "REJECT" for h in url_hashes("https://example.invalid/rejected")}
        ledger.write_bytes(encrypt(json.dumps(
            dict(schema="MADSC55-COMMON-DECISIONS-1", decisions=decisions)).encode(), SECRET))
        payload = (TEXT + TEXT.replace("/live", "/rejected")
                   + TEXT.replace("/live", "/existing-main")
                   + TEXT.replace("/live", "/backup")
                   + TEXT.replace("/live", "/radio").replace("Türk Fixture", "TRT Radyo")
                   + TEXT.replace("/live", "/drm").replace("Türk Fixture", "Şifreli TV"))
        with patch("socket.socket.connect", side_effect=AssertionError("network forbidden")), \
             patch("socket.getaddrinfo", side_effect=AssertionError("DNS forbidden")):
            result = self.run_engine(dict(a=lambda _: payload, b=lambda _: payload),
                                     decisions=load_decisions(ledger, SECRET))
            self.assertEqual(result["status"], "METADATA_COMPLETE")
            self.assertEqual([row["url"] for row in result["candidates"]],
                             ["https://example.invalid/live"])
            resumed = self.run_engine(dict(a=lambda _: self.fail("unexpected reread"),
                                           b=lambda _: self.fail("unexpected reread")),
                                      decisions=load_decisions(ledger, SECRET))
            self.assertEqual(resumed["candidates"], result["candidates"])
            self.assertFalse(resumed["publication_allowed"])
            self.assertFalse(resumed["scheduler_enabled"])
        self.assertEqual(load_decisions(ledger, SECRET), decisions)


if __name__ == "__main__":
    unittest.main()
