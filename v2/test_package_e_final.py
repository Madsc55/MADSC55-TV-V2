import json
import unittest
from unittest.mock import Mock
from v2.package_e_pagination import pagination_receipt, next_link_page, github_exhaustive_receipt, bounded_read
from v2.package_a_credentials import credential_receipt

class PackageEFinalTests(unittest.TestCase):
    def page(self, start, count, total, headers):
        return json.dumps({"incomplete_results":False,"total_count":total,"items":[{"id":i} for i in range(start,start+count)]}).encode(), headers

    def test_codeberg_prior_cooldown_skips_preflight_and_pages(self):
        from v2.package_e_pagination import codeberg_live_receipt
        for call in (lambda reader:pagination_receipt("codeberg",{},reader,wall_clock=lambda:1000,codeberg_cooldown=1001),
                     lambda reader:codeberg_live_receipt({},reader,wall_clock=lambda:1000,cooldown=1001)):
            reader=Mock(side_effect=AssertionError("cooldown must not read"))
            result=call(reader)
            self.assertEqual(result["status"],"COOLDOWN_ACTIVE")
            self.assertEqual(result["retry_not_before"],1001)
            self.assertEqual(result["pages"],0)
            self.assertEqual(result["rows_observed"],0)
            self.assertFalse(result["full_coverage_verified"])
            self.assertFalse(result["continuation_verified"])
            self.assertFalse(result["rate_limit_encountered"])
            reader.assert_not_called()

    def test_codeberg_terminal_429_and_preflight_carry_server_deadline(self):
        from urllib.error import HTTPError
        from v2.package_e_pagination import codeberg_live_receipt
        reader=Mock(side_effect=HTTPError("https://codeberg.org",429,"limited",{"Retry-After":"600"},None))
        sleeper=Mock()
        report=pagination_receipt("codeberg",{},reader,clock=lambda:0,budget_seconds=1,wall_clock=lambda:1000,sleep=sleeper)
        self.assertEqual(report["status"],"HTTP_429")
        self.assertEqual(report["origin"],"https://codeberg.org")
        self.assertEqual(report["retry_not_before"],1600)
        self.assertFalse(report["full_coverage_verified"])
        reader.assert_called_once()
        sleeper.assert_not_called()
        reader.reset_mock()
        report=codeberg_live_receipt({},reader,clock=lambda:0,wall_clock=lambda:1000,sleep=sleeper,
                    preflight={"status":"HTTP_429","origin":"https://codeberg.org","retry_not_before":1600},cooldown=1600)
        self.assertEqual(report["status"],"COOLDOWN_ACTIVE")
        self.assertFalse(report["full_coverage_verified"])
        reader.assert_not_called()

    def test_codeberg_existing_preflight_not_requeried(self):
        from v2.package_e_pagination import codeberg_live_receipt
        reader=Mock(return_value=(b'{"ok":true,"data":[]}',{}))
        result=codeberg_live_receipt({},reader,preflight={"status":"PUBLIC_ENDPOINT_VERIFIED"},sleep=Mock())
        self.assertEqual(result["api_preflight"],"PUBLIC_ENDPOINT_VERIFIED")
        self.assertTrue(all("/repos/search?" in call.args[0] for call in reader.call_args_list))
        reader.assert_called_once()

    def test_missing_credential_does_not_read(self):
        reader = Mock()
        self.assertEqual(pagination_receipt("github", {}, reader)["status"], "MISSING_CONFIGURATION")
        reader.assert_not_called()

    def test_more_than_ten_pages_with_real_terminal_total(self):
        def read(url, headers):
            from urllib.parse import urlsplit, parse_qs, urlencode
            q = parse_qs(urlsplit(url).query)
            p = int(q["page"][0])
            nxt = {"q":"python documentation","page":p+1,"per_page":50}
            link = {"link": '<https://api.github.com/search/repositories?'+urlencode(nxt)+'>; rel="next"'} if p<12 else {}
            return self.page(1 + (p-1)*50, 50 if p<12 else 3, 553, link)
        result = pagination_receipt("github", {"GITHUB_READ_API_TOKEN":"fixture"}, read)
        self.assertEqual(result["pages"],12)
        self.assertEqual(result["rows_observed"],553)
        self.assertTrue(result["full_coverage_verified"])

    def test_repeated_page_fails(self):
        read = Mock(return_value=(b'[{"id":1}]', {"x-next-page":"2"}))
        result = pagination_receipt("gitlab", {"GITLAB_READ_API_TOKEN":"fixture"}, read)
        self.assertFalse(result["full_coverage_verified"])
        self.assertEqual(result["status"],"UNVERIFIED_RESPONSE")

    def test_terminal_total_proves_coverage(self):
        read = Mock(return_value=self.page(1,3,3,{}))
        self.assertTrue(pagination_receipt("github", {"GITHUB_READ_API_TOKEN":"fixture"}, read)["full_coverage_verified"])

    def test_truncated_total_not_success(self):
        read = Mock(return_value=self.page(1,50,1001,{}))
        self.assertFalse(pagination_receipt("github", {"GITHUB_READ_API_TOKEN":"fixture"}, read)["full_coverage_verified"])

    def test_gitlab_cursor_terminal(self):
        read = Mock(side_effect=[(b'[{"id":1}]',{"x-next-page":"2"}),(b'[{"id":2}]',{"x-next-page":""})])
        result = pagination_receipt("gitlab", {"GITLAB_READ_API_TOKEN":"fixture"}, read)
        self.assertEqual(result["terminal_evidence"],"SERVER_CURSOR_EXHAUSTED")
        self.assertTrue(result["full_coverage_verified"])

    def test_foreign_cursor_rejected(self):
        with self.assertRaises(ValueError):
            next_link_page('<https://example.invalid/?page=2>; rel="next"', "https://api.github.com/search/repositories", {"page":1})

    def test_codeberg_public_version(self):
        read = Mock(return_value=b'{"version":"1.21.0"}')
        result = credential_receipt("codeberg", {}, read)
        self.assertEqual(result["status"],"PUBLIC_ENDPOINT_VERIFIED")
        read.assert_called_once_with("https://codeberg.org/api/v1/version", {})

    def test_codeberg_invalid_public_version(self):
        self.assertEqual(credential_receipt("codeberg", {}, Mock(return_value=b'{"error":"denied"}'))["status"],"UNVERIFIED_RESPONSE")

    def test_gitlab_blank_total_and_default_link(self):
        link = '<https://gitlab.com/api/v4/projects?search=python+documentation&page=2&per_page=50&visibility=public&pagination=offset&order_by=created_at&sort=desc>; rel="next"'
        read = Mock(side_effect=[(b'[{"id":1}]',{"x-total":"","link":link,"x-next-page":"2"}),(b'[{"id":2}]',{"x-total":"","x-next-page":""})])
        self.assertTrue(pagination_receipt("gitlab",{"GITLAB_READ_API_TOKEN":"fixture"},read)["full_coverage_verified"])

    def test_codeberg_retry_after(self):
        from urllib.error import HTTPError
        read = Mock(side_effect=[HTTPError("https://codeberg.org",429,"limited",{"Retry-After":"3"},None),(b'{"ok":true,"data":[]}',{})])
        sleep = Mock()
        result = pagination_receipt("codeberg",{},read,sleep=sleep)
        sleep.assert_called_once_with(3)
        self.assertTrue(result["full_coverage_verified"])

    def test_codeberg_respects_quota_reset_beyond_budget(self):
        from urllib.error import HTTPError
        read=Mock(side_effect=HTTPError("https://codeberg.org",429,"limited",
             {"Retry-After":"3","X-RateLimit-Remaining":"0","X-RateLimit-Reset":"1600"},None))
        sleep=Mock()
        with self.assertRaises(HTTPError):
            bounded_read("codeberg",read,"https://codeberg.org",{},lambda: 10,100,sleep,wall_clock=lambda:1000)
        read.assert_called_once()
        sleep.assert_not_called()

    def test_codeberg_quota_reset_within_budget_and_403_stop(self):
        from urllib.error import HTTPError
        sleep=Mock()
        read=Mock(side_effect=[HTTPError("https://codeberg.org",429,"limited",
                    {"X-RateLimit-Reset":"1030"},None),(b"fixture",{})])
        self.assertEqual(bounded_read("codeberg",read,"https://codeberg.org",{},lambda: 10,100,sleep,wall_clock=lambda:1000),
                         (b"fixture",{}))
        sleep.assert_called_once_with(30)
        denied=Mock(side_effect=HTTPError("https://codeberg.org",403,"forbidden",{"Retry-After":"3"},None))
        sleep.reset_mock()
        with self.assertRaises(HTTPError):
            bounded_read("codeberg",denied,"https://codeberg.org",{},lambda:10,100,sleep,wall_clock=lambda:1000)
        denied.assert_called_once()
        sleep.assert_not_called()

    def test_github_single_slice_terminal(self):
        read = Mock(return_value=self.page(1,3,3,{}))
        result = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},read)
        self.assertTrue(result["exhaustive_complete"])
        self.assertEqual(result["rows_observed"],3)

    def test_github_unsplittable_cap_is_not_complete(self):
        from datetime import date
        read = Mock(return_value=self.page(1,50,1001,{}))
        result = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},read,today=date(2008,1,1))
        self.assertFalse(result["exhaustive_complete"])
        self.assertEqual(result["terminal_evidence"],"UNSPLITTABLE_DAY_CAP")

    def test_github_split_over_cap(self):
        from datetime import date
        from urllib.parse import urlsplit, parse_qs, urlencode
        def read(url, headers):
            q = parse_qs(urlsplit(url).query)
            query = q["q"][0]
            if query.endswith("2008-01-01..2008-01-02"):
                return self.page(1,50,1002,{})
            p = int(q["page"][0])
            first = 1 if query.endswith("2008-01-01..2008-01-01") else 502
            nxt = {"q":query,"page":p+1,"per_page":50}
            link = {"link": '<https://api.github.com/search/repositories?'+urlencode(nxt)+'>; rel="next"'} if p<11 else {}
            return self.page(first+(p-1)*50,50 if p<11 else 1,501,link)
        result = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},read,today=date(2008,1,2))
        self.assertTrue(result["exhaustive_complete"])
        self.assertEqual(result["rows_observed"],1002)
        self.assertEqual(result["pages"],22)

    def test_workflow_retains_approved_secret_bindings(self):
        from pathlib import Path
        yaml = (Path(__file__).resolve().parents[1]/".github/workflows/package-a-source-receipts.yml").read_text()
        for name in ("BRAVE_SEARCH_API_KEY", "BRAVE_API_KEY", "YOUTUBE_DATA_API_KEY", "YOUTUBE_API_KEY", "YT_API_KEY"):
            self.assertIn("secrets."+name, yaml)

    def test_resume_completed_slice_without_restarting(self):
        from datetime import date
        from v2.package_e_pagination import make_checkpoint, identity_digest
        first = date(2008,1,1)
        last = date(2008,1,2)
        cp = make_checkpoint(first,last,[(last,last)],{identity_digest(1)},[
            {"created_from":first.isoformat(),"created_to":first.isoformat(),
             "expected_total":1,"rows_observed":1,"pages":1,"terminal_evidence":"STABLE_TOTAL_MATCH"}])
        read = Mock(return_value=self.page(2,1,1,{}))
        result = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},read,today=last,checkpoint=cp)
        self.assertTrue(result["exhaustive_complete"])
        self.assertEqual(result["rows_observed"],2)
        self.assertEqual(result["pages"],2)
        self.assertEqual(read.call_count,2)

    def test_checkpoint_rejects_missing_range(self):
        from datetime import date
        from v2.package_e_pagination import make_checkpoint
        first = date(2008,1,1)
        last = date(2008,1,2)
        cp = make_checkpoint(first,last,[(last,last)],set(),[])
        reader = Mock()
        result = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},reader,today=last,checkpoint=cp)
        self.assertFalse(result["exhaustive_complete"])
        reader.assert_not_called()

    def test_budget_checkpoint_can_resume(self):
        from datetime import date
        first = date(2008,1,1)
        reader = Mock()
        result = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},reader,today=first,budget_seconds=0)
        self.assertEqual(result["terminal_evidence"],"TIME_BUDGET_EXHAUSTED")
        self.assertIn("checkpoint",result)
        reader.assert_not_called()
        resumed = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},Mock(return_value=self.page(1,1,1,{})),today=first,checkpoint=result["checkpoint"])
        self.assertTrue(resumed["exhaustive_complete"])

    def test_gitlab_dict_and_unquoted_link(self):
        link = '<https://gitlab.com/api/v4/projects?search=python+documentation&page=2&per_page=50&visibility=public>; rel=next'
        read = Mock(side_effect=[(b'{"projects":[{"id":1}]}',{"Link":link,"X-Next-Page":"2"}),(b'{"projects":[{"id":2}]}',{"X-Next-Page":""})])
        self.assertTrue(pagination_receipt("gitlab",{"GITLAB_READ_API_TOKEN":"fixture"},read)["full_coverage_verified"])

    def test_optional_pagination_no_network(self):
        reader = Mock()
        for p in ("brave-search",):
            self.assertEqual(pagination_receipt(p,{},reader)["status"],"OPTIONAL_KEY_NOT_CONFIGURED")
        reader.assert_not_called()

    def test_retired_google_never_reads(self):
        reader = Mock()
        self.assertEqual(pagination_receipt("google-custom-search", {}, reader)["status"], "RETIRED")
        reader.assert_not_called()

    def test_github_probe_drift_with_terminal_unique_ids(self):
        reader = Mock(side_effect=[self.page(1,3,3,{}),self.page(1,2,2,{})])
        result = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},reader)
        self.assertTrue(result["exhaustive_complete"])
        self.assertEqual(result["rows_observed"],2)

    def test_codeberg_limit_and_spacing(self):
        reader = Mock(side_effect=[(b'{"ok":true,"data":[{"id":1}]}',{"x-next-page":"2"}),(b'{"ok":true,"data":[{"id":2}]}',{"x-next-page":""})])
        sleep = Mock()
        result = pagination_receipt("codeberg",{},reader,sleep=sleep)
        self.assertTrue(result["full_coverage_verified"])
        self.assertIn("limit=10",reader.call_args_list[0].args[0])
        sleep.assert_called_once_with(3)

    def test_gitlab_direct_list_with_link(self):
        link = '<https://gitlab.com/api/v4/projects?search=python+documentation&page=2&per_page=50&visibility=public>; rel="next"'
        reader = Mock(side_effect=[(b'[{"id":1}]',{"link":link}),(b'[{"id":2}]',{"x-next-page":""})])
        self.assertTrue(pagination_receipt("gitlab",{"GITLAB_READ_API_TOKEN":"fixture"},reader)["full_coverage_verified"])

    def test_gitlab_shared_list_parser_and_numeric_cursor(self):
        from v2.package_e_pagination import gitlab_rows
        self.assertEqual(gitlab_rows([{"id":1}]), [{"id":1}])
        with self.assertRaises(ValueError):
            gitlab_rows({"message":"denied"})
        link = '<https://gitlab.com/api/v4/projects?search=python+documentation&page=2&per_page=50&visibility=public&simple=true>; rel="next"'
        read = Mock(side_effect=[(b'[{"id":1}]',{"link":link,"x-next-page":"2"}),(b'[{"id":2}]',{"x-next-page":""})])
        self.assertTrue(pagination_receipt("gitlab",{"GITLAB_READ_API_TOKEN":"fixture"},read)["full_coverage_verified"])

    def test_codeberg_live_preflight_is_not_search_coverage(self):
        from v2.package_e_pagination import codeberg_live_receipt
        from urllib.error import HTTPError
        read = Mock(side_effect=[(b'{"version":"1.21.0"}',{}),HTTPError("https://codeberg.org",429,"limited",{"Retry-After":"600"},None)])
        sleep = Mock()
        result = codeberg_live_receipt({},read,sleep=sleep)
        self.assertEqual(result["api_preflight"],"PUBLIC_ENDPOINT_VERIFIED")
        self.assertEqual(result["status"],"HTTP_429")
        self.assertFalse(result["full_coverage_verified"])
        read.assert_any_call("https://codeberg.org/api/v1/version",{})
        sleep.assert_called_once_with(3)

    def test_resume_two_pending_ranges_to_terminal(self):
        from datetime import date
        from v2.package_e_pagination import make_checkpoint, identity_digest
        first, second, third = date(2008,1,1),date(2008,1,2),date(2008,1,3)
        cp = make_checkpoint(first,third,[(third,third),(second,second)],{identity_digest(1)},[
            {"created_from":first.isoformat(),"created_to":first.isoformat(),
             "expected_total":1,"rows_observed":1,"pages":1,"terminal_evidence":"STABLE_TOTAL_MATCH"}])
        read = Mock(side_effect=[self.page(2,1,1,{}),self.page(2,1,1,{}),self.page(3,1,1,{}),self.page(3,1,1,{})])
        result = github_exhaustive_receipt({"GITHUB_READ_API_TOKEN":"fixture"},read,today=third,checkpoint=cp)
        self.assertTrue(result["exhaustive_complete"])
        self.assertEqual(result["rows_observed"],3)
        self.assertEqual(read.call_count,4)

    def test_gitlab_empty_body_requires_reconciled_terminal_headers(self):
        env = {"GITLAB_READ_API_TOKEN":"fixture"}
        read = Mock(side_effect=[(b'[{"id":1}]',{"x-next-page":"2","x-total":"1"}),(b'',{"x-next-page":"","x-total":"1"})])
        result = pagination_receipt("gitlab",env,read)
        self.assertTrue(result["exhaustive_complete"])
        self.assertEqual(result["terminal_evidence"],"EMPTY_BODY_WITH_RECONCILED_HEADERS")

    def test_gitlab_unconfirmed_empty_or_html_never_completes(self):
        env = {"GITLAB_READ_API_TOKEN":"fixture"}
        for raw in (b'',b'<html>Access denied</html>'):
            read = Mock(side_effect=[(b'[{"id":1}]',{"x-next-page":"2"}),(raw,{"x-next-page":""})])
            self.assertFalse(pagination_receipt("gitlab",env,read)["full_coverage_verified"])

    def test_codeberg_verified_prefix_then_rate_limit(self):
        from urllib.error import HTTPError
        read = Mock(side_effect=[(b'{"ok":true,"data":[{"id":1}]}',{"x-next-page":"2"}),HTTPError("https://codeberg.org",429,"limited",{"Retry-After":"600"},None)])
        result = pagination_receipt("codeberg",{},read,sleep=Mock())
        self.assertTrue(result["rate_limited_complete"])
        self.assertFalse(result["full_coverage_verified"])
        self.assertEqual(result["rows_observed"],1)

    def test_codeberg_first_page_throttle_is_not_accepted(self):
        from urllib.error import HTTPError
        read = Mock(side_effect=HTTPError("https://codeberg.org",429,"limited",{"Retry-After":"600"},None))
        result = pagination_receipt("codeberg",{},read,sleep=Mock())
        self.assertFalse(result["rate_limited_complete"])
        self.assertFalse(result["full_coverage_verified"])

    def test_incremental_historical_baseline_same_day_no_rescan(self):
        from datetime import date
        from v2.package_e_pagination import incremental_github_receipt
        baseline = {"provider":"github","exhaustive_complete":True,"full_coverage_verified":True,
            "terminal_evidence":"ALL_CREATED_SLICES_TERMINAL","rows_observed":1,"pages":1,
            "slices":[{"created_from":"2008-01-01","created_to":"2008-01-01",
             "expected_total":1,"rows_observed":1,"pages":1,"terminal_evidence":"STABLE_TOTAL_MATCH"}]}
        reader = Mock()
        result = incremental_github_receipt({},baseline,reader,today=date(2008,1,1))
        self.assertTrue(result["exhaustive_complete"])
        self.assertEqual(result["historical_baseline_rows"],1)
        reader.assert_not_called()

    def test_incremental_reads_only_new_date(self):
        from datetime import date
        from urllib.parse import urlsplit, parse_qs
        from v2.package_e_pagination import incremental_github_receipt
        baseline = {"provider":"github","exhaustive_complete":True,"full_coverage_verified":True,
            "terminal_evidence":"ALL_CREATED_SLICES_TERMINAL","rows_observed":1,"pages":1,
            "slices":[{"created_from":"2008-01-01","created_to":"2008-01-01",
             "expected_total":1,"rows_observed":1,"pages":1,"terminal_evidence":"STABLE_TOTAL_MATCH"}]}
        reader = Mock(return_value=self.page(2,1,1,{}))
        result = incremental_github_receipt({"GITHUB_READ_API_TOKEN":"fixture"},baseline,reader,today=date(2008,1,2))
        self.assertTrue(result["exhaustive_complete"])
        self.assertEqual(result["rows_observed"],1)
        for call in reader.call_args_list:
            self.assertTrue(parse_qs(urlsplit(call.args[0]).query)["q"][0].endswith("2008-01-02..2008-01-02"))

    def test_codeberg_owner_graceful_stop_is_not_full_search(self):
        from v2.package_e_pagination import codeberg_live_receipt
        from urllib.error import HTTPError
        read = Mock(side_effect=[(b'{"version":"1.21.0"}',{}),HTTPError("https://codeberg.org",429,"limited",{"Retry-After":"600"},None)])
        result = codeberg_live_receipt({},read,sleep=Mock())
        self.assertTrue(result["rate_limited_graceful_complete"])
        self.assertFalse(result["full_coverage_verified"])
        self.assertEqual(result["pages"],0)
