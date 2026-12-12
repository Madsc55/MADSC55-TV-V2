import unittest
from unittest.mock import patch
from v2.package9_final_acceptance import final_evidence_template,hourly_readiness,device_review

class PackageNineTests(unittest.TestCase):
    def test_template_never_closes(self):
        value=final_evidence_template("a"*40,b"#EXTM3U\n")
        self.assertEqual(set(value["items"]),{"85","86","87","88","89"})
        self.assertFalse(value["issue_closed"])
        self.assertFalse(value["production_accepted"])

    def test_hourly_requires_all_proofs_and_remains_off(self):
        state={"owner_system_first_plan_20261208":{"scheduler_enabled":False}}
        with patch("v2.package9_final_acceptance.exact_head_checks",return_value=True):
            self.assertFalse(hourly_readiness(state,head="a"*40,runs=[],archive_verified=False,device_verified=True)["manual_preflight_ready"])
            self.assertFalse(hourly_readiness(state,head="a"*40,runs=[],archive_verified=True,device_verified=True)["scheduler_enabled"])
        state["owner_system_first_plan_20261208"]["scheduler_enabled"]=True
        with self.assertRaises(ValueError):
            hourly_readiness(state,head="a"*40,runs=[],archive_verified=True,device_verified=True)

    def test_stale_device_report_rejected(self):
        with patch("v2.package9_final_acceptance.validate_category_report",return_value={}):
            with self.assertRaises(ValueError):
                device_review(b"#EXTM3U\n",{},{"playlist_sha256":"0"*64},read_evidence=lambda _:b"")


    def test_hourly_activation_requires_revision_and_owner_scope(self):
        from v2.package9_final_acceptance import hourly_activation_preflight
        head, digest = "a"*40, "b"*64
        state = {"owner_system_first_plan_20261208": dict(section2_enabled=False,
                    channel_search_enabled=False,scheduler_enabled=False),
                 "owner_full_completion_authorization_20261212": {
                    "excluded": dict(epg=True,xmltv=True,epg_tvg_id=True),
                    "additional_reauthorized": {"hourly_automation":True}}}
        report = dict(status="METADATA_COMPLETE",scheduler_enabled=False,publication_allowed=False,
                      playlist_sha256=digest,head_sha=head)
        archive = dict(status="ARCHIVE_INPUTS_AUTHENTICATED",storage_provenance_verified=True,
                       playlist_sha256=digest)
        device = dict(playlist_sha256=digest,production_accepted=True)
        with patch("v2.package9_final_acceptance.exact_head_checks",return_value=True):
            result = hourly_activation_preflight(state,report,head=head,runs=[],playlist_sha256=digest,
                                                  archive_receipt=archive,device_receipt=device)
            self.assertTrue(result["manual_preflight_ready"])
            self.assertFalse(result["scheduler_enabled"])
            self.assertFalse(hourly_activation_preflight(state,dict(report,head_sha="c"*40),head=head,
                runs=[],playlist_sha256=digest,archive_receipt=archive,device_receipt=device)["manual_preflight_ready"])
