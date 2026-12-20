import unittest
from v2.source_setup_special import search_request,validate_search_response,publisher_identity,directory_contract
from v2.source_setup_contracts import setup_item

class SpecialSetupTests(unittest.TestCase):
    def test_api_contracts(self):
        for provider in ("brave-search","searxng","google-custom-search"):
            request=search_request(provider,approved_instance="https://search.example.org",engine_id="fixture")
            self.assertIn("Python",request["endpoint"])
            with self.assertRaises(ValueError):
                validate_search_response(provider,{"error":"denied"})
        with self.assertRaises(ValueError):
            search_request("searxng",approved_instance="http://example.org")
        with self.assertRaises(ValueError):
            search_request("google-custom-search")
        self.assertEqual(validate_search_response("brave-search",{"web":{"results":[{"url":"https://docs.python.org/"}]}})["result_count"],1)

    def test_neutral_query_rejects_duplicate_and_invalid_identities(self):
        for links in (["https://docs.python.org/", "https://DOCS.python.org/#anchor"],
                      ["https://docs.python.org:8443/"],
                      ["https://docs.python.org/\\u0000"]):
            with self.assertRaises(ValueError):
                validate_search_response("brave-search",{"web":{"results":[{"url":url} for url in links]}})

    def test_publisher_and_directory(self):
        proof=publisher_identity("TRT Haber",b'<a href="https://www.youtube.com/@trthaber">Official</a>')
        self.assertTrue(proof["link_verified"])
        self.assertFalse(proof["stream_authorized"])
        row=dict(id="fixture",scope="TR",kind="m3u",url="https://example.org/catalogue")
        self.assertFalse(directory_contract(row,{"fixture":row})["catalogue_fetch_authorized"])
        with self.assertRaises(ValueError):
            directory_contract(dict(row,scope="US"),{"fixture":row})

    def test_dispatch_no_network(self):
        for item in range(23,27):
            out=setup_item(item,reader=lambda *a,**k:self.fail("network"))
            self.assertTrue(out["results"])
            self.assertFalse(out["full_provider_acceptance"])
            self.assertFalse(out["channel_search_ran"])
