import json
import unittest
from v2.source_setup_contracts import setup_item, ITEMS
from v2.source_provider_setup import FIXTURES

class SourceSetupContractsTests(unittest.TestCase):
    def test_all_items_registered(self):
        self.assertEqual(set(ITEMS),set(range(13,28)))

    def test_cooldown_no_network(self):
        def blocked(*args,**kwargs):
            self.fail("Network during cooldown")
        result=setup_item(13,reader=blocked,cooldowns={p:200 for p in ITEMS[13]},clock=lambda:100)
        self.assertTrue(all(x["status"]=="COOLDOWN_ACTIVE" for x in result["results"]))
        self.assertFalse(result["channel_search_ran"])

    def test_fixed_github_gist(self):
        allowed={FIXTURES[p][0] for p in ITEMS[13]}
        def reader(url,**kwargs):
            self.assertIn(url,allowed)
            if url==FIXTURES["github-api"][0]:
                doc=dict(full_name="github/gitignore",private=False,visibility="public",archived=False,disabled=False,id=1)
            else:
                doc=[dict(id="abc",public=True,files={"neutral.txt":{}})]
            return "application/json",json.dumps(doc).encode()
        out=setup_item(13,reader=reader)
        self.assertEqual([x["status"] for x in out["results"]],["METADATA_IDENTITY_OK","NEUTRAL_FIXTURE_OK"])
        for flag in ("full_provider_acceptance","channel_search_ran","stream_requested","playlist_modified","archives_modified","scheduler_enabled"):
            self.assertIs(out[flag],False)

    def test_fixed_provider_policy_failure_reports_without_aborting(self):
        from v2.shared_url_safe_probe import SafeFetchError
        from v2.source_setup_contracts import check_fixed
        def reader(*args, **kwargs):
            raise SafeFetchError("DNS_UNVERIFIED")
        self.assertEqual(check_fixed("notabug-connection", reader)["status"], "READ_ERROR")

    def test_unconfigured_never_guesses(self):
        out=setup_item(23,reader=lambda *a,**k:self.fail("Unexpected request"))
        self.assertTrue(out["pending_external_configuration"])
        with self.assertRaises(ValueError):
            setup_item(28)
