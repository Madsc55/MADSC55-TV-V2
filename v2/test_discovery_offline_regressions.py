#!/usr/bin/env python3
"""Offline fixtures for V2 discovery regressions. No network or playlist writes."""
import email.message
import hashlib
import io
import json
import os
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest
import urllib.error
from unittest.mock import Mock, call, patch
if __package__:
    from . import discover as module, source_metadata_checkpoint as checkpoint_module
else:
    import discover as module
    import source_metadata_checkpoint as checkpoint_module

entries, discover, turkish_candidate = module.entries, module.discover, module.turkish_candidate
MAX_AGE, audit, select_sources = checkpoint_module.MAX_AGE, checkpoint_module.audit, checkpoint_module.select_sources

def playlist(*items):
    return "#EXTM3U\n" + "".join(
        f'#EXTINF:-1 tvg-id="{tvg}" group-title="{group}",{name}\n{url}\n'
        for tvg, group, name, url in items
    )

class DiscoveryOfflineRegression(unittest.TestCase):
    def test_turkic_language_labels_in_known_country_only(self):
        from v2.owner_metadata_filter import target_channel
        for country, labels in (
            ("AZ", ("Azerbaijani", "AZ-AZ", "azərbaycanca")),
            ("TM", ("Turkmen", "TK-TM", "Türkmençe")),
            ("KZ", ("Kazakh", "KK-KZ", "қазақша")),
            ("UZ", ("Uzbek", "UZ-UZ", "o‘zbekcha")),
            ("KG", ("Kyrgyz", "KY-KG", "кыргызча")),
        ):
            for language in labels:
                with self.subTest(country=country, language=language):
                    row = dict(name="Fixture TV", group="", tvg_id="", country=country, language=language)
                    self.assertTrue(target_channel(row))
                    self.assertTrue(turkish_candidate(row, "world"))
                    self.assertFalse(turkish_candidate(dict(row, country="DE"), "world"))
                    self.assertFalse(turkish_candidate(dict(row, country=""), "world"))
                    self.assertFalse(turkish_candidate(dict(row, language=language+",eng"), "world"))

    def test_offline_snapshot_and_comparison_fail_closed(self):
        import sys
        from unittest.mock import patch
        for flags in (["--offline", "--snapshot-output"], ["--offline", "--previous-report", "old.json"], ["--limit", "-1"]):
            with self.subTest(flags=flags), patch.object(sys, "argv", ["discover.py", *flags]):
                with self.assertRaises(SystemExit) as raised:
                    module.main()
                self.assertEqual(raised.exception.code, 2)

    def test_source_loss_audit_integration_contract(self):
        import inspect
        body = inspect.getsource(module.main)
        self.assertIn("--previous-report", body)
        self.assertIn("source_loss_audit", body)
        self.assertIn("compare(previous, result)", body)

    def test_snapshot_gate_checks_source_loss_before_writing(self):
        import inspect
        body = inspect.getsource(module.main)
        gate = body.index('if args.snapshot_output and args.previous_report:')
        write = body.index('private.write_text(')
        self.assertLess(gate, write)
        self.assertIn('Snapshot blocked: source-loss regression requires review', body)

    def test_permanent_source_failures_do_not_retry(self):
        import socket
        from urllib.error import HTTPError, URLError
        from unittest.mock import patch

        url = "https://example.invalid/list.m3u"
        for error in (HTTPError(url, 403, "Forbidden", {}, None),
                      URLError(socket.gaierror(socket.EAI_NONAME, "No host")),
                      ValueError("Source too large")):
            with self.subTest(error=type(error)), patch.object(
                    module, "fetch", side_effect=error) as request, patch.object(module.time, "sleep") as sleep:
                with self.assertRaises(type(error)):
                    module.read_source(url)
                request.assert_called_once_with(url)
                sleep.assert_not_called()

    def test_transient_source_failure_honours_wait_and_preserves_rows(self):
        from urllib.error import HTTPError
        from unittest.mock import patch

        url = "https://example.invalid/list.m3u"
        data = playlist(("tr.fixture", "TR", "Fixture", "https://example.invalid/tv.m3u8"))
        with patch.object(module, "fetch", side_effect=[
                HTTPError(url, 503, "Unavailable", {"Retry-After": "9"}, None),
                data]) as request, patch.object(module.time, "sleep") as sleep:
            content, rows = module.read_source(url)
            self.assertEqual(content, data)
            self.assertEqual(len(rows), 1)
            self.assertEqual(request.call_count, 2)
            sleep.assert_called_once_with(9)

    def test_transient_failure_has_bounded_attempts(self):
        from unittest.mock import patch, call

        with patch.object(module, "fetch", side_effect=TimeoutError) as request, patch.object(module.time, "sleep") as sleep:
            with self.assertRaises(TimeoutError):
                module.read_source("https://example.invalid/list.m3u")
            self.assertEqual(request.call_count, 3)
            self.assertEqual(sleep.call_args_list, [call(1), call(2)])

    def test_http_success_without_inventory_is_not_retried_or_counted(self):

        url = "https://example.invalid/list.m3u"
        for body in ("<html>Unavailable</html>", "#EXTM3U\n",
                     "#EXTM3U\n#EXT-X-TARGETDURATION:5\n#EXTINF:5,segment\nhttps://example.invalid/media.ts\n",
                     "#EXTINF:-1,Empty host\nhttps:///stream\n"):
            with (self.subTest(body=body),
                  patch.object(module, "fetch", return_value=body) as fetch,
                  patch.object(module.time, "sleep") as sleep):
                with self.assertRaises(module.NoChannelInventory):
                    module.read_source(url)
                fetch.assert_called_once_with(url)
                sleep.assert_not_called()

    def test_source_error_and_recovery_keep_saved_baseline(self):

        url = "https://example.github.io/list.m3u"
        data = playlist(("example.tr", "TR", "Fixture", "https://example.invalid/live.m3u8"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            live, config, baseline, output = (root / f for f in ("live.m3u", "sources.json", "prior.json", "current.json"))
            live.write_text(playlist(("main.tr", "TR", "Main", "https://example.invalid/existing")))
            backup = root / "backup.m3u"
            backup.write_text(playlist(("backup.tr", "TR", "Backup", "https://example.invalid/backup")))
            config.write_text(json.dumps({"sources": [{"url": url, "id": "fixture", "scope": "TR", "connector": "github-pages"}]}))
            old = json.dumps({"source_audit": [{"source": "fixture", "distinct_stream_urls": 1}]})
            baseline.write_text(old)
            from v2.dedup_archive import SCHEMA
            from v2.secure_archive import encrypt
            secret = "local-regression-archive-fixture"
            deleted, dedup = root / "deleted.enc", root / "dedup.enc"
            for path, schema in ((deleted, 1), (dedup, SCHEMA)):
                path.write_bytes(encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), secret))
            state=root/"v2/tasks/state.json"
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({"owner_system_first_plan_20261208":{"section2_enabled":True,"channel_search_enabled":True,"owner_section2_authorized":True,"owner_authorized_package":7,"scheduler_enabled":False}}))
            env={"V2_ARCHIVE_PASSPHRASE":secret,"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2","GITHUB_ACTOR":"Madsc55","GITHUB_TRIGGERING_ACTOR":"Madsc55"}
            with (patch.object(module, "ROOT", root), patch.object(module, "LIVE", live), patch.object(module, "BACKUPS", backup), patch.object(module, "SOURCES", config),
                  patch.object(module, "DYNAMIC", root / "not-present.json"), patch.object(module, "OUTPUT", output),
                  patch.dict(module.os.environ, env),
                  patch.object(sys, "argv", ["discover.py", "--previous-report", str(baseline),
                                              "--deleted-broken-archive", str(deleted), "--dedup-archive", str(dedup)])):
                released=state.read_text()
                state.write_text(json.dumps({"owner_system_first_plan_20261208":{"section2_enabled":False,"channel_search_enabled":False}}))
                with patch("v2.package2_connectors.read_catalogue") as reader:
                    with self.assertRaisesRegex(ValueError,"hold"):
                        module.main()
                    reader.assert_not_called()
                self.assertFalse(output.exists())
                state.write_text(released)
                with patch("v2.package2_connectors.read_catalogue", side_effect=module.NoChannelInventory("Proxy error")):
                    with self.assertRaisesRegex(SystemExit, "Source-loss regression"):
                        module.main()
                failed = json.loads(output.read_text())
                self.assertEqual(failed["source_count"], 0)
                self.assertEqual(failed["source_audit"][0]["error"], "NoChannelInventory")
                self.assertEqual(failed["source_loss_audit"]["findings"][0]["reason"], "FETCH_FAILED")
                self.assertEqual(baseline.read_text(), old)
                with patch("v2.package2_connectors.read_catalogue", return_value=module.parse_inventory(data)):
                    module.main()
                recovered = json.loads(output.read_text())
                self.assertEqual(recovered["source_loss_audit"]["status"], "NO_LARGE_REGRESSION")
                self.assertEqual(recovered["source_count"], 1)
                self.assertEqual(baseline.read_text(), old)
                with (patch.object(sys, "argv", ["discover.py", "--previous-report", str(output)]),
                      patch.object(module, "fetch") as fetch, self.assertRaises(SystemExit) as exc):
                    module.main()
                self.assertEqual(exc.exception.code, 2)
                fetch.assert_not_called()
                self.assertEqual(json.loads(output.read_text()), recovered)

    def test_display_comma_does_not_change_identity_or_read_name_as_metadata(self):
        data = '#EXTM3U\n#EXTINF:-1 tvg-name="News, Local" group-title="TR",News, Local tvg-id="fake"\nhttps://example.invalid/news\n'
        [row] = list(entries(data))
        self.assertEqual(row["name"], 'News, Local tvg-id="fake"')
        self.assertEqual(row["group"], "TR")
        self.assertEqual(row["tvg_id"], "")

    def test_manual_entrypoints_work_without_external_pythonpath(self):
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        root = Path(__file__).resolve().parents[1]
        for args in (["v2/discover.py", "--help"], ["-m", "v2.discover", "--help"],
                     ["v2/source_metadata_checkpoint.py", "--help"],
                     ["-m", "v2.source_metadata_checkpoint", "--help"]):
            with self.subTest(args=args):
                run = subprocess.run([sys.executable, *args], env=env, cwd=root,
                                     capture_output=True, text=True, timeout=15)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertIn("usage:", run.stdout)

    def test_world_turkey_metadata(self):
        self.assertTrue(turkish_candidate({"name":"Turkey Live TV", "group":"World", "tvg_id":""}, "world"))
        self.assertTrue(turkish_candidate({"name":"TRT Haber", "group":"News", "tvg_id":""}, "world"))
        self.assertTrue(turkish_candidate({"name":"Azərbaycan TV", "group":"World", "tvg_id":""}, "world"))
        self.assertFalse(turkish_candidate({"name":"English News", "group":"World", "tvg_id":""}, "world"))

    def test_country_candidate_is_not_language_proof(self):
        self.assertTrue(turkish_candidate({"name":"Unknown", "group":"", "tvg_id":""}, "AZ"))

    def test_provenance_and_dedup(self):
        u="https://example.invalid/live.m3u8"
        data=playlist(("tr.example", "TR", "TRT Haber", u))
        result=discover([("first",data),("second",data)],"#EXTM3U\n",{"first":"TR","second":"TR"})
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["source_ids"],["first","second"])
        self.assertEqual(result[0]["url_sha256"],hashlib.sha256(u.encode()).hexdigest())
        self.assertNotIn("url",result[0])

    def test_shared_url_keeps_conflicting_claims_out_of_the_new_candidate_pool(self):
        url = "https://example.invalid/live?token=fixture-only"
        wanted = playlist(("sample.tr", "TR", "TRT Haber", url))
        other = playlist(("sample.gb", "World", "Different service", url))
        scopes = {"local": "TR", "external": "world"}
        for sources in ([("local", wanted), ("external", other)],
                        [("external", other), ("local", wanted)]):
            pool, claims = module.candidate_pool(sources, "#EXTM3U\n", scopes)
            self.assertEqual(pool, [])
            self.assertEqual({row["name"] for row in claims}, {"TRT Haber", "Different service"})
            self.assertEqual(discover(sources, "#EXTM3U\n", scopes), [])
            review = module.summarize_shared_urls(claims)
            self.assertEqual(review["cross_channel_url_collision_count"], 1)
            self.assertNotIn("fixture-only", json.dumps(review))

    def test_url_normalization_merges_provenance_without_erasing_distinct_queries(self):
        a = playlist(("same.tr", "TR", "Same", "https://EXAMPLE.invalid/one?program=1"))
        b = playlist(("same.tr", "TR", "Same", "https://example.invalid/one?program=1"))
        c = playlist(("same.tr", "TR", "Same", "https://example.invalid/one?program=2"))
        scopes = {name: "TR" for name in ("a", "b", "c")}
        rows = discover([("a", a), ("b", b), ("c", c)], "#EXTM3U\n", scopes)
        self.assertEqual([row["source_ids"] for row in rows], [["a", "b"], ["c"]])
        self.assertEqual(len(discover([("a", a), ("c", c)], b, scopes)), 1)

    def test_radio_group_and_competing_vlc_programs_are_not_admitted(self):
        url = "https://example.invalid/shared"
        tv = playlist(("same.tr", "TR", "Same", url))
        radio = playlist(("same.tr", "RADYO", "Same", url))
        scopes = {"one": "TR", "two": "TR"}
        self.assertEqual(discover([("one", radio)], "#EXTM3U\n", scopes), [])
        self.assertEqual(discover([("one", tv), ("two", radio)], "#EXTM3U\n", scopes), [])
        first = tv.replace(url, "#EXTVLCOPT:program=1\n" + url)
        second = tv.replace(url, "#EXTVLCOPT:program=2\n" + url)
        self.assertEqual(discover([("one", first), ("two", second)], "#EXTM3U\n", scopes), [])

    def test_explicit_m3u_radio_encryption_and_drm_are_held_before_candidate_output(self):
        base = playlist(("sample.tr", "TR", "Sample TV", "https://example.invalid/live"))
        for attr in ('tvg-radio="yes"', 'RADIO="true"', 'media-type="audio-only"',
                     'encrypted="1"', 'DRM-PROTECTED="true"', 'drm="false" drm="yes"'):
            with self.subTest(attr=attr):
                marked = base.replace('group-title="TR"', 'group-title="TR" ' + attr)
                [parsed] = list(entries(marked))
                self.assertTrue(parsed["policy_excluded"])
                self.assertEqual(discover([("source", marked)], "#EXTM3U\n", {"source": "TR"}), [])
        for key_name in ("#KODIPROP:inputstream.adaptive.license_key",
                         "#EXTVLCOPT:drm-key-system"):
            with self.subTest(key_name=key_name):
                marked = base.replace("https://example.invalid/live",
                                      key_name + "=fixture-private-license\nhttps://example.invalid/live")
                [parsed] = list(entries(marked))
                self.assertTrue(parsed["policy_excluded"])
                self.assertNotIn("fixture-private-license", json.dumps(parsed))
                self.assertEqual(discover([("source", marked)], "#EXTM3U\n", {"source": "TR"}), [])

    def test_false_flags_and_ordinary_property_values_do_not_hide_clear_metadata_candidates(self):
        base = playlist(("sample.tr", "TR", "Sample TV", "https://example.invalid/live"))
        text = base.replace('group-title="TR"', 'group-title="TR" radio="false" encrypted="false"')
        text = text.replace("https://example.invalid/live",
                            "#EXTVLCOPT:http-user-agent=fixture-drm-word\nhttps://example.invalid/live")
        [row] = discover([("source", text)], "#EXTM3U\n", {"source": "TR"})
        self.assertEqual(row["name"], "Sample TV")
        self.assertFalse(row["language_verified"])
        marked = base.replace('group-title="TR"', 'group-title="TR" tvg-radio="true"')
        self.assertEqual(discover([("unmarked", text), ("marked", marked)], "#EXTM3U\n",
                                  {"unmarked": "TR", "marked": "TR"}), [])

    def test_live_stream_exclusion(self):
        u="https://example.invalid/live.m3u8"
        data=playlist(("tr.example","TR","TRT Haber",u))
        self.assertEqual(discover([("first",data)],data,{"first":"TR"}),[])

    def test_turkish_url_not_language_proof(self):
        self.assertFalse(turkish_candidate({"name":"English News","group":"World","tvg_id":""},"world"))

    def test_multiple_urls_same_name_retained(self):
        a=playlist(("same.id","TR","Same","https://example.invalid/a.m3u8"))
        b=playlist(("same.id","TR","Same","https://example.invalid/b.m3u8"))
        result=discover([("a",a),("b",b)],"#EXTM3U\n",{"a":"TR","b":"TR"})
        self.assertEqual(len(result),2)

    def test_non_http_stream_ignored(self):
        data='#EXTM3U\n#EXTINF:-1,TRT Haber\nfile:///tmp/stream\n'
        self.assertEqual(list(entries(data)),[])

    def test_malformed_and_non_stream_lines(self):
        data='#EXTM3U\n#EXTINF:-1,TRT Haber\n#EXTVLCOPT:http-user-agent=Foo\nhttps://example.invalid/a.m3u8\n'
        self.assertEqual(len(list(entries(data))),1)




SOURCES = [
    {"id": "tr", "kind": "m3u", "scope": "TR", "url": "https://example.invalid/tr"},
    {"id": "az", "kind": "m3u", "scope": "AZ", "url": "https://example.invalid/az"},
]
CONTENT = ("not stored", [{"url": "https://stream.example.invalid/hls?token=fixture-only"},
                          {"url": "https://stream.example.invalid/hls?token=fixture-only"}])


class SourceMetadataCheckpointTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "checkpoint.json"

    def test_interruption_resumes_without_refetching_completed_source(self):
        read = Mock(side_effect=[CONTENT, KeyboardInterrupt()])
        with self.assertRaises(KeyboardInterrupt):
            audit(SOURCES, self.path, reader=read, clock=lambda: 100)
        partial = self.path.read_text()
        self.assertNotIn("stream.example", partial)
        self.assertNotIn("not stored", partial)
        self.assertEqual(set(json.loads(partial)["checks"]), {"tr"})
        read = Mock(return_value=CONTENT)
        result = audit(SOURCES, self.path, reader=read, clock=lambda: 101)
        read.assert_called_once_with(SOURCES[1]["url"])
        self.assertEqual(result["status"], "METADATA_COVERAGE_COMPLETE")
        self.assertEqual(result["reused_recent_metadata"], ["tr"])
        self.assertEqual(result["source_audit"][0]["distinct_stream_urls"], 1)
        self.assertFalse(result["stream_playback_tested"])
        self.assertFalse(result["redistribution_authorization_verified"])

    def test_failed_inventory_is_retried_and_successes_expire(self):
        read = Mock(side_effect=[ValueError("Invalid catalogue"), CONTENT])
        first = audit(SOURCES, self.path, reader=read, clock=lambda: 100)
        self.assertEqual(first["status"], "RETRY_REQUIRED")
        self.assertEqual(first["retry_sources"], ["tr"])
        read = Mock(return_value=CONTENT)
        second = audit(SOURCES, self.path, reader=read, clock=lambda: 101)
        self.assertEqual(second["status"], "METADATA_COVERAGE_COMPLETE")
        read.assert_called_once_with(SOURCES[0]["url"])
        read.reset_mock()
        audit(SOURCES, self.path, reader=read, clock=lambda: 101 + MAX_AGE)
        self.assertEqual(read.call_args_list, [call(s["url"]) for s in SOURCES])

    def test_saved_checkpoint_cannot_authorize_changed_sources(self):
        read = Mock(return_value=CONTENT)
        audit(SOURCES, self.path, reader=read, clock=lambda: 100)
        read.reset_mock()
        changed = [dict(SOURCES[0], url="https://example.invalid/changed"), SOURCES[1]]
        with self.assertRaisesRegex(ValueError, "does not match"):
            audit(changed, self.path, reader=read, clock=lambda: 101)
        read.assert_not_called()

    def test_failed_atomic_replace_keeps_previous_results(self):
        read = Mock(side_effect=[CONTENT, ValueError("unavailable")])
        audit(SOURCES, self.path, reader=read, clock=lambda: 100)
        original = self.path.read_bytes()
        with patch.object(checkpoint_module.os, "replace", side_effect=OSError):
            with self.assertRaises(OSError):
                audit(SOURCES, self.path, reader=Mock(return_value=CONTENT), clock=lambda: 101)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_baseline_detects_a_drop_and_retries_only_the_degraded_source(self):
        baseline = self.path.with_name("known-good.json")
        healthy = ("body", [{"url": f"https://stream.example.invalid/{i}"} for i in range(10)])
        reduced = ("body", [{"url": "https://stream.example.invalid/0"}])
        audit(SOURCES, baseline, reader=Mock(return_value=healthy), clock=lambda: 100)
        pristine = baseline.read_bytes()
        first = audit(SOURCES, self.path, baseline=baseline,
                      reader=Mock(side_effect=[reduced, healthy]), clock=lambda: 101)
        self.assertEqual(first["status"], "SOURCE_LOSS_REVIEW_REQUIRED")
        self.assertEqual(first["retry_sources"], ["tr"])
        self.assertEqual(first["source_loss_audit"]["findings"],
                         [{"source": "tr", "reason": "SOURCE_DROP", "previous": 10, "current": 1}])
        retry = Mock(return_value=healthy)
        recovered = audit(SOURCES, self.path, baseline=baseline, reader=retry, clock=lambda: 102)
        retry.assert_called_once_with(SOURCES[0]["url"])
        self.assertEqual(recovered["status"], "METADATA_COVERAGE_COMPLETE")
        self.assertEqual(recovered["reused_recent_metadata"], ["az"])
        self.assertEqual(recovered["source_loss_audit"]["status"], "NO_LARGE_REGRESSION")
        self.assertEqual(baseline.read_bytes(), pristine)

    def test_origin_throttle_is_reused_and_other_origins_continue(self):
        same_origin = dict(SOURCES[1], url="https://EXAMPLE.invalid:443/az")
        independent = dict(SOURCES[0], id="independent", url="https://other.invalid/tr")
        sources = [SOURCES[0], same_origin, independent]
        baseline = self.path.with_name("known-good.json")
        audit(sources, baseline, reader=Mock(return_value=CONTENT), clock=lambda: 99)
        pristine = baseline.read_bytes()
        body = io.BytesIO(b"private provider response")
        headers = email.message.Message()
        headers["Retry-After"] = "120"
        error = urllib.error.HTTPError(SOURCES[0]["url"], 429, "Too Many Requests", headers, body)
        read = Mock(side_effect=[error, CONTENT])
        first = audit(sources, self.path, baseline=baseline, reader=read, clock=lambda: 100.25)
        self.assertTrue(body.closed)
        self.assertEqual(read.call_args_list, [call(sources[0]["url"]), call(independent["url"])])
        self.assertEqual(first["checked_this_run"], 2)
        self.assertEqual(first["retry_sources"], ["tr", "az"])
        self.assertEqual(first["deferred_by_origin_cooldown"], ["az"])
        self.assertEqual([x["status"] for x in first["source_audit"]],
                         ["FETCH_FAILED", "COOLDOWN_PENDING", "METADATA_PARSED"])
        self.assertEqual(first["source_audit"][0]["retry_not_before"], 221)
        self.assertEqual({x["reason"] for x in first["source_loss_audit"]["findings"]},
                         {"FETCH_FAILED", "COOLDOWN_PENDING"})
        self.assertNotIn("private provider response", self.path.read_text())
        self.assertNotIn("fixture-only", self.path.read_text())
        interrupted = Mock(return_value=CONTENT)
        prior = self.path.read_bytes()
        resume = audit(sources, self.path, baseline=baseline, reader=interrupted, clock=lambda: 220.9)
        interrupted.assert_not_called()
        self.assertEqual(resume["deferred_by_origin_cooldown"], ["tr", "az"])
        self.assertEqual(resume["reused_recent_metadata"], ["independent"])
        self.assertEqual(self.path.read_bytes(), prior)
        recovered = audit(sources, self.path, baseline=baseline, reader=interrupted, clock=lambda: 221)
        self.assertEqual(interrupted.call_args_list, [call(src["url"]) for src in sources[:2]])
        self.assertEqual(recovered["status"], "METADATA_COVERAGE_COMPLETE")
        self.assertEqual(baseline.read_bytes(), pristine)

    def test_malformed_cooldown_rejected_before_fetch(self):
        doc = {"version": 1, "configuration_sha256": checkpoint_module.digest(SOURCES),
               "checks": {"tr": {"status": "FETCH_FAILED", "checked_at": 100}}}
        read = Mock(return_value=CONTENT)
        for deadline in [True, -1, 100, "200", 100.5]:
            with self.subTest(deadline=deadline):
                doc["checks"]["tr"]["retry_not_before"] = deadline
                self.path.write_text(json.dumps(doc))
                with self.assertRaisesRegex(ValueError, "Invalid source cooldown"):
                    audit(SOURCES, self.path, reader=read)
        read.assert_not_called()

    def test_checkpoint_reader_does_not_retry_rate_limit_in_process(self):
        headers = email.message.Message()
        headers["Retry-After"] = "60"
        error = urllib.error.HTTPError(SOURCES[0]["url"], 429, "Too Many Requests", headers, io.BytesIO())
        with patch.object(module, "fetch", side_effect=error) as fetch, patch.object(module.time, "sleep") as sleep:
            with self.assertRaises(urllib.error.HTTPError):
                checkpoint_module.read_catalogue(SOURCES[0]["url"])
            fetch.assert_called_once_with(SOURCES[0]["url"])
            sleep.assert_not_called()

    def test_cooldown_history_is_bounded_before_fetch(self):
        self.path.write_bytes(b"x" * (checkpoint_module.MAX_CHECKPOINT_BYTES + 1))
        read = Mock(return_value=CONTENT)
        with self.assertRaisesRegex(ValueError, "exceeds size limit"):
            audit(SOURCES, self.path, reader=read)
        read.assert_not_called()

    def test_baseline_must_be_complete_and_cannot_alias_the_output(self):
        baseline = self.path.with_name("prior.json")
        read = Mock(return_value=CONTENT)
        with self.assertRaisesRegex(ValueError, "separate saved checkpoint"):
            audit(SOURCES, self.path, baseline=self.path, reader=read)
        with self.assertRaisesRegex(ValueError, "successful result for every"):
            audit(SOURCES, self.path, baseline=baseline, reader=read)
        audit(SOURCES, baseline, reader=Mock(side_effect=[CONTENT, OSError()]), clock=lambda: 100)
        with self.assertRaisesRegex(ValueError, "successful result for every"):
            audit(SOURCES, self.path, baseline=baseline, reader=read)
        self.path.hardlink_to(baseline)
        with self.assertRaisesRegex(ValueError, "separate saved checkpoint"):
            audit(SOURCES, self.path, baseline=baseline, reader=read)
        read.assert_not_called()

    def test_only_explicit_reviewed_target_catalogues_can_be_selected(self):
        additional = [dict(SOURCES[0], id=scope, scope=scope,
                           url="https://example.invalid/" + scope)
                      for scope in ("CY-NORTH", "TM", "KZ", "UZ", "KG", "SE", "world")]
        non_catalogue = dict(SOURCES[0], id="api", kind="search_api",
                             url="https://example.invalid/api")
        configured = {"sources": SOURCES + additional + [non_catalogue]}
        self.assertEqual(select_sources(configured, ["az", "tr"]), SOURCES)
        self.assertEqual(select_sources(configured, [row["id"] for row in additional]), additional)
        for selection in ([], ["missing"], ["api"], ["tr", "tr"]):
            with self.subTest(selection=selection), self.assertRaises(ValueError):
                select_sources(configured, selection)

class ConfiguredSourceAccessTests(unittest.TestCase):
    def test_only_selected_configured_catalogues_are_read(self):
        if __package__:
            from .configured_source_access import observe
        else:
            from configured_source_access import observe
        fixture = playlist(("sample.tr", "TR", "Sample", "https://stream.invalid/live?token=fixture-only"))
        config = {"sources": [
            {"id": "tr", "kind": "m3u", "scope": "TR", "url": "https://catalogue.invalid/tr"},
            {"id": "az", "kind": "m3u", "scope": "AZ", "url": "https://catalogue.invalid/az"},
            {"id": "world", "kind": "m3u", "scope": "world", "url": "https://catalogue.invalid/world"},
        ]}
        config["sources"].extend(
            {"id": scope, "kind": "m3u", "scope": scope, "url": "https://catalogue.invalid/" + scope}
            for scope in ("CY-NORTH", "TM", "KZ", "UZ", "KG", "SE"))
        config["sources"].append({"id": "api", "kind": "search_api", "scope": "TR",
                                  "url": "https://catalogue.invalid/api"})
        allowed = {row["url"] for row in config["sources"] if row["kind"] == "m3u"}
        def checked_read(url):
            self.assertIn(url, allowed)
            if url.endswith("/az"):
                return "text/html", b"<html>not a catalogue</html>"
            return "text/plain", fixture.encode()
        reader = Mock(side_effect=checked_read)
        result = observe(config, reader)
        self.assertEqual({call.args[0] for call in reader.call_args_list}, allowed)
        self.assertEqual(reader.call_count, len(allowed))
        self.assertEqual([row["status"] for row in result["sources"]],
                         ["METADATA_PARSED", "NOT_CHANNEL_LIST"] + ["METADATA_PARSED"] * 7)
        self.assertNotIn("fixture-only", json.dumps(result))
        self.assertFalse(result["playback_tested"])
        self.assertFalse(result["redistribution_authorization_verified"])

    def test_http_refusal_redirect_and_media_are_not_catalogue_success(self):
        import urllib.error
        if __package__:
            from .configured_source_access import NoRedirect, inspect_source
        else:
            from configured_source_access import NoRedirect, inspect_source
        source = {"id": "test", "scope": "TR", "url": "https://catalogue.invalid/list"}
        self.assertIsNone(NoRedirect().redirect_request(None, None, 302, "", None, "https://else.invalid/"))
        for code in (302, 403, 429):
            fake = Mock(side_effect=urllib.error.HTTPError(source["url"], code, "", {}, None))
            self.assertEqual(inspect_source(source, fake)["status"], f"HTTP_{code}")
            fake.assert_called_once_with(source["url"])
        media = b"#EXTM3U\n#EXT-X-TARGETDURATION:5\n#EXTINF:5,segment\nhttps://stream.invalid/segment.ts\n"
        self.assertEqual(inspect_source(source, lambda _: ("text/plain", media))["status"], "NOT_CHANNEL_LIST")


class OfficialYouTubeLinkTests(unittest.TestCase):
    def test_only_the_expected_direct_publisher_link_confirms_identity(self):
        if __package__:
            from .official_youtube_links import inspect, PUBLISHERS
        else:
            from official_youtube_links import inspect, PUBLISHERS
        row = PUBLISHERS[0]
        controls = (b'<iframe src="https://youtube.com/@trthaber"></iframe>'
                    b'<script>"https://www.youtube.com/@trthaber"</script>'
                    b'<a href="https://youtube.com/watch?v=not-a-channel">video</a>'
                    b'<a href="https://example.invalid/@trthaber">wrong host</a>'
                    b'<a href="https://www.youtube.com/@someoneelse">other channel</a>')
        read = Mock(return_value=("text/html", "utf-8", controls))
        self.assertEqual(inspect(row, read)["status"], "EXPECTED_LINK_NOT_FOUND")
        read.assert_called_once_with(row[1])
        true_link = b'<a href="https://youtube.com/@TRTHABER/streams?tracking=1">Official</a>'
        read = Mock(return_value=("text/html", "utf-8", controls + true_link))
        self.assertEqual(inspect(row, read)["status"], "PUBLISHER_LINK_CONFIRMED")
        read.assert_called_once_with(row[1])

    def test_channel_routes_exclude_video_iframes_and_unapproved_pages(self):
        if __package__:
            from .official_youtube_links import channel_url, inspect
        else:
            from official_youtube_links import channel_url, inspect
        for address in ("https://youtube.com/embed/fixture", "https://youtu.be/fixture",
                        "https://youtube.com/@trthaber/not-a-tab", "https://youtube.com:444/@trthaber",
                        "https://youtube.com@host.invalid/@trthaber"):
            with self.subTest(address=address):
                self.assertIsNone(channel_url(address))
        read = Mock()
        with self.assertRaisesRegex(ValueError, "Unregistered"):
            inspect(("Other", "https://example.invalid", "https://youtube.com/@fixture"), read)
        read.assert_not_called()


class ProviderSetupFixtureTests(unittest.TestCase):
    def test_setup_checks_only_expected_response_without_admitting_channels(self):
        if __package__:
            from .source_provider_setup import check_provider, FIXTURES
        else:
            from source_provider_setup import check_provider, FIXTURES
        read = Mock(return_value=("application/json", b'{"full_name":"github/gitignore"}'))
        result = check_provider("github-api", read)
        self.assertEqual(result["status"], "SETUP_FIXTURE_OK")
        read.assert_called_once_with(FIXTURES["github-api"][0])
        html = Mock(return_value=("text/html", b"<title>Success</title>"))
        self.assertEqual(check_provider("github-api", html)["status"], "UNEXPECTED_RESPONSE")
        mismatch = Mock(return_value=("application/json", b'{"full_name":"other/repository"}'))
        self.assertEqual(check_provider("github-api", mismatch)["status"], "UNEXPECTED_RESPONSE")
        with self.assertRaisesRegex(ValueError, "Unregistered"):
            check_provider("https://example.invalid/search", read)

    def test_gist_setup_rejects_nonpublic_and_malformed_records(self):
        import json
        if __package__:
            from .source_provider_setup import check_provider
        else:
            from source_provider_setup import check_provider
        valid = {"id": "abc123", "public": True, "files": {"example.txt": {}}}
        for row, expected in (
                (valid, "SETUP_FIXTURE_OK"),
                (dict(valid, public=False), "UNEXPECTED_RESPONSE"),
                (dict(valid, id=""), "UNEXPECTED_RESPONSE"),
                (dict(valid, files={}), "UNEXPECTED_RESPONSE"),
                (dict(valid, files={"example.txt": None}), "UNEXPECTED_RESPONSE")):
            with self.subTest(row=row):
                read = Mock(return_value=("application/json", json.dumps([row]).encode()))
                self.assertEqual(check_provider("github-gist-api", read)["status"], expected)

    def test_no_retry_for_access_denial_and_no_success_on_generic_html(self):
        import urllib.error
        if __package__:
            from .source_provider_setup import check_provider, FIXTURES
        else:
            from source_provider_setup import check_provider, FIXTURES
        endpoint = FIXTURES["codeberg-api"][0]
        read = Mock(side_effect=urllib.error.HTTPError(endpoint, 429, "", {}, None))
        self.assertEqual(check_provider("codeberg-api", read)["status"], "HTTP_429")
        read.assert_called_once_with(endpoint)
        read = Mock(return_value=("text/html", b"<title>Access denied</title>"))
        self.assertEqual(check_provider("github-pages", read)["status"], "UNEXPECTED_RESPONSE")


if __name__=="__main__":
    unittest.main()
