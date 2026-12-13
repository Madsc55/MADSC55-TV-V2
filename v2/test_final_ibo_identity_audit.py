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


class ReviewedAlternativeTests(unittest.TestCase):
    def test_primary_preserved_and_reserved_suffixes(self):
        from v2.final_ibo_identity_audit import reviewed_alternative_ids, sha
        from v2.playlist_parts_manager import split_records
        from v2.channel_command_engine import key
        raw = b"#EXTM3U\n" + b"".join(
            ('#EXTINF:-1 tvg-id="TRT1.tr" group-title="HABER (3)",TRT 1\nhttps://example.invalid/'+str(i)+'\n').encode()
            for i in range(3))
        records = split_records(raw)[1]
        rows = [dict(position=i, category=key("HABER"), record_sha256=sha(record),
                     url="https://example.invalid/"+str(i-1)) for i,record in enumerate(records,1)]
        claims = [dict(position=r["position"],record_sha256=r["record_sha256"],
                       publisher_identity_verified=True,target_origin_verified=True,
                       channel_identity="TRT1") for r in rows]
        review = dict(primary_tvg_id="TRT1.tr",primary_url_sha256=sha(rows[0]["url"].encode()),
                      primary_verified=True,channel_identity="TRT1",occurrences=claims)
        with patch("v2.active_target_tv_audit.select",return_value=(rows,{})):
            result = reviewed_alternative_ids(raw,sha(raw),[review])
            self.assertEqual(result["plans"][0]["primary_positions"],[1])
            self.assertEqual([x["tvg_id"] for x in result["plans"][0]["alternatives"]],
                             ["TRT1.tr-alt2","TRT1.tr-alt3"])
            self.assertFalse(result["publication_allowed"])
            with self.assertRaises(ValueError):
                reviewed_alternative_ids(raw,sha(raw),[dict(review,occurrences=claims[:-1])])
        adjacent = raw.replace(b'" group-title=', b'"group-title=', 1)
        with self.assertRaisesRegex(ValueError, "Ambiguous identity attributes"):
            reviewed_alternative_ids(adjacent, sha(adjacent), [review])
        with patch("v2.active_target_tv_audit.select",return_value=(rows[:-1],{})):
            with self.assertRaises(ValueError):
                reviewed_alternative_ids(raw,sha(raw),[review])


class IboMembershipPreferencesTests(unittest.TestCase):
    def test_independent_memberships_and_startup(self):
        from v2.final_ibo_identity_audit import ibo_membership_preferences, sha
        from v2.channel_command_engine import key
        raw = b"#EXTM3U\n" + b"".join(
            ('#EXTINF:-1 tvg-id="same" group-title="'+g+'",TEST\nhttps://example.invalid/'+u+'\n').encode()
            for g,u in [("HABER","a"),("FAVORİLER 2","a"),("FAVORİLER 1","b"),("FAVORİLER 1","b"),("YABANCI ARŞİVİ","c")])
        r = ibo_membership_preferences(raw, sha(raw))
        rows = r["memberships"]
        self.assertEqual(len(rows),5)
        self.assertEqual(rows[0]["feed_key"],rows[1]["feed_key"])
        self.assertNotEqual(rows[0]["favorite_membership_key"],rows[1]["favorite_membership_key"])
        self.assertNotEqual(rows[0]["feed_key"],rows[2]["feed_key"])
        self.assertEqual(len({x["favorite_membership_key"] for x in rows}),5)
        self.assertEqual(r["startup_order"][:2],[key("FAVORİLER 1"),key("FAVORİLER 2")])
        self.assertFalse(r["device_verified"])
        self.assertFalse(r["playlist_modified"])
        with self.assertRaises(ValueError):
            ibo_membership_preferences(raw,"0"*64)

    def test_real_playlist_no_write(self):
        from v2.final_ibo_identity_audit import ibo_membership_preferences, sha
        raw=PLAYLIST.read_bytes()
        result=ibo_membership_preferences(raw,sha(raw))
        self.assertEqual(result["records"],len(result["memberships"])+len(result["unresolved_positions"]))
        self.assertEqual(raw,PLAYLIST.read_bytes())
        self.assertFalse(result["publication_allowed"])
