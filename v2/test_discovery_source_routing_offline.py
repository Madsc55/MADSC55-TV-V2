import json
import unittest
from unittest.mock import Mock,patch
from urllib.parse import urlsplit,parse_qs
from v2.package3_common_engine import reviewed_metadata
from v2.package2_provider_routing import capability_plan
from v2.private_source_clients import QUERIES

ENV={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REF":"refs/heads/main",
     "GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2","GITHUB_ACTOR":"Madsc55",
     "GITHUB_TRIGGERING_ACTOR":"Madsc55","GOOGLE_CUSTOM_SEARCH_ENGINE_ID":"fixture",
     "GOOGLE_CUSTOM_SEARCH_API_KEY":"fixture-key"}
STATE={"owner_system_first_plan_20261208":{"channel_search_enabled":True,
       "section2_enabled":True,"owner_section2_authorized":True,
       "owner_authorized_package":7,"scheduler_enabled":False}}

class DiscoverySourceRoutingOfflineTests(unittest.TestCase):
    def test_scoped_google_metadata_only(self):
        reader=Mock(return_value=json.dumps({"items":[{"link":"https://example.invalid/catalogue"}]}).encode())
        with patch("socket.getaddrinfo",side_effect=AssertionError("network forbidden")):
            result=reviewed_metadata("google-custom-search","TR IPTV",ENV,STATE,cooldowns={},read=reader)
        self.assertEqual(capability_plan()["google-custom-search"]["mode"],"SCOPED_API")
        self.assertFalse(result["publication_allowed"])
        self.assertFalse(result["channel_acceptance"])
        endpoint,headers=reader.call_args.args
        self.assertEqual(urlsplit(endpoint).hostname,"customsearch.googleapis.com")
        self.assertEqual(parse_qs(urlsplit(endpoint).query)["q"],["TR IPTV"])
        self.assertNotIn("fixture-key",endpoint)
        self.assertEqual(headers["X-Goog-Api-Key"],"fixture-key")
    def test_hold_and_unscoped_query_before_read(self):
        reader=Mock(side_effect=AssertionError("unexpected read"))
        held={"owner_system_first_plan_20261208":dict(STATE["owner_system_first_plan_20261208"],channel_search_enabled=False)}
        for query,state,env in (("TR IPTV",held,ENV),("IPTV",STATE,ENV),("TR IPTV",STATE,dict(ENV,GOOGLE_CUSTOM_SEARCH_API_KEY=""))):
            with self.assertRaises(ValueError):
                reviewed_metadata("google-custom-search",query,env,state,cooldowns={},read=reader)
        reader.assert_not_called()
        for query in ("Türk IPTV","TR IPTV","IPTV TR","Türkiye IPTV","TR M3U8","TR m3u listesi"):
            self.assertIn(query,QUERIES)
        self.assertNotIn("IPTV",QUERIES)
