"""Offline named catalogue provenance regressions."""
import json
import unittest
from pathlib import Path
from v2.catalogue_repository_coverage import named_catalogue_coverage, catalogue_family
from v2.source_metadata_adapters import verify, CATALOGUE_REPOSITORY_IDS


class NamedCatalogueCoverageTests(unittest.TestCase):
    def test_configured_free_tv_is_not_lost_under_raw_transport(self):
        sources=json.loads((Path(__file__).parent/"config/sources.json").read_text())["sources"]
        status={r["id"]:"PARSED_NOT_PLAYBACK_VERIFIED" for r in sources}
        report=named_catalogue_coverage(sources,status,{"sphinxroot-iptv":"HTTP_403"})
        self.assertEqual(report["free-tv"]["catalogue_ids"],["free-tv-independent"])
        self.assertIn("iptv-org-tr-streams",report["iptv-org"]["catalogue_ids"])
        self.assertNotIn("omerdenizhan-iptv-org-tr",report["iptv-org"]["catalogue_ids"])
        self.assertTrue(report["free-tv"]["catalogue_document_observed"])
        self.assertTrue(report["legal-iptv"]["approved_catalogue_pending"])
        self.assertEqual(report["sphinxroot-iptv"]["repository_status"],"HTTP_403")
        self.assertTrue(all(not r["full_integration_accepted"] for r in report.values()))

    def test_repo_identity_must_match_immutable_id(self):
        for provider, identity in (("iptv-org","iptv-org/iptv"),("free-tv","Free-TV/IPTV"),
                                   ("legal-iptv","UzunMuhalefet/Legal-IPTV")):
            doc=dict(full_name=identity,private=False,visibility="public",archived=False,disabled=False,
                     id=CATALOGUE_REPOSITORY_IDS[provider])
            self.assertEqual(verify(provider,read=lambda *a:("application/json",json.dumps(doc).encode()))["status"],
                             "METADATA_IDENTITY_OK")
            doc["id"]=1
            self.assertEqual(verify(provider,read=lambda *a:("application/json",json.dumps(doc).encode()))["status"],
                             "UNEXPECTED_METADATA")
        doc=dict(full_name="SphinxRoot/IPTV",private=False,visibility="public",archived=False,disabled=False,id=1)
        self.assertEqual(verify("sphinxroot-iptv",read=lambda *a:("application/json",json.dumps(doc).encode()))["status"],
                         "METADATA_IDENTITY_UNPINNED")

    def test_unreviewed_fork_and_lookalike_do_not_inherit_source_identity(self):
        for url in ("https://raw.githubusercontent.com/another/Free-TV/master/playlist.m3u8",
                    "https://raw.githubusercontent.com/Free-TV/IPTV/master/other.m3u8",
                    "https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8?foo=bar"):
            self.assertIsNone(catalogue_family(dict(connector="github-raw",url=url)))
