import tempfile
import unittest
from pathlib import Path
from v2.stage2_unified_runner import run, TASKS, summarize_media

class Stage2Tests(unittest.TestCase):
    def test_end_to_end_offline(self):
        source={k:{"status":"OBSERVED"} for k in TASKS[:8]}
        record={"healthy_rounds":3,"rounds":[{"evidence":[{"full_sample":True,
                "language_review":{"asr":{"status":"TEST"},"ocr":{},"webvtt":{}}}]}]}
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report"
            report=run(b"fixture",lambda:source.copy(),lambda:[record],out,"offline")
            self.assertEqual(set(report["tasks"]),set(TASKS))
            self.assertEqual(report["tasks"]["B19"]["three_round_av"],1)
            self.assertEqual(report["tasks"]["B30"]["selected"],0)
            self.assertFalse(report["production_accepted"])
            self.assertTrue((out/"stage2.md").exists())
    def test_live_hash_guard(self):
        with self.assertRaises(ValueError):
            run(b"fixture",lambda:{},lambda:[],Path("unused"),"live")
    def test_no_evidence_is_not_pass(self):
        self.assertEqual(summarize_media([])["B19"]["status"],"INCOMPLETE")

    def test_history_rejects_unreviewed_bytes(self):
        from v2.stage2_unified_runner import history_urls
        with self.assertRaises(ValueError):
            history_urls(b"fake")

    def test_active_video_requires_live_metadata(self):
        from v2.stage2_unified_runner import youtube_live
        def search(_):
            return [{"video_id":"abcdefghijk"}],None
        self.assertEqual(youtube_live(search,lambda r:("NOT_CURRENTLY_LIVE",None))["live_verified"],0)
        self.assertEqual(youtube_live(search,lambda r:("LIVE_METADATA_VERIFIED",None))["live_verified"],1)

    def test_no_fake_language_evidence(self):
        r={"rounds":[{"evidence":[{"language_review":{"asr":{"speech_detected":False},
             "ocr":{"status":"UNAVAILABLE"},"webvtt":{"cue_count":0}}}]}]}
        report=summarize_media([r])
        for task in ("B26","B27","B28"):
            self.assertEqual(report[task]["observations"],0)

    def test_history_digest_format_and_bytes(self):
        import hashlib
        from v2.stage2_unified_runner import verify_history_digest, HISTORY_SHA
        self.assertRegex(HISTORY_SHA, r"^[0-9a-f]{64}$")
        data=b"historical report fixture"
        expected=hashlib.sha256(data).hexdigest()
        verify_history_digest(data,expected)
        for invalid in (expected+"0",expected[:-1],"x"*64):
            with self.assertRaises(ValueError):
                verify_history_digest(data,invalid)
        with self.assertRaises(ValueError):
            verify_history_digest(data+b"changed",expected)

    def test_ci_uses_python_history_verification(self):
        workflow=(Path(__file__).resolve().parents[1]/".github/workflows/ci.yml").read_text()
        job=workflow.split("  stage2-unified-live:",1)[1]
        self.assertIn("verify_history_digest(Path(sys.argv[1]).read_bytes())",job)
        self.assertNotRegex(job,r'echo "[0-9a-f]+  .*stage2-history\.json"')

    def test_local_capture_survives_language_error(self):
        from v2.stage2_unified_runner import observe_local
        def fail(*args):
            raise RuntimeError("fixture")
        value=observe_local(b"sample","mpegts","ffmpeg",None,fail,
                            lambda data,fmt:{"height":720,"width":1280,"video_bitrate":1000000})
        self.assertEqual(value["capture_status"],"CAPTURED")
        self.assertEqual(value["language_error"],"RuntimeError")
        self.assertEqual(value["measurements"]["height"],720)

    def test_capture_summary_is_not_lost(self):
        row={"local_captures":[{"capture_status":"CAPTURED",
             "asr":{"speech_detected":True,"detected_language":"tr"},
             "ocr":{"observations":[{"kind":"OCR"}]},"webvtt":{"cue_count":1},
             "measurements":{"height":720}}],"rounds":[]}
        report=summarize_media([row])
        for task in ("B26","B27","B28"):
            self.assertEqual(report[task]["observations"],1)
        self.assertEqual(report["B30"]["measured_samples"],1)
        self.assertEqual(report["B30"]["selected"],0)

    def test_separate_subtitle_rendition(self):
        from v2.stage2_subtitle_rendition import observe_rendition
        base = "https://media.example/live/"
        master = ('#EXTM3U\n#EXT-X-MEDIA:TYPE=SUBTITLES,GROUP-ID="s",LANGUAGE="tr",'
                  'NAME="Türkçe, CC",URI="sub.m3u8"\n'
                  '#EXT-X-STREAM-INF:BANDWIDTH=200000,SUBTITLES="s"\nvideo.m3u8')
        documents = {base + "master.m3u8": master, base + "sub.m3u8": "#EXTM3U\n#EXTINF:4,\nseg.vtt",
                     base + "seg.vtt": "WEBVTT\n\n00:02:01.000 --> 00:02:03.000\nMerhaba dünya\n"}
        def read(url, limit, timeout):
            return documents[url].encode()
        observe = lambda: observe_rendition(base + "master.m3u8", read)
        result = observe()
        self.assertEqual(result["cue_count"], 1)
        self.assertEqual(summarize_media([{"subtitle_rendition":result}])["B28"]["observations"], 1)
        documents[base + "seg.vtt"] = "WEBVTT\n"
        self.assertEqual(observe()["cue_count"], 0)
        documents[base + "sub.m3u8"] += '\n#EXT-X-KEY:METHOD=AES-128'
        self.assertEqual(observe()["status"], "UNSUPPORTED_RENDITION")
        documents[base + "master.m3u8"] = master.replace("sub.m3u8", "//other.example/sub.m3u8")
        with self.assertRaises(ValueError):
            observe()

    def test_isolated_typeerror_does_not_erase_ocr_or_subtitles(self):
        from types import SimpleNamespace
        from v2.stage2_unified_runner import language_tracks
        def runner(args,**kwargs):
            if args[0]=="tesseract":
                payload="Türkçe haber".encode()
            elif "0:a:0" in args:
                payload=b"a"*32000
            elif "0:v:0" in args:
                payload=b"image"
            else:
                payload=b"WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nHello\n"
            return SimpleNamespace(returncode=0,stdout=payload)
        def asr(wav,model):
            self.assertIsInstance(wav,Path)
            import wave
            with wave.open(str(wav),"rb") as audio:
                self.assertEqual((audio.getnchannels(),audio.getsampwidth(),audio.getframerate()),(1,2,16000))
                self.assertEqual(audio.getnframes(),16000)
                self.assertEqual(audio.readframes(16000),b"a"*32000)
            raise TypeError("fixture")
        value=language_tracks(b"sample","mpegts",Path("/usr/bin/ffmpeg"),None,runner,asr)
        self.assertEqual(value["asr"]["error"],"TypeError")
        report = summarize_media([{"local_captures": [dict(value, capture_status="CAPTURED")],
                                   "rounds": []}])
        self.assertEqual(report["B26"]["observations"], 0)
        self.assertEqual(report["B26"]["sample_errors"], [
            {"error": "TypeError", "location": value["asr"]["location"], "count": 1}
        ])
        self.assertEqual(len(value["ocr"]["observations"]),1)
        self.assertEqual(value["webvtt"]["cue_count"],1)

    def test_bitrate_uses_video_packets_and_observed_duration(self):
        from v2.stage2_unified_runner import packet_video_bitrate
        packets=[{"dts_time":str(i),"duration_time":"1","size":"125000"} for i in range(20)]
        self.assertEqual(packet_video_bitrate(packets),1000000)
        self.assertEqual(packet_video_bitrate(packets[:2]),0)

    def test_youtube_failure_reason_is_reported(self):
        from v2.stage2_unified_runner import youtube_live
        report=youtube_live(lambda _:([{"video_id":"abcdefghijk"}],None),
                            lambda _:("UNVERIFIED","SIGN_IN_REQUIRED"))
        self.assertEqual(report["live_verified"],0)
        self.assertEqual(report["failure_reasons"],{"SIGN_IN_REQUIRED":1})

    def test_gist_failure_reason_preserved(self):
        from unittest.mock import patch
        from v2.stage2_unified_runner import gist_first
        with patch("v2.github_source_discovery.discover_gists", return_value=([], [{"error": "HTTP_403"}], 0)):
            evidence = gist_first()
        self.assertEqual(evidence["status"], "INCOMPLETE")
        self.assertEqual(evidence["failure_reasons"], {"HTTP_403": 1})

    def test_stage2_repository_scan_does_not_repeat_gists(self):
        from unittest.mock import patch
        from v2.stage2_unified_runner import sources
        calls = []
        def command(module, relative, timeout, args=()):
            calls.append((module, args))
            return {"status": "OBSERVED", "counts": {}}
        with patch("v2.stage2_unified_runner.command", side_effect=command), patch("v2.stage2_unified_runner.gist_first", return_value={"status": "OBSERVED"}), patch("v2.stage2_unified_runner.discover_provider", side_effect=ValueError), patch("v2.stage2_unified_runner.youtube_live", side_effect=ValueError), patch("v2.stage2_unified_runner.fetch", side_effect=ValueError), patch("v2.discovery_34.fetch_with_retry", side_effect=ValueError):
            sources()
        self.assertIn(("github_source_discovery.py", ("--skip-gists",)), calls)

    def test_stage2_github_token_scoped_to_discovery(self):
        import os
        from unittest.mock import patch
        from v2.stage2_unified_runner import github_evidence
        seen=[]
        def gist():
            seen.append(os.environ.get("GITHUB_TOKEN"))
            return {"status":"OBSERVED"}
        def repo(*args):
            seen.append(os.environ.get("GITHUB_TOKEN"))
            return {"status":"OBSERVED"}
        with patch.dict(os.environ, {"GITHUB_TOKEN":"previous"}), patch("v2.stage2_unified_runner.gist_first", side_effect=gist), patch("v2.stage2_unified_runner.command", side_effect=repo):
            self.assertEqual(github_evidence("fixture-read-token")["status"],"OBSERVED")
            self.assertEqual(os.environ.get("GITHUB_TOKEN"),"previous")
        self.assertEqual(seen,["fixture-read-token","fixture-read-token"])

    def test_repository_evidence_survives_gist_denial(self):
        from unittest.mock import patch
        from v2.stage2_unified_runner import github_evidence
        with patch("v2.stage2_unified_runner.gist_first",return_value={"status":"INCOMPLETE","failure_reasons":{"HTTP_403":1}}), patch("v2.stage2_unified_runner.command",return_value={"status":"OBSERVED","counts":{"sources_found":2}}):
            value=github_evidence("fixture")
        self.assertTrue(value["repository_fallback_observed"])
        self.assertEqual(value["status"],"INCOMPLETE")
        self.assertEqual(value["failure_reasons"],{"HTTP_403":1})

    def test_gist_api_throttle_defers_repository_requests(self):
        from unittest.mock import patch
        from v2.stage2_unified_runner import github_evidence
        for error, API_limited in (
            ({"gist_page": 1, "error": "RATE_LIMITED"}, True),
            ({"gist": "fixture", "error": "RATE_LIMITED"}, False),
        ):
            with (self.subTest(error=error),
                  patch("v2.github_source_discovery.discover_gists", return_value=([], [error], 0)),
                  patch("v2.stage2_unified_runner.command", return_value={"status": "OBSERVED"}) as repo):
                result = github_evidence("fixture")
                self.assertEqual(repo.called, not API_limited)
                self.assertEqual(result["status"], "INCOMPLETE")
                if API_limited:
                    self.assertEqual(result["repository_search"]["status"], "DEFERRED_PROVIDER_CIRCUIT_OPEN")

    def test_codeberg_fallback_requires_real_parsed_content(self):
        from unittest.mock import patch
        from v2.stage2_unified_runner import codeberg_raw_fallback
        import json
        config={"sources":[{"url":"https://codeberg.org/fixture/repo/raw/branch/main/index.m3u"}]}
        with patch("pathlib.Path.read_text",return_value=json.dumps(config)):
            value=codeberg_raw_fallback(lambda *_:b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.com/live\n")
            self.assertEqual(value["parsed_raw_sources"],1)
            self.assertEqual(codeberg_raw_fallback(lambda *_:b"not a playlist")["parsed_raw_sources"],0)

    def test_subtitle_candidate_requires_positive_cues(self):
        from unittest.mock import patch
        from v2.stage2_unified_runner import subtitle_candidates
        rows=[{"url":"https://example.com/a.m3u8"},{"url":"https://example.com/b.m3u8"}]
        with patch("v2.stage2_unified_runner.select_media",return_value=rows):
            self.assertIsNone(subtitle_candidates(b"",set(),observe=lambda _:{"status":"NO_CUES","cue_count":0}))
            value=subtitle_candidates(b"",set(),observe=lambda u:{"status":"CUES_OBSERVED","cue_count":1} if "/b." in u else {"status":"NO_CUES"})
            self.assertEqual(value["subtitle_rendition"]["cue_count"],1)
            self.assertEqual(value["rounds"],[])

    def test_publisher_domain_requires_exact_url_and_label(self):
        from unittest.mock import patch
        from v2.stage2_unified_runner import publisher_identity
        row={"url":"https://media.example/live.m3u8"}
        match=("Fixture.tr","https://publisher.example/",{"Fixture"},set())
        with patch("v2.stage1_metadata_refresh.directory_match",return_value=match):
            self.assertEqual(publisher_identity(row,None,lambda *_:b"<title>Fixture</title>"),{})
            value=publisher_identity(row,None,lambda *_:b'<title>fixture</title><video src="https://media.example/live.m3u8"></video>')
            self.assertEqual(value["publisher_domain"],"publisher.example")
            self.assertTrue(value["publisher_url_confirmed"])
            self.assertFalse(value["identity_evidence_verified"])

    def test_metadata_failure_preserves_stage2_report_and_fails_closed(self):
        import json
        from v2.stage2_unified_runner import record_metadata_result
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            report={"tasks":{"B03":{"status":"OBSERVED"}},"production_accepted":False}
            self.assertFalse(record_metadata_result(report,out,lambda:{"programmes":0,"feed_diagnostics":{"feeds_failed":2}}))
            saved=json.loads((out/"stage2.json").read_text())
            self.assertEqual(saved["tasks"],report["tasks"])
            self.assertEqual(saved["metadata_refresh"]["status"],"INCOMPLETE")
            self.assertFalse(saved["production_accepted"])
            self.assertTrue(record_metadata_result(report,out,lambda:{"programmes":1}))
            self.assertTrue(record_metadata_result(report,out,lambda:{"programmes":54,
                "guide_only_accepted_records":3,"guide_only_accepted_ids":1,
                "proposed_tvg_id_records":0,"published":False}))
            metadata=json.loads((out/"stage2.json").read_text())["metadata_refresh"]
            self.assertEqual(metadata["programmes"],54)
            self.assertEqual(metadata["guide_only_accepted_records"],3)
            self.assertEqual(metadata["guide_only_accepted_ids"],1)
            self.assertEqual(metadata["publisher_verified_tvg_id_records"],0)
            self.assertFalse(metadata["published"])
            self.assertFalse(report["production_accepted"])
            def failed():
                raise ValueError("private source detail")
            self.assertFalse(record_metadata_result(report,out,failed))
            self.assertEqual(report["metadata_refresh"],{"status":"INCOMPLETE","error":"ValueError"})

    def test_queue_discovery_counts_use_actual_playlist_reference(self):
        from unittest.mock import patch
        from v2.stage2_unified_runner import sources
        import json
        rows=[{"status":"ok","candidate_urls":["https://example.com/a","https://example.com/b"]},{"status":"ok","candidate_urls":["https://example.com/b"]}]
        got=set()
        with patch("v2.public_source_audit.inspect",side_effect=rows), patch("pathlib.Path.read_text",return_value=json.dumps({"sources":[{},{}]})), patch("pathlib.Path.read_bytes",return_value=b"fixture"), patch("v2.stage1_metadata_refresh.playlist_rows",return_value=[{"url":"https://example.com/a"}]), patch("v2.stage2_unified_runner.github_evidence",return_value={"status":"INCOMPLETE"}), patch("v2.stage2_unified_runner.discover_provider",return_value={"status":"error","projects_discovered":0,"sources_found":0,"rate_limited":True}), patch("v2.stage2_unified_runner.youtube_live",return_value={"status":"INCOMPLETE"}), patch("v2.stage2_unified_runner.fetch",side_effect=ValueError), patch("v2.discovery_34.fetch_with_retry",side_effect=ValueError):
            report=sources(got.update)
        self.assertEqual(len(got),2)
        self.assertEqual(report["B01"]["counts"]["new_candidate_urls_not_in_main_unverified"],1)
        self.assertEqual(report["B05"]["alternative_discovery"]["candidate_count"],1)


class BoundedTrackTests(unittest.TestCase):
    def test_multiple_local_audio_tracks(self):
        from types import SimpleNamespace
        from v2.stage2_unified_runner import language_tracks
        maps=[]
        def runner(args,**kwargs):
            if "-map" not in args:
                return SimpleNamespace(returncode=1,stdout=b"")
            track=args[args.index("-map")+1]
            maps.append(track)
            if track in ("0:a:0","0:a:1"):
                return SimpleNamespace(returncode=0,stdout=b"x"*20000)
            return SimpleNamespace(returncode=1,stdout=b"")
        langs=iter(("en","tr"))
        result=language_tracks(b"sample","mpegts","ffmpeg",None,runner,
            lambda wav,model: dict(speech_detected=True,detected_language=next(langs),language_probability=.9))
        self.assertEqual([r.get("detected_language") for r in result["asr_tracks"]],["en","tr",None])
        self.assertNotIn("0:a:3",maps)
        self.assertIn("0:s:1",maps)
