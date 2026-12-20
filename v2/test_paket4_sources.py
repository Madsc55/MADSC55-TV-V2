import unittest
from v2.paket4_sources import collect
from v2.stage1_metadata_refresh import directory_index
from v2.block3_turkic_admission import PROVIDERS

class SixSourceTests(unittest.TestCase):
    def test_collect_preserves_safe_provider_error_without_leaking_details(self):
        def throttled():
            raise ValueError("ASSET_HTTP_429")

        def sensitive():
            raise ValueError("unexpected https://example.invalid/private?token=secret")

        adapters = {provider: lambda: set() for provider in PROVIDERS}
        adapters["github"] = throttled
        adapters["gist"] = sensitive
        rows, receipts = collect(({}, {}, {}), adapters)
        self.assertEqual(rows, [])
        self.assertEqual(receipts["github"]["error"], "ASSET_HTTP_429")
        self.assertEqual(receipts["gist"]["error"], "ValueError")
        self.assertEqual(receipts["github"]["status"], "INCOMPLETE")
        self.assertEqual(receipts["youtube"]["status"], "OBSERVED")

    def test_interrupted_provider_cannot_leak_candidates_or_provenance(self):
        channel = dict(id="fixture.tr", country="TR", name="Fixture")
        shared, interrupted, partial = ("https://pool.invalid/" + name for name in
                                         ("shared", "interrupted", "partial"))
        index = directory_index([channel], [dict(channel=channel["id"], url=url)
                               for url in (shared, interrupted, partial)], [])

        def broken():
            yield interrupted
            yield shared
            raise TimeoutError("fixture-only failure")

        adapters = {provider: lambda: [] for provider in PROVIDERS}
        adapters["github"] = broken
        adapters["gist"] = lambda: {"wrong": shared}
        adapters["official_tv"] = lambda: [shared]
        adapters["codeberg"] = lambda: ([partial], {"status": "INCOMPLETE", "attempted": 2})
        rows, statuses = collect(index, adapters)
        self.assertEqual(rows, [(partial, ["codeberg"]), (shared, ["official_tv"])])
        self.assertEqual(statuses["github"], {"status": "INCOMPLETE", "error": "TimeoutError"})
        self.assertEqual(statuses["gist"], {"status": "INCOMPLETE", "error": "TypeError"})
        self.assertEqual(statuses["codeberg"]["target_hints"], 1)

    def test_six_sources_exact_target_only_and_failure(self):
        good="https://example.invalid/clear.m3u8"
        foreign="https://example.invalid/foreign.m3u8"
        index=directory_index([dict(id="A.tr",country="TR",name="A"),dict(id="B.us",country="US",name="B")],[dict(channel="A.tr",url=good),dict(channel="B.us",url=foreign)],[])
        adapters={p:lambda:{good,foreign,"https://www.youtube.com/watch?v=abcdefghijk"} for p in PROVIDERS}
        rows,status=collect(index,adapters)
        self.assertEqual(rows,[(good,sorted(PROVIDERS))])
        self.assertTrue(all(v["status"]=="OBSERVED" for v in status.values()))
        def fail():
            raise ValueError("unavailable")
        adapters["gist"]=fail
        rows,status=collect(index,adapters)
        self.assertEqual(status["gist"]["status"],"INCOMPLETE")
        self.assertNotIn("gist",rows[0][1])


    def test_malformed_country_and_text_flags_do_not_admit_or_stop_provider(self):
        def url(label):
            return "https://example.invalid/" + label
        channels = [
            dict(id="malformed", country=["TR"], alt_names=7, name="Invalid"),
            dict(id="malformed-language", country="TR", languages=False, name="Invalid"),
            dict(id="protected", country="TR", drm=" YES ", name="Protected"),
            dict(id="radio", country="TR", is_radio=1, name="Music Station"),
            dict(id="valid", country="TR", drm="false", name="Valid"),
            dict(id="obsolete", country="TR", replaced_by="valid", name="Obsolete"),
            dict(id="invalid-name", country="TR", name=["Invalid"]),
        ]
        index = directory_index(channels,
                                [dict(channel=row["id"], url=url(row["id"])) for row in channels], [])
        adapters = {p: lambda: [] for p in PROVIDERS}
        adapters["github"] = lambda: [url(row["id"]) for row in channels]
        rows, status = collect(index, adapters)
        self.assertEqual(rows, [(url("valid"), ["github"])])
        self.assertEqual(status["github"]["status"], "OBSERVED")
        self.assertEqual(status["github"]["target_hints"], 1)

    def test_metadata_admission_requires_target_category_before_fetching(self):
        from unittest.mock import patch
        from v2.final_integration import prepare_metadata_discovery
        raw = b'#EXTM3U\n#EXTINF:-1 group-title="OTHER (1)",Fixture\nhttps://fixture.invalid/x\n'
        with patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set()), \
                patch("v2.stage1_metadata_refresh.fetch") as fetch:
            with self.assertRaisesRegex(ValueError, "canonical (backup category|category structure)"):
                prepare_metadata_discovery(raw, b"fixture")
        fetch.assert_not_called()

    def test_metadata_admission_uses_existing_exclusions_and_preserves_other_groups(self):
        from unittest.mock import patch
        from v2.final_integration import prepare_metadata_discovery
        from playlist_parts_manager import checksum, split_records, category
        from channel_command_engine import key, record_url
        raw = ('#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER (1)",Old\nhttps://example.invalid/old\n'
               '#EXTINF:-1 group-title="ANA ARŞİV (1)",Archive\nhttps://example.invalid/archive\n'
               '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/foreign\n').encode()
        good = "https://example.invalid/old?variant=fixture"
        deleted = "https://example.invalid/deleted"
        blocked = "https://example.invalid/blocked"
        # These URLs already belong to the canonical list, including its
        # archives. They must not count as new hints in any provider receipt.
        urls = [good, deleted, blocked, "https://example.invalid/old", "https://example.invalid/archive",
                "https://example.invalid/foreign"]
        index = directory_index([dict(id="A.tr",country="TR",name="A")],
                                [dict(channel="A.tr",url=u) for u in urls], [])
        adapters = {p:lambda:set(urls) for p in PROVIDERS}
        with patch("v2.package_a_transaction.mandatory_category_blocks",return_value={checksum(blocked.encode())}), patch("v2.package_a_transaction.authenticated_blocks",return_value={checksum(deleted.encode())}) as ledger:
            out, parts, manifest, report = prepare_metadata_discovery(
                raw,b"fixture",index=index,adapters=adapters,archives={"deleted":b"fixture", "dedup":b"fixture"},secret="fixture")
            ledger.assert_called_once_with(b"fixture", b"fixture", "fixture")
            self.assertEqual(report["added"],0)
            self.assertEqual(len(report["review_candidates"]),1)
            self.assertTrue(all(row["target_hints"] == 1 for row in report["providers"].values()))
            self.assertEqual(report["live_tests"],0)
            self.assertFalse(report["published"])
            old = split_records(raw)[1]
            new = split_records(out)[1]
            self.assertEqual([r for r in new if key(category(r)) != "yedekler"],old[1:])
            self.assertEqual([record_url(r) for r in new if key(category(r)) == "yedekler"],
                             ["https://example.invalid/old"])
            self.assertEqual(bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"]),out)
            again,_,_,report = prepare_metadata_discovery(out,b"fixture",index=index,adapters=adapters)
            self.assertEqual(again,out)
            self.assertEqual(report["added"],0)

    def test_admission_resume_filters_and_deduplicates_without_live_work(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from v2.discovery_metadata_queue import queue_candidates, read_queue, write_queue
        from v2.final_integration import prepare_metadata_discovery
        from v2.playlist_parts_manager import checksum, split_records
        from v2.channel_command_engine import record_url

        def address(name):
            return "https://example.invalid/" + name

        old = address("old")
        raw = ('#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER (1)",Old\n' + old + '\n'
               '#EXTINF:-1 group-title="ANA ARŞİV (1)",Archive\nhttps://example.invalid/archive\n').encode()
        channels = [
            dict(id="good.tr", country="TR", name="Good"),
            dict(id="badname.tr", country="TR", name="Bad\nName"),
            dict(id="foreign.tr", country="TR", name="Foreign", languages=["eng"]),
            dict(id="radio.tr", country="TR", name="Radio", type="radio"),
            dict(id="drm.tr", country="TR", name="DRM", drm=True),
            dict(id="blocked.tr", country="TR", name="Blocked"),
            dict(id="old.tr", country="TR", name="Old"),
        ]
        names = [row["id"].split(".")[0] for row in channels]
        index = directory_index(channels, [dict(channel=row["id"], url=address(name))
                                           for name, row in zip(names, channels)], [])
        def unavailable():
            raise ValueError("ASSET_HTTP_429")

        adapters = {name: lambda: [] for name in PROVIDERS}
        adapters["gist"] = unavailable
        adapters["github"] = lambda: [None, "not-a-url", *map(address, names), address("good")]
        blocked = {checksum(address("blocked").encode())}
        with patch("v2.package_a_transaction.mandatory_category_blocks", return_value=blocked):
            result, parts, manifest, receipt = prepare_metadata_discovery(
                raw, b"fixture", index=index, adapters=adapters)
            self.assertEqual(receipt["added"], 0)
            self.assertEqual(len(receipt["review_candidates"]), 1)
            self.assertFalse(receipt["published"])
            self.assertEqual(receipt["providers"]["gist"]["error"], "ASSET_HTTP_429")
            self.assertEqual(receipt["providers"]["github"]["invalid_url_rows"], 2)
            self.assertEqual([record_url(r) for r in split_records(result)[1]],
                             [old, address("archive")])
            self.assertEqual(split_records(result)[1][-1], split_records(raw)[1][-1])
            self.assertEqual(bytes.fromhex(manifest["header_hex"]) + b"".join(
                parts[e["file"]] for e in manifest["entries"]), result)
            replay, _, _, again = prepare_metadata_discovery(
                result, b"fixture", index=index, adapters=adapters)
            self.assertEqual(replay, result)
            self.assertEqual(again["added"], 0)

        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "pending.enc"
            secret = "fixture-only-long-passphrase"
            pending = queue_candidates([address("pending")], [old], {}, {})
            write_queue(checkpoint, pending, secret)
            restored = read_queue(checkpoint, secret)
            self.assertEqual(queue_candidates([], [old], {}, {}, previous=restored), pending)
            self.assertEqual(queue_candidates([address("pending")], [old], {}, {}, previous=restored), pending)

    def test_query_metadata_reader_restricts_host_and_endpoint(self):
        from unittest.mock import patch, MagicMock
        from v2.paket4_sources import get_json
        with patch("v2.paket4_sources.vetted_target",return_value=("https","api.github.com",443,"8.8.8.8","/search/repositories?q=turkish")) as target, patch("v2.paket4_sources.PinnedHTTPS") as https:
            response = https.return_value.getresponse.return_value
            response.status = 200
            response.getheader.side_effect = lambda name,default=None: default
            response.read.return_value = b'{"items":[]}'
            self.assertEqual(get_json("https://api.github.com/search/repositories?q=turkish"),{"items":[]})
            https.return_value.request.assert_called_once()
            for url in ("https://example.invalid/search/repositories?q=turkish","https://api.github.com/user","https://api.github.com:8443/gists/public"):
                with self.assertRaises(ValueError):
                    get_json(url)
            self.assertEqual(target.call_count,1)

    def test_official_source_does_not_read_candidate_stream(self):
        from unittest.mock import patch
        from v2.paket4_sources import official_tv
        stream = "https://example.invalid/live.m3u8"
        site = "https://example.invalid/"
        index = directory_index([dict(id="A.tr",country="TR",name="A",website=site)],
                                [dict(channel="A.tr",url=stream)],[])
        with patch("v2.paket4_sources.vetted_target",return_value=("https","example.invalid",443,"8.8.8.8","/")) as target, patch("v2.paket4_sources.PinnedHTTPS") as https:
            res = https.return_value.getresponse.return_value
            res.status = 200
            res.getheader.side_effect = lambda name,default=None: "text/html" if name == "Content-Type" else default
            res.read.return_value = b'<title>A</title><video src="/live.m3u8"></video>'
            urls, details = official_tv(index)
            self.assertEqual(urls,{stream})
            self.assertEqual(details["status"],"OBSERVED")
            target.assert_called_once_with(site)

    def test_partial_github_feed_failure_preserves_success(self):
        from unittest.mock import patch
        from v2.paket4_sources import github
        def api(url):
            if "/search/repositories?" in url:
                return {"items":[{"full_name":"a/b"}]}
            return {"tree":[{"type":"blob","path":"one.m3u"},{"type":"blob","path":"two.m3u"}]}
        def feed(url, host):
            if url.endswith("two.m3u"):
                raise ValueError("ASSET_HTTP_404")
            return {"https://example.invalid/good"}
        with patch("v2.paket4_sources.get_json",side_effect=api), patch("v2.paket4_sources.feed_urls",side_effect=feed):
            urls, report = github()
        self.assertEqual(urls, {"https://example.invalid/good"})
        self.assertEqual(report["status"], "INCOMPLETE")
        self.assertGreater(report["errors"]["feed:ASSET_HTTP_404"], 0)

    def test_github_reports_deferred_feeds_and_malformed_rows(self):
        from unittest.mock import patch
        from v2.paket4_sources import github
        def api(url):
            if "/search/repositories?" in url:
                return {"items": [None, {"full_name": 7}, {"full_name": "a/b"}]}
            return {"tree": [{"type": "blob", "path": name + ".m3u"}
                             for name in ("one", "two", "three")]}
        with patch("v2.paket4_sources.QUERIES", ("turkish tv",)), patch(
                "v2.paket4_sources.get_json", side_effect=api), patch(
                "v2.paket4_sources.feed_urls", return_value={"https://example.invalid/good"}) as feed:
            urls, receipt = github()
        self.assertEqual(urls, {"https://example.invalid/good"})
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["errors"]["tree:SOURCE_COVERAGE_DEFERRED"], 1)
        self.assertEqual(receipt["errors"]["search:INVALID_REPOSITORY_ROW"], 1)
        self.assertEqual(feed.call_count, 2)

    def test_github_malformed_branch_and_tree_preserve_valid_repository(self):
        from unittest.mock import patch
        from v2.paket4_sources import github
        def api(url):
            if "/search/repositories?" in url:
                return {"items": [{"full_name": "a/b", "default_branch": 7},
                                  {"full_name": "c/d"}]}
            return {"tree": [None, {"type": "blob", "path": 7},
                             {"type": "blob", "path": "one.m3u"}]}
        with patch("v2.paket4_sources.QUERIES", ("turkish tv",)), patch(
                "v2.paket4_sources.get_json", side_effect=api), patch(
                "v2.paket4_sources.feed_urls", return_value={"https://example.invalid/good"}) as feed:
            urls, receipt = github()
        self.assertEqual(urls, {"https://example.invalid/good"})
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["errors"]["search:INVALID_DEFAULT_BRANCH"], 1)
        self.assertEqual(receipt["errors"]["tree:INVALID_TREE_ROW"], 2)
        feed.assert_called_once()

    def test_github_rate_limit_is_classified_and_bounded(self):
        from unittest.mock import patch
        from v2.paket4_sources import github
        with patch("v2.paket4_sources.get_json",side_effect=ValueError("API_HTTP_429")) as api:
            urls, report = github()
        self.assertFalse(urls)
        self.assertEqual(report["errors"], {"search:API_HTTP_429":1})
        api.assert_called_once()


    def test_publisher_retry_only_transient(self):
        from unittest.mock import patch
        from v2.paket4_sources import official_tv
        stream = "https://example.invalid/live.m3u8"
        site = "https://example.invalid/"
        index = directory_index([dict(id="A.tr",country="TR",name="A",website=site)],
                                [dict(channel="A.tr",url=stream)],[])
        for first, expected_calls, expected_failed in ((503, 2, 0), (403, 1, 1), (429, 1, 1)):
            with self.subTest(first=first), patch("v2.paket4_sources.vetted_target",return_value=("https","example.invalid",443,"8.8.8.8","/")), patch("v2.paket4_sources.PinnedHTTPS") as https:
                res = https.return_value.getresponse.return_value
                from unittest.mock import MagicMock
                failed_response = MagicMock()
                failed_response.status = first
                failed_response.getheader.side_effect = lambda name,default=None: default
                res.status = 200
                https.return_value.getresponse.side_effect = [failed_response, res]
                res.getheader.side_effect = lambda name,default=None: "text/html" if name == "Content-Type" else default
                res.read.return_value = b'<title>A</title><video src="/live.m3u8"></video>'
                urls, details = official_tv(index)
                self.assertEqual(https.call_count,expected_calls)
                self.assertEqual(details["pages_failed"],expected_failed)
                self.assertEqual(details["transient_retries"],expected_calls-1)
                self.assertEqual(urls, {stream} if not expected_failed else set())


    def test_partial_publisher_body_cannot_confirm_stream(self):
        from unittest.mock import Mock, patch
        from v2.paket4_sources import official_tv
        stream="https://streams.example/A.m3u8"
        index=directory_index([{"id":"A.tr","country":"TR","name":"A","website":"https://a.example/"}],
                              [{"channel":"A.tr","url":stream}],[])
        res=Mock(status=200)
        res.getheader.side_effect=lambda name,default=None: {"Content-Type":"text/html","Content-Length":"999"}.get(name,default)
        res.read.return_value=b'<title>A</title><video src="https://streams.example/A.m3u8">'
        with patch("v2.paket4_sources.vetted_target",return_value=("https","a.example",443,"8.8.8.8","/")), patch("v2.paket4_sources.PinnedHTTPS") as https:
            https.return_value.getresponse.return_value=res
            urls,receipt=official_tv(index)
        self.assertEqual(urls,set())
        self.assertEqual(receipt["errors"],{"PUBLISHER_BODY_INCOMPLETE":1})
        self.assertEqual(receipt["transient_retries"],1)

    def test_publisher_retry_after_stops_same_host_without_blocking_others(self):
        from unittest.mock import Mock, patch
        from urllib.parse import urlsplit
        from v2.paket4_sources import official_tv

        index = directory_index(
            [{"id": name + ".tr", "country": "TR", "name": name, "website": site}
             for name, site in (("A", "https://a.example/a"), ("B", "https://a.example/b"),
                                ("C", "https://b.example/"))],
            [{"channel": name + ".tr", "url": "https://streams.example/" + name + ".m3u8"}
             for name in ("A", "B", "C")], [],
        )
        def target(url):
            parts = urlsplit(url)
            return "https", parts.hostname, 443, "8.8.8.8", parts.path

        for status in (403, 429, 503):
            first = Mock(status=status)
            first.getheader.side_effect = lambda name, default=None: "300" if name == "Retry-After" else default
            other = Mock(status=200)
            other.getheader.side_effect = lambda name, default=None: "text/html" if name == "Content-Type" else default
            other.read.return_value = b'<title>C</title><video src="https://streams.example/C.m3u8">'
            with (self.subTest(status=status),
                  patch("v2.paket4_sources.vetted_target", side_effect=target) as vetted,
                  patch("v2.paket4_sources.PinnedHTTPS") as https):
                https.return_value.getresponse.side_effect = [first, other]
                urls, receipt = official_tv(index)
                self.assertEqual([call.args[0] for call in vetted.call_args_list],
                                 ["https://a.example/a", "https://b.example/"])
                self.assertEqual(urls, {"https://streams.example/C.m3u8"})
                self.assertEqual(receipt["errors"], {f"API_HTTP_{status}": 1})
                from hashlib import sha256
                self.assertEqual(receipt["failed_pages"], [{
                    "host": "a.example", "page_sha256": sha256(b"https://a.example/a").hexdigest(),
                    "reason": f"API_HTTP_{status}",
                }])
                self.assertEqual(receipt["pages_deferred"], 1)
                self.assertEqual(receipt["publisher_cooldown_deferred"], 1)
                self.assertEqual(receipt["transient_retries"], 0)
                self.assertEqual(receipt["status"], "INCOMPLETE")

    def test_federated_feed_reused_without_extra_request(self):
        from unittest.mock import patch
        from v2.paket4_sources import federated
        feed = "https://codeberg.org/a/b/raw/branch/main/tv.m3u"
        stream = "https://example.invalid/live.m3u8"
        for limited in (False, True):
            def discover(provider, queries, fetch_text_fn):
                fetch_text_fn(feed, "codeberg.org")
                return dict(query_results=[], errors=[], rate_limited=limited,
                            status="error" if limited else "ok",
                            sources=[{"url":feed}], queries_checked=1)
            with self.subTest(limited=limited), patch("v2.paket4_sources.discover_provider",side_effect=discover), patch("v2.paket4_sources.fetch",return_value=("#EXTM3U\n#EXTINF:-1,A\n"+stream+"\n").encode()) as fetch:
                urls, report = federated("codeberg")
                fetch.assert_called_once()
                self.assertEqual(urls, set() if limited else {stream})
                self.assertEqual(report["status"], "INCOMPLETE" if limited else "OBSERVED")


    def test_gist_bad_files_preserve_valid_siblings(self):
        from unittest.mock import patch
        from v2.paket4_sources import gist
        items = [{"description": "Turkish TV", "files": {
            "bad.m3u": None, "missing.m3u": {},
            "valid.m3u": {"raw_url": "https://gist.githubusercontent.com/example/raw/valid.m3u"}
        }}]
        with patch("v2.paket4_sources.get_json", return_value=items), patch(
                "v2.paket4_sources.feed_urls", return_value={"https://example.invalid/good"}) as feed:
            urls, receipt = gist()
        self.assertEqual(urls, {"https://example.invalid/good"})
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["errors"]["list:INVALID_GIST_FILE"], 1)
        self.assertEqual(receipt["errors"]["feed:INVALID_GIST_FILE_URL"], 1)
        feed.assert_called_once()

    def test_gist_distinguishes_throttling_and_authorization(self):
        from unittest.mock import patch
        from v2.paket4_sources import get_json, error_reason
        url = "https://api.github.com/gists/public"
        for code, remaining, token, reason in (
                (403, "0", "", "API_RATE_LIMITED"),
                (429, None, "test", "API_RATE_LIMITED"),
                (403, "12", "", "GIST_PUBLIC_FORBIDDEN"),
                (403, "12", "test", "GIST_AUTH_FORBIDDEN")):
            with self.subTest(reason=reason), patch.dict("os.environ", {"PACKAGE_A_GIST_READ_TOKEN":token}), patch("v2.paket4_sources.vetted_target",return_value=("https","api.github.com",443,"8.8.8.8","/gists/public")), patch("v2.paket4_sources.PinnedHTTPS") as https:
                response = https.return_value.getresponse.return_value
                response.status = code
                response.getheader.side_effect = lambda name,default=None: remaining if name == "X-RateLimit-Remaining" else default
                with self.assertRaises(ValueError) as caught:
                    get_json(url)
                self.assertEqual(error_reason(caught.exception), reason)
                https.return_value.request.assert_called_once()


    def test_publisher_declared_charset(self):
        from unittest.mock import patch
        from v2.paket4_sources import official_tv
        stream = "https://example.invalid/live.m3u8"
        site = "https://example.invalid/"
        index = directory_index([dict(id="A.tr",country="TR",name="Türk",website=site)],
                                [dict(channel="A.tr",url=stream)],[])
        for encoding, accepted in (("windows-1254", True), ("utf-16", False)):
            with self.subTest(encoding=encoding), patch("v2.paket4_sources.vetted_target",return_value=("https","example.invalid",443,"8.8.8.8","/")), patch("v2.paket4_sources.PinnedHTTPS") as https:
                res = https.return_value.getresponse.return_value
                res.status = 200
                res.getheader.side_effect = lambda name,default=None: "text/html; charset="+encoding if name == "Content-Type" else default
                res.read.return_value = '<title>Türk</title><video src="/live.m3u8"></video>'.encode(encoding)
                urls, details = official_tv(index)
                self.assertEqual(details["pages_failed"], 0 if accepted else 1)
                self.assertEqual(urls, {stream} if accepted else set())


    def test_publisher_html_meta_charset(self):
        from unittest.mock import patch
        from v2.paket4_sources import official_tv
        stream = "https://example.invalid/live.m3u8"
        site = "https://example.invalid/"
        index = directory_index([dict(id="A.tr",country="TR",name="Türk",website=site)],
                                [dict(channel="A.tr",url=stream)],[])
        with patch("v2.paket4_sources.vetted_target",return_value=("https","example.invalid",443,"8.8.8.8","/")), patch("v2.paket4_sources.PinnedHTTPS") as https:
            res = https.return_value.getresponse.return_value
            res.status = 200
            res.getheader.side_effect = lambda name,default=None: "text/html" if name == "Content-Type" else default
            res.read.return_value = '<meta charset="windows-1254"><title>Türk</title><video src="/live.m3u8"></video>'.encode("windows-1254")
            urls, details = official_tv(index)
            self.assertEqual(details["pages_failed"],0)
            self.assertEqual(urls,{stream})


    def test_owner_turkic_discovery_excludes_foreign_countries(self):
        from v2.paket4_sources import TARGET, QUERIES
        self.assertEqual(TARGET, {"TR","AZ","CY-NORTH","TM","KZ","UZ","KG"})
        countries = ("TR", "AZ", "CY-NORTH", "TM", "KZ", "UZ", "KG", "US")
        channels = [dict(id="C."+c,country=c,name="TV "+c) for c in countries]
        streams = [dict(channel="C."+c,url="https://example.invalid/"+c) for c in countries]
        index = directory_index(channels, streams, [])
        adapters = {p:lambda:{r["url"] for r in streams} for p in PROVIDERS}
        rows, _ = collect(index, adapters)
        self.assertEqual({url for url, _ in rows},{"https://example.invalid/"+c for c in TARGET})
        self.assertTrue(all(q for q in QUERIES))

    def test_expanded_tr_playlist_search_terms(self):
        from v2.paket4_sources import QUERIES
        joined = " ".join(QUERIES).lower()
        for term in ("iptv", "m3u8", "türkiye", "playlist", "live tv"):
            self.assertIn(term, joined)
        self.assertTrue(all(q for q in QUERIES))

    def test_expanded_source_inventory_is_not_acceptance(self):
        from v2.paket4_sources import SOURCE_GROUPS, PENDING_SOURCE_GROUPS
        self.assertIn("git.sr.ht", SOURCE_GROUPS["code_platforms"])
        self.assertIn("pastebin.com", SOURCE_GROUPS["playlist_text"])
        self.assertIn("general_live_tv", PENDING_SOURCE_GROUPS)

    def test_additional_public_source_inventory_pending(self):
        from v2.paket4_sources import SOURCE_GROUPS, PENDING_SOURCE_GROUPS
        self.assertIn("huggingface.co", SOURCE_GROUPS["additional_public_repositories"])
        self.assertIn("archive.org", SOURCE_GROUPS["additional_public_repositories"])
        self.assertIn("cdn.jsdelivr.net", SOURCE_GROUPS["authorized_cdn_mirrors"])
        self.assertIn("UzunMuhalefet/Legal-IPTV", SOURCE_GROUPS["candidate_iptv_projects"])
        self.assertIn("candidate_iptv_projects", PENDING_SOURCE_GROUPS)

    def test_diaspora_language_metadata_not_country_or_name_alone(self):
        from v2.paket4_sources import target_channel
        self.assertTrue(target_channel(dict(country="DE", languages=["tur"], name="EURO D")))
        self.assertTrue(target_channel(dict(country="NL", language="tr")))
        self.assertFalse(target_channel(dict(country="DE", name="EURO D", languages=["deu"])))
        self.assertFalse(target_channel(dict(country="US", name="Turkish News", languages=[])))
        self.assertFalse(target_channel(dict(country="BG", languages=["bul"])))

    def test_fixed_public_list_documents_metadata_only(self):
        from unittest.mock import patch
        from v2.paket4_sources import public_lists, PUBLIC_LIST_DOCUMENTS
        stream = "https://example.invalid/live.m3u8"
        radio = "https://example.invalid/radio.m3u8"
        raw = ("#EXTM3U\n#EXTINF:-1,TV\n" + stream + "\n#EXTINF:-1,Radio FM\n" + radio + "\n").encode()
        with patch("v2.paket4_sources.fetch", return_value=raw) as reader:
            urls, report = public_lists(({}, {}, {}))
        self.assertEqual(urls, {stream})
        self.assertEqual(report["status"], "OBSERVED")
        self.assertEqual([x.args[0] for x in reader.call_args_list], list(PUBLIC_LIST_DOCUMENTS))
        self.assertEqual(len(report["documents"]), len(PUBLIC_LIST_DOCUMENTS))
        with patch("v2.paket4_sources.fetch", return_value=b"#EXTM3U\n#EXT-X-VERSION:3\n"):
            urls, report = public_lists(({}, {}, {}))
        self.assertFalse(urls)
        self.assertEqual(report["status"], "INCOMPLETE")

    def test_fixed_target_list_coverage_and_partial_failure(self):
        from unittest.mock import patch
        from v2.paket4_sources import public_lists, PUBLIC_LIST_DOCUMENTS
        self.assertEqual(len(PUBLIC_LIST_DOCUMENTS), 7)
        self.assertTrue(any(x.endswith("/languages/tur.m3u") for x in PUBLIC_LIST_DOCUMENTS))
        for country in ("tr", "az", "tm", "kz", "uz", "kg"):
            self.assertTrue(any(x.endswith("/countries/" + country + ".m3u") for x in PUBLIC_LIST_DOCUMENTS))
        raw = b"#EXTM3U\n#EXTINF:-1,TV\nhttps://example.invalid/live.m3u8\n"
        with patch("v2.paket4_sources.fetch", side_effect=[raw, ValueError("ASSET_HTTP_404")] + [raw]*5):
            urls, receipt = public_lists(({}, {}, {}))
        self.assertEqual(urls, {"https://example.invalid/live.m3u8"})
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(receipt["documents_configured"], 7)
        self.assertEqual(len(receipt["documents"]), 6)

    def test_free_tv_requires_active_exact_turkish_feed(self):
        from unittest.mock import patch
        from v2.paket4_sources import FREE_TV_TURKEY, FREE_TV_MIRRORS, free_tv_turkey
        first, second = "https://example.invalid/a", "https://example.invalid/b"
        table = ("| # | Channel | Link | Logo | EPG id |\n"
                 f"| 1 | TV | [>]({first}) | | One.tr |\n"
                 f"| 2 | TV World | [>]({second}) | | Two.tr |\n")
        index = ({}, {first: {("One.tr", "A")}, second: {("Two.tr", "B")}}, {})
        feeds = {first: {"languages": ["tur"]}, second: {"languages": ["ara", "tur"]}}
        with patch("v2.paket4_sources.fetch", return_value=table.encode()) as read:
            urls, receipt = free_tv_turkey(index, feeds)
            self.assertEqual([call.args[0] for call in read.call_args_list], [FREE_TV_TURKEY, *FREE_TV_MIRRORS])
            self.assertEqual([row["status"] for row in receipt["mirrors"]], ["MATCH", "MATCH"])
        self.assertEqual(urls, {first})
        self.assertEqual(receipt["active_rows"], 2)
        for altered in (table.replace("One.tr", "Wrong.tr"), table.replace("[>]", "[x]")):
            with patch("v2.paket4_sources.fetch", return_value=altered.encode()):
                self.assertFalse(free_tv_turkey(index, feeds)[0])

    def test_free_tv_mirror_evidence_is_independent(self):
        from unittest.mock import patch
        from hashlib import sha256
        from v2.paket4_sources import FREE_TV_MIRRORS, free_tv_mirror_receipts
        digest = sha256(b"canonical").hexdigest()
        with patch("v2.paket4_sources.fetch", side_effect=[b"stale", ValueError("ASSET_HTTP_403")]):
            rows = free_tv_mirror_receipts(digest, {})
        self.assertEqual([r["status"] for r in rows], ["DIFFERENT", "INCOMPLETE"])
        self.assertEqual(rows[1]["error"], "ASSET_HTTP_403")
        with patch("v2.paket4_sources.fetch") as reader:
            rows = free_tv_mirror_receipts(digest, set(FREE_TV_MIRRORS))
            reader.assert_not_called()
        self.assertTrue(all(not r["requested"] for r in rows))

    def test_uzunmuhalefet_read_only_metadata(self):
        from unittest.mock import patch
        from v2.paket4_sources import UZUNMUHALEFET_LIST, uzunmuhalefet_receipt
        url = "https://example.invalid/a"
        data = ("#EXTM3U\n#EXTINF:-1,TV\n" + url + "\n").encode()
        with patch("v2.paket4_sources.fetch", return_value=data) as reader:
            hints, receipt = uzunmuhalefet_receipt(({}, {url: {("TV.tr", "SD")}}, {}))
            reader.assert_called_once_with(UZUNMUHALEFET_LIST, 2_000_000, 8)
        self.assertFalse(hints)
        self.assertEqual(receipt["unique_catalogue_urls"], 1)
        self.assertEqual(receipt["status"], "OBSERVED")
        with patch("v2.paket4_sources.fetch", return_value=b"#EXTM3U\n#EXT-X-ENDLIST"):
            self.assertEqual(uzunmuhalefet_receipt(({}, {}, {}))[1]["error"], "NOT_CHANNEL_LIST")

    def test_public_project_search_is_bounded_and_isolates_failures(self):
        from unittest.mock import Mock
        from urllib.error import HTTPError
        from v2.public_project_metadata import search_projects, SEARCHES
        reader = Mock(side_effect=[
            [{"path_with_namespace": "one/public"}, {"path_with_namespace": "one/internal", "visibility": "internal"}],
            HTTPError("", 403, "", {}, None),
            {"data": []}, {"ok": False, "data": []}, {"data": []},
            [{"id": "example/tr"}, {"id": "restricted", "gated": True}],
            {"entries": []}, {"response": {"docs": [{"identifier": "public-item"}]}},
            {"metadata": {"identifier": "public-item"}, "files": [{"name": "tr.m3u"}, {"name": "clip.mp4"}]},
        ])
        hints, receipt = search_projects(reader)
        self.assertEqual(reader.call_count, len(SEARCHES) + 1)
        self.assertFalse(hints)
        self.assertEqual(receipt["status"], "INCOMPLETE")
        sources = receipt["platforms"]
        self.assertEqual(sources["framagit"]["public_projects"], ["one/public"])
        self.assertEqual(sources["gitgud"]["error"], "HTTP_403")
        self.assertEqual(sources["disroot"]["status"], "INCOMPLETE")
        self.assertEqual(sources["huggingface"]["public_projects"], ["example/tr"])
        self.assertEqual(sources["archive_org"]["public_projects"], ["public-item"])
        item = sources["archive_org"]["item_manifests"][0]
        self.assertEqual(item["public_playlist_files"], 1)
        self.assertFalse(item["uploader_license_stated"])

    def test_full_public_project_page_is_incomplete_coverage(self):
        from unittest.mock import patch, Mock
        from v2.public_project_metadata import search_projects
        rows = [{"id": f"public/project-{i}"} for i in range(10)]
        reader = Mock(return_value=rows)
        with patch("v2.public_project_metadata.SEARCHES",
                   {"example": ("https://example.invalid/search", (), "id")}):
            hints, receipt = search_projects(reader)
        self.assertFalse(hints)
        self.assertEqual(receipt["status"], "INCOMPLETE")
        source = receipt["platforms"]["example"]
        self.assertEqual(source["count"], 10)
        self.assertTrue(source["potentially_truncated"])
        reader.assert_called_once()

    def test_archive_manifest_invalid_metadata_isolated(self):
        from unittest.mock import Mock
        from v2.public_project_metadata import archive_item_metadata
        reader = Mock(side_effect=[
            {"metadata": [], "files": []},
            {"metadata": {"identifier": "next"}, "files": []},
        ])
        rows = archive_item_metadata(["first", "next"], reader)
        self.assertEqual(rows[0]["status"], "INCOMPLETE")
        self.assertEqual(rows[0]["error"], "ValueError")
        self.assertEqual(rows[1]["status"], "OBSERVED")

    def test_archive_manifest_stops_on_quota_and_validates_identifier(self):
        from unittest.mock import Mock
        from urllib.error import HTTPError
        from v2.public_project_metadata import archive_item_metadata
        reader = Mock(side_effect=HTTPError("", 429, "", {}, None))
        results = archive_item_metadata(["../other", "first", "next"], reader)
        self.assertEqual([r["error"] for r in results], ["INVALID_IDENTIFIER", "HTTP_429"])
        reader.assert_called_once_with("https://archive.org/metadata/first")

    def test_exact_feed_language_overrides_origin_for_every_provider(self):
        from v2.paket4_sources import target_stream
        channel = {"country": "TR", "languages": ["tur"]}
        url = "https://example.invalid/a"
        for languages in (["eng"], ["ara", "tur"], [None]):
            self.assertFalse(target_stream(channel, url, {url: {"languages": languages}}))
        self.assertTrue(target_stream({"country": "AZ"}, url, {url: {"languages": ["aze"]}}))
        self.assertFalse(target_stream({"country": "DE"}, url, {url: {"languages": ["deu", "tur"]}}))
        self.assertTrue(target_stream(channel, url, {url: {"languages": ["tur"]}}))

    def test_conflicting_feed_rows_cannot_fall_back_to_target_country(self):
        from v2.paket4_sources import feed_language_index

        channel = {"id": "Example.tr", "name": "Example", "country": "TR"}
        first = "https://example.invalid/first"
        second = "https://example.invalid/second"
        streams = [
            {"channel": channel["id"], "feed": feed, "url": url}
            for feed, url in [("A", first), ("B", second)]
        ]
        index = directory_index([channel], streams, [])
        feeds = [
            {"channel": channel["id"], "id": feed, "languages": [language]}
            for feed, language in [("A", "tur"), ("A", "eng"), ("B", "tur")]
        ]
        adapters = {provider: lambda: {first, second} for provider in PROVIDERS}
        for records in (feeds, list(reversed(feeds))):
            rows, _ = collect(index, adapters, feed_metadata=feed_language_index(index, records))
            self.assertEqual(rows, [(second, sorted(PROVIDERS))])

    def test_exact_feed_language_does_not_leak_to_siblings(self):
        from v2.paket4_sources import feed_language_index, target_stream
        channel = dict(id="Example.de", country="DE", name="Example")
        a, b = "https://example.invalid/a", "https://example.invalid/b"
        index = directory_index([channel], [dict(channel=channel["id"], feed="A", url=a),
                                            dict(channel=channel["id"], feed="B", url=b)], [])
        feeds = [dict(channel=channel["id"], id="A", languages=["tur"]),
                 dict(channel=channel["id"], id="B", languages=["deu"])]
        evidence = feed_language_index(index, feeds)
        self.assertTrue(target_stream(channel, a, evidence))
        self.assertFalse(target_stream(channel, b, evidence))
        adapters = {p: lambda: {a,b} for p in PROVIDERS}
        rows, _ = collect(index, adapters, feed_metadata=evidence)
        self.assertEqual([url for url, _ in rows], [a])
        self.assertFalse(target_stream(channel, a, feed_language_index(index, feeds+[feeds[0]])))
        self.assertFalse(target_stream(channel, a, {a: dict(languages=["tur"], drm=True)}))

    def test_diaspora_name_hint_review_not_admission(self):
        from hashlib import sha256
        from v2.paket4_sources import diaspora_hint
        channels = [dict(id="D.de", country="DE", name="EURO D"),
                    dict(id="N.de", country="DE", name="Foreign News"),
                    dict(id="R.de", country="DE", name="Türk Radio")]
        streams = [dict(channel=row["id"], url="https://example.invalid/"+row["id"]) for row in channels]
        index = directory_index(channels, streams, [])
        adapters = {p:lambda:{row["url"] for row in streams} for p in PROVIDERS}
        rows, status = collect(index, adapters)
        self.assertEqual(rows, [])
        self.assertTrue(diaspora_hint(channels[0]))
        expected = sha256(streams[0]["url"].encode()).hexdigest()
        for receipt in status.values():
            self.assertEqual(receipt["diaspora_review_count"], 1)
            self.assertEqual(receipt["diaspora_review_url_sha256"], [expected])
        _, blocked_status = collect(index, adapters, blocked={expected})
        self.assertTrue(all(v["diaspora_review_count"] == 0 for v in blocked_status.values()))


class OfficialPublisherAddressTests(unittest.TestCase):
    def test_exact_tgrt_page_is_updated_without_general_cross_host_redirects(self):
        from v2.paket4_sources import official_publisher_pages

        stream = "https://streams.example/tgrt.m3u8"
        for path, expected in (
            ("/", "https://www.tgrthaber.com/"),
            ("/other", "https://www.tgrthaber.com.tr/other"),
        ):
            with self.subTest(path=path):
                index = directory_index(
                    [{"id": "TGRTHaber.tr", "country": "TR", "name": "TGRT Haber",
                      "website": "https://www.tgrthaber.com.tr" + path}],
                    [{"channel": "TGRTHaber.tr", "url": stream}], [],
                )
                pages = official_publisher_pages(index)
                self.assertEqual(list(pages), [expected])
                self.assertEqual(pages[expected][0][0], stream)
