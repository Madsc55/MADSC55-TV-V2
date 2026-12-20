import json
from pathlib import Path
import unittest
from unittest.mock import Mock
from v2.source_paste_setup import ROUTES, public_paste_setup, historical_access_status
from v2.source_provider_setup import FIXTURES


class SourcePasteSetupTests(unittest.TestCase):
    def test_exact_documents_only_never_api_or_paste_content(self):
        for provider, routes in ROUTES.items():
            checker=Mock(side_effect=lambda name: {"provider":name,"endpoint":FIXTURES[name][0],"status":"SETUP_FIXTURE_OK"})
            row=public_paste_setup(provider,checker=checker)
            self.assertEqual([c.args[0] for c in checker.call_args_list],[name for name,_ in routes])
            self.assertTrue(row["public_document_observed"])
            for flag in ("api_access_verified","approved_catalogue_read_verified","paste_read_or_created",
                         "channel_search_ran","full_provider_acceptance"):
                self.assertIs(row[flag],False)
        checker=Mock()
        with self.assertRaises(ValueError):
            public_paste_setup("https://dpaste.com/api/",checker=checker)
        checker.assert_not_called()

    def test_wrong_endpoint_cannot_claim_success(self):
        row=public_paste_setup("dpaste",checker=lambda name: {"provider":name,"endpoint":"https://dpaste.com/api/","status":"SETUP_FIXTURE_OK"})
        self.assertFalse(row["public_document_observed"])
        self.assertEqual({r["status"] for r in row["observations"]},{"UNVERIFIED_RECEIPT"})

    def test_failure_does_not_hide_independent_document(self):
        def checker(name):
            if name=="dpaste-connection":
                raise OSError("private transport details")
            return {"provider":name,"endpoint":FIXTURES[name][0],"status":"HTTP_403"}
        row=public_paste_setup("dpaste",checker=checker)
        self.assertEqual([r["status"] for r in row["observations"]],["READ_OR_DECODE_ERROR","HTTP_403"])
        self.assertNotIn("private transport",str(row))

    def test_historical_other_domain_is_not_approved_failure(self):
        report=json.loads((Path(__file__).parent/"reports/non-tv-paste-provider-access-20261207.json").read_text())
        self.assertEqual(historical_access_status(report),{
            "pastebin":"HISTORICAL_CONNECTION_UNVERIFIED",
            "rentry":"HISTORICAL_CONNECTION_UNVERIFIED",
            "dpaste":"UNAPPROVED_HISTORICAL_ENDPOINT"})
        report["results"].append(report["results"][0])
        with self.assertRaises(ValueError):
            historical_access_status(report)
