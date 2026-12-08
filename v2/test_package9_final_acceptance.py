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
