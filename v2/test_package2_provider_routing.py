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
        args=dict(deleted=a,dedup=b,secret=secret,env=ENV,state=STATE,cooldowns={},reader=read)
        self.assertEqual([x["url"] for x in configured_candidates("github-pages","https://fixture.github.io/list.m3u","TR",main,backup,**args)],["https://example.invalid/backup?program=2"])
        read.reset_mock()
        with self.assertRaises(ValueError):
            configured_candidates("github-pages","https://fixture.github.io/list.m3u","TR",main,None,**args)
        read.assert_not_called()
