import unittest
from unittest.mock import patch
from v2.existing_turkish_repair_plan import report
from v2.playlist_parts_manager import checksum

class BulkRepairPlanTests(unittest.TestCase):
    def setUp(self):
        self.env = dict(GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",
                        GITHUB_ACTOR="Madsc55", GITHUB_TRIGGERING_ACTOR="Madsc55",
                        GITHUB_EVENT_NAME="push", GITHUB_REF="refs/heads/owner/active-audit-request")
        self.plan = dict(existing_turkish_repair_enabled=True, repair_publication_enabled=False,
                         channel_search_enabled=False, channel_transfer_enabled=False,
                         section2_enabled=False, scheduler_enabled=False)
        self.state = {"owner_system_first_plan_20261208":self.plan}

    def fixture(self, group, url, country="TR", extra=""):
        return (f'#EXTINF:-1 tvg-country="{country}" group-title="{group}" {extra},Fixture TV\n'
                f'https://example.invalid/{url}\n').encode()

    def test_inventory_no_network_or_authorization(self):
        raw = b"#EXTM3U\n" + self.fixture("HABER (1)","a") + self.fixture("YEDEKLER (1)","b") + self.fixture("YABANCI ARŞİVİ (1)","c") + self.fixture("HABER (1)","d","US")
        with patch("socket.socket.connect",side_effect=AssertionError("network forbidden")), patch("socket.getaddrinfo",side_effect=AssertionError("network forbidden")):
            result = report(raw,self.state,self.env)
        self.assertEqual([x["position"] for x in result["records"]],[1,2])
        self.assertEqual(result["counts"]["video"],{"UNVERIFIED":2})
        self.assertEqual(result["counts"]["audio"],{"UNVERIFIED":2})
        self.assertEqual(result["counts"]["logo"],{"MISSING_LOGO_REVIEW":2})
        self.assertEqual(result["authorized_records"],0)
        self.assertFalse(result["playlist_modified"])
        self.assertFalse(result["archives_modified"])
        self.assertNotIn("example.invalid",str(result))

    def test_shared_url_protected_even_across_categories(self):
        raw = b"#EXTM3U\n" + self.fixture("HABER (1)","a") + self.fixture("YABANCI ARŞİVİ (1)","a")
        self.assertEqual(report(raw,self.state,self.env)["records"],[])

    def test_holds_and_revision(self):
        raw = b"#EXTM3U\n" + self.fixture("YEDEKLER (1)","b")
        for flag in ("channel_search_enabled","channel_transfer_enabled","section2_enabled","scheduler_enabled","repair_publication_enabled"):
            self.plan[flag]=True
            with self.assertRaises(ValueError):
                report(raw,self.state,self.env)
            self.plan[flag]=False
        with self.assertRaises(ValueError):
            report(raw,self.state,self.env,{"playlist_sha256":"0"*64,"records":[]})
        with self.assertRaises(ValueError):
            report(raw,self.state,dict(self.env,GITHUB_ACTOR="other"))

    def test_push_cannot_authorize_claimed_evidence(self):
        raw = b"#EXTM3U\n" + self.fixture("YEDEKLER (1)","b")
        evidence = {"playlist_sha256":checksum(raw),"records":[{"position":1,"decoded_video":False}]}
        with patch("v2.existing_turkish_repair_plan.prepare_existing_turkish_repair") as gate:
            result=report(raw,self.state,self.env,evidence,archives={"secret":"fixture"})
            gate.assert_not_called()
        self.assertEqual(result["authorized_records"],0)

if __name__ == "__main__":
    unittest.main()
