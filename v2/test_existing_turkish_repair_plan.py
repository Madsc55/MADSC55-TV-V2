import unittest
from unittest.mock import patch
from v2.existing_turkish_repair_plan import report, normalized_name

class BulkRepairPlanTests(unittest.TestCase):
    def setUp(self):
        self.env = dict(GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",
                        GITHUB_ACTOR="Madsc55", GITHUB_TRIGGERING_ACTOR="Madsc55",
                        GITHUB_EVENT_NAME="push", GITHUB_REF="refs/heads/owner/active-audit-request")
        self.plan = dict(existing_turkish_repair_enabled=True, repair_publication_enabled=False,
                         channel_search_enabled=False, channel_transfer_enabled=False,
                         section2_enabled=False, scheduler_enabled=False)
        self.state = {"owner_system_first_plan_20261208":self.plan}

    def fixture(self, group, url, country="", name="FIXTURE TV", program=None):
        selector = "" if program is None else f"#EXTVLCOPT:program={program}\n"
        return (f'#EXTINF:-1 tvg-country="{country}" tvg-id="fixture" group-title="{group}",{name}\n'
                f'{selector}https://example.invalid/{url}\n').encode()

    def test_scope_and_shared_url(self):
        raw = b"#EXTM3U\n" + self.fixture("HABER (1)","a") + self.fixture("YEDEKLER (1)","a") + self.fixture("YABANCI ARŞİVİ (1)","a") + self.fixture("TÜRK ARŞİVİ (1)","b")
        calls=[]
        def probe(url,blocked):
            calls.append(url)
            return dict(status="VIDEO_AND_AUDIO_DECODED",decoded_video=True,decoded_audio=True)
        result=report(raw,self.state,self.env,probe=probe)
        self.assertEqual([x["position"] for x in result["records"]],[1,2])
        self.assertEqual(len(calls),2)
        self.assertEqual(result["sample_counts"],{"WORKING_SAMPLE":2})
        self.assertEqual(result["scope_counts"],{"active":1,"backups":1})
        self.assertEqual(result["authorized_records"],0)
        self.assertFalse(result["playlist_modified"])
        self.assertFalse(result["archives_modified"])
        self.assertNotIn("example.invalid",str(result))

    def test_program_isolation_and_duplicates(self):
        raw=b"#EXTM3U\n"+b"".join(self.fixture("HABER","a",program=p) for p in (1,2,1,None))
        def probe(url,blocked):
            return dict(status="MULTIPROGRAM_REQUIRES_SELECTION",mpegts_program_count=2,
                program_observations=[dict(program_number=1,decoded_video=True,decoded_audio=True),
                                      dict(program_number=2,decoded_video=True,decoded_audio=False)])
        result=report(raw,self.state,self.env,probe=probe)
        self.assertEqual([x["sample_status"] for x in result["records"]],
            ["WORKING_SAMPLE","NOT_WORKING_IN_SAMPLES","WORKING_SAMPLE","PROGRAM_UNVERIFIED"])
        self.assertEqual(result["same_category_exact_duplicates"][0]["positions"],[1,3])
        self.assertFalse(result["same_category_exact_duplicates"][0]["automatic_removal_allowed"])

    def test_foreign_and_radio_no_probe(self):
        raw=b"#EXTM3U\n"+self.fixture("YEDEKLER","a","US")+self.fixture("YEDEKLER","b",name="RADYO FM")
        def probe(url,blocked):
            self.fail("protected record probed")
        result=report(raw,self.state,self.env,probe=probe)
        self.assertEqual(result["sample_counts"],{"NON_TR_METADATA":1,"PROTECTED_METADATA":1})

    def test_backup_matching_and_metadata(self):
        raw=b"#EXTM3U\n"+self.fixture("HABER","a",name="Fixture TV")+self.fixture("YEDEKLER","b",name="Fixture TV")
        def probe(url,blocked):
            good=url.endswith("/b")
            return dict(status="VIDEO_AND_AUDIO_DECODED" if good else "NO_DECODED_FRAME_IN_SAMPLE",
                        decoded_video=good,decoded_audio=good)
        result=report(raw,self.state,self.env,probe=probe)
        self.assertEqual(result["working_backup_matches"][0]["backup_positions"],[2])
        self.assertEqual(result["counts"]["name"],{"FORMAT_REVIEW":2})
        self.assertEqual(result["counts"]["logo"],{"MISSING_LOGO_REVIEW":2})

    def test_holds_and_revision(self):
        raw=b"#EXTM3U\n"+self.fixture("YEDEKLER","b")
        for flag in ("channel_search_enabled","channel_transfer_enabled","section2_enabled","scheduler_enabled","repair_publication_enabled"):
            self.plan[flag]=True
            with self.assertRaises(ValueError):
                report(raw,self.state,self.env)
            self.plan[flag]=False
        with self.assertRaises(ValueError):
            report(raw,self.state,self.env,{"playlist_sha256":"0"*64,"records":[]})
        with self.assertRaises(ValueError):
            report(raw,self.state,dict(self.env,GITHUB_ACTOR="other"))

    def test_targeted_retry_and_cached_backup(self):
        raw=b"#EXTM3U\n"+self.fixture("HABER","a",name="Fixture TV HD")+self.fixture("YEDEKLER","b",name="FIXTURE TV 1080P FHD")+self.fixture("SPOR","a",name="Fixture TV HD")
        def first(url,blocked):
            good=url.endswith("/b")
            return dict(status="VIDEO_AND_AUDIO_DECODED" if good else "FETCH_FAILED",decoded_video=good,decoded_audio=good)
        prior=report(raw,self.state,self.env,probe=first)
        calls=[]
        def retry(url,blocked):
            calls.append(url)
            return dict(status="NO_DECODED_FRAME_IN_SAMPLE",decoded_video=False,decoded_audio=False)
        out=report(raw,self.state,self.env,probe=retry,prior=prior)
        self.assertEqual(len(calls),2)
        self.assertEqual(out["retry_target_records"],2)
        self.assertEqual(out["retry_attempted_records"],2)
        self.assertEqual(out["records"][1]["evidence_source"],"PRIOR_RUN_48378711733")
        self.assertEqual(out["working_backup_matches"][0]["backup_positions"],[2])
        self.assertEqual(normalized_name("TRT 1 HD"),"trt 1")
        self.assertNotEqual(normalized_name("TRT 1 HD"),normalized_name("TRT 2 HD"))
        prior["records"][0]["record_sha256"]="0"*64
        with self.assertRaises(ValueError):
            report(raw,self.state,self.env,probe=retry,prior=prior)

    def test_retry_profile_scope_and_timeouts(self):
        from v2.repair_retry_probe import retry_probe
        with patch("v2.repair_retry_probe.decode_url") as decode:
            retry_probe("https://example.invalid/a",frozenset())
            self.assertEqual(decode.call_args.kwargs["fetch_timeout"],12)
            self.assertEqual(decode.call_args.kwargs["process_timeout"],18)
            self.assertTrue(decode.call_args.kwargs["fetcher"].keywords["retry_profile"])
        from shared_url_safe_probe import bounded_get, SafeFetchError
        with self.assertRaisesRegex(SafeFetchError,"RETRY_SCOPE_REQUIRED"):
            bounded_get("https://example.invalid/a",retry_profile=True)

if __name__ == "__main__":
    unittest.main()
