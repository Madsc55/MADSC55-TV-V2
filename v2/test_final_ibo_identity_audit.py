"""Offline regression: read canonical bytes, never fetch streams or write playlist."""
import json
import unittest
from unittest.mock import patch, Mock
from v2.final_ibo_identity_audit import collision_plan
from v2.playlist_parts_manager import PLAYLIST, ROOT
from v2.package2_provider_routing import configured_candidates, search_metadata, paginated_metadata, reviewed_snippet
from v2.package2_connectors import registry
from v2.package7_manual_discovery import run
from v2.package3_common_engine import production_snapshot

BASE_SHA="d306fec4e7d9ea2740f61390c49ab7e62b4ce0501208981f7943de1f100346f4"
ENV=dict(GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_REF="refs/heads/main",
         GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",GITHUB_TRIGGERING_ACTOR="Madsc55")

class FinalIdentityAuditTests(unittest.TestCase):
    def test_real_playlist_readonly(self):
        raw=PLAYLIST.read_bytes()
        with patch("socket.getaddrinfo",side_effect=AssertionError("network forbidden")):
            report=collision_plan(raw)
        self.assertEqual(raw,PLAYLIST.read_bytes())
        self.assertFalse(report["publication_allowed"])
        self.assertFalse(report["epg_enabled"])
        if report["playlist_sha256"]==BASE_SHA:
            self.assertEqual(report["records"],18435)
            # Exact SHA-bound count observed in Offline CI run 48186654837.
            # The older 75-group expectation is not true of this revision.
            self.assertEqual(report["group_count"],61)
        ids=[a["proposed_id"] for g in report["groups"] for a in g["alternatives"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(report,collision_plan(raw))
        print("READONLY_IBO_IDENTITY_EVIDENCE "+json.dumps(report,sort_keys=True))

    def test_scope_keeps_device_acceptance_separate(self):
        from v2.final_ibo_identity_audit import reconcile_scope
        from v2.playlist_parts_manager import checksum
        raw = PLAYLIST.read_bytes()
        with self.assertRaisesRegex(ValueError, "Current playlist SHA-256"):
            reconcile_scope(raw, "0" * 64)
        with patch("socket.getaddrinfo", side_effect=AssertionError("network forbidden")):
            report = reconcile_scope(raw, checksum(raw))
        if report["playlist_sha256"] == "f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf":
            self.assertEqual(report["full_list_any_category_groups"], 75)
            self.assertEqual(report["full_list_cross_category_groups"], 54)
            self.assertEqual(report["selected_groups_including_backups"], 66)
            self.assertEqual(report["selected_active_only_groups"], 34)
            self.assertEqual(len(report["category_count_preview"]["candidates"]), 11)
        self.assertTrue(all(not row["application_allowed"] for row in report["groups"]))
        self.assertFalse(report["device_verified"])
        self.assertFalse(report["publication_allowed"])
        self.assertEqual(raw, PLAYLIST.read_bytes())

    def test_callable_production_routes_hold_before_io(self):
        state=json.loads((ROOT/"v2/tasks/state.json").read_text())
        read=Mock(side_effect=AssertionError("network forbidden"))
        for provider in registry():
            for route in (search_metadata,paginated_metadata):
                with self.subTest(provider=provider,route=route.__name__),self.assertRaisesRegex(ValueError,"hold"):
                    route(provider,"TR M3U8",ENV,state,cooldowns={},read=read)
            with self.assertRaisesRegex(ValueError,"hold"):
                reviewed_snippet(provider,"123",ENV,state,read=read)
            with self.assertRaisesRegex(ValueError,"hold"):
                configured_candidates(provider,"https://example.invalid/list","TR",None,None,
                                      deleted=None,dedup=None,secret=None,env=ENV,state=state,
                                      cooldowns={},reader=read)
        with patch("v2.package7_manual_discovery.archive_inputs") as archives:
            with self.assertRaisesRegex(ValueError,"hold"):
                run(ROOT,ENV)
            archives.assert_not_called()
        with self.assertRaisesRegex(ValueError,"hold"):
            production_snapshot(ROOT,ENV,deleted=None,dedup=None,reader=read)
        read.assert_not_called()

if __name__=="__main__":
    unittest.main()
