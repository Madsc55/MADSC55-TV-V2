import unittest
from unittest.mock import Mock
from v2.active_target_tv_audit import audit_active,measured_owner_label,require_manual,request_sha

def record(group,url,ident="fixture.tr",country="TR"):
    return ('#EXTINF:-1 group-title="'+group+'" tvg-id="'+ident+'" tvg-country="'+country+'",Fixture\n'+url+'\n').encode()

class ActiveTargetAuditTests(unittest.TestCase):
    def test_adaptive_hls_sample_cannot_certify_resolution_label(self):
        attempts = [
            {"video": True, "audio": True, "media_observation": {"sample": {
                "sample_sha256": digit * 64,
                "measurements": {"width": 640, "height": 360},
            }}}
            for digit in ("a", "b")
        ]
        self.assertEqual(measured_owner_label(attempts), "SD")
        attempts[0]["hls_master_sampled"] = True
        self.assertIsNone(measured_owner_label(attempts))

    def test_scope_and_two_attempts(self):
        raw=b"#EXTM3U\n"+b"".join([
            record("HABER (2)","https://example.invalid/a"),
            record("SPOR (1)","https://EXAMPLE.invalid:443/a"),
            record("HABER (2)","https://example.invalid/b"),
            record("YEDEKLER (1)","https://example.invalid/backup"),
            record("ANA ARŞİV (1)","https://example.invalid/archive"),
            record("TÜRK ARŞİVİ (1)","https://example.invalid/turk"),
            record("YABANCI ARŞİVİ (1)","https://example.invalid/foreign"),
            record("HABER (2)","https://example.invalid/us",country="US"),
            record("HABER (2)","https://example.invalid/missing",ident="",country="")])
        probe=Mock(return_value=dict(status="VIDEO_AND_AUDIO_DECODED",decoded_video=True,decoded_audio=True))
        result=audit_active(raw,probe=probe)
        self.assertEqual(result["selected_records"],6)
        self.assertEqual(probe.call_count,10)
        self.assertEqual(len(result["duplicate_urls"]),1)
        self.assertEqual(len(result["active_tvg_id_collisions"]),1)
        self.assertFalse(result["playlist_modified"])
        self.assertEqual({a.args[0].lower().replace(":443","") for a in probe.call_args_list},
                         {"https://example.invalid/a","https://example.invalid/b","https://example.invalid/us","https://example.invalid/missing",
                          "https://example.invalid/backup"})

    def test_quarantine_advice_requires_consistent_missing_endpoint(self):
        raw = b"#EXTM3U\n" + record("HABER (1)", "https://example.invalid/a")
        for attempts, expected in (
            (("FMP4_UNSUPPORTED", "FMP4_UNSUPPORTED"), "KEEP"),
            (("HTTP_403", "HTTP_403"), "KEEP"),
            (("HTTP_404", "FETCH_FAILED"), "KEEP"),
            (("HTTP_404", "HTTP_404"), "QUARANTINE"),
        ):
            with self.subTest(attempts=attempts):
                probe = Mock(side_effect=[{"status": status} for status in attempts])
                result = audit_active(raw, probe=probe)
                decision = result["results"][0]["records"][0]["quarantine_decision"]
                self.assertEqual(decision["action"], expected)
                self.assertFalse(decision["automatic_removal_allowed"])

    def test_duplicate_membership_separate(self):
        raw=b"#EXTM3U\n"+b"".join([
            record("HABER (2)","https://example.invalid/a"),
            record("HABER (2)","https://example.invalid/a"),
            record("SPOR (1)","https://example.invalid/a")])
        result=audit_active(raw,probe=Mock(return_value={}))
        self.assertEqual(len(result["same_category_url_duplicates"]),1)
        self.assertEqual(len(result["same_category_url_duplicates"][0]["records"]),2)
        self.assertEqual(len(result["cross_category_url_memberships"]),1)
        self.assertEqual(result["active_scope_records"],3)

    def test_working_backup_matches_are_metadata_only(self):
        raw=b"#EXTM3U\n"+b"".join([
            record("HABER (1)","https://example.invalid/bad"),
            record("YEDEKLER (1)","https://example.invalid/good"),
            record("TÜRK ARŞİVİ (1)","https://example.invalid/turk"),
            record("YABANCI ARŞİVİ (1)","https://example.invalid/foreign")])
        def probe(url,blocked):
            self.assertNotIn("foreign",url)
            good=not url.endswith("/bad")
            return dict(decoded_video=good,decoded_audio=good)
        result=audit_active(raw,probe=probe)
        self.assertEqual(result["scope_results"]["active"]["counts"],{"NOT_WORKING_IN_SAMPLES":1})
        self.assertEqual(result["scope_results"]["backups"]["counts"],{"WORKING_SAMPLE":1})
        self.assertEqual(len(result["working_backup_matches"]),1)
        self.assertEqual(len(result["working_backup_matches"][0]["alternatives"]),1)
        self.assertFalse(result["working_backup_matches"][0]["automatic_replacement_allowed"])

    def test_isolated_trigger(self):
        state={"owner_system_first_plan_20261208":dict(channel_search_enabled=False,
            channel_transfer_enabled=False,section2_enabled=False,scheduler_enabled=False)}
        env=dict(GITHUB_EVENT_NAME="push",GITHUB_REF="refs/heads/owner/active-audit-request",
            GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",GITHUB_TRIGGERING_ACTOR="Madsc55")
        require_manual(env,state)
        for changes in (dict(GITHUB_REF="refs/heads/main"),dict(GITHUB_EVENT_NAME="schedule"),
                        dict(GITHUB_ACTOR="other"),dict(GITHUB_TRIGGERING_ACTOR="other")):
            with self.assertRaises(ValueError):
                require_manual(dict(env,**changes),state)
        from tempfile import TemporaryDirectory
        from pathlib import Path
        import json
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            path=root/"v2/tasks/ACTIVE_TV_AUDIT_REQUEST.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(dict(confirmation="READ_ONLY_ACTIVE_TV",playlist_sha256="a"*64)))
            self.assertEqual(request_sha(env,root),"a"*64)
            path.write_text("{}")
            with self.assertRaises(ValueError):
                request_sha(env,root)

    def test_manual_gate(self):
        with self.assertRaises(ValueError):
            require_manual({},{})

if __name__=="__main__":
    unittest.main()


class MultiprogramAuditTests(unittest.TestCase):
    def test_program_specific_results_never_share_av(self):
        from v2.active_target_tv_audit import attempts
        from v2.full_playlist_av_decode import decoded_frame
        from types import SimpleNamespace
        commands=[]
        def runner(cmd,**kwargs):
            commands.append(cmd)
            return SimpleNamespace(returncode=0,stdout=b"0, 0, 0, 1, 2, abc")
        self.assertTrue(decoded_frame(b"sample","v","ffmpeg",runner,program_number=101))
        self.assertIn("0:p:101:v:0",commands[0])
        self.assertIn("pipe:0",commands[0])
        url="https://example.invalid/mux.ts"
        rows=[dict(program_number=n,decoded_video=n!=101,decoded_audio=n!=101) for n in (101,102,103,104,105)]
        probe=Mock(return_value=dict(status="MULTIPROGRAM_REQUIRES_SELECTION",mpegts_program_count=5,program_observations=rows))
        outcome=attempts(url,set(),probe)
        self.assertEqual(outcome["status"],"MULTIPROGRAM_REQUIRES_SELECTION")
        self.assertEqual(len(outcome["attempts"][0]["programs"]),5)
        self.assertFalse(outcome["attempts"][0]["programs"][0]["video"])
        self.assertTrue(outcome["attempts"][0]["programs"][1]["video"])
        raw=b"#EXTM3U\n"+b"".join(record("HABER (6)",url).replace(url.encode(),f"#EXTVLCOPT:program={n}\n{url}".encode()) for n in (101,102,103,104,105))+record("HABER (6)",url)
        result=audit_active(raw,probe=probe)
        self.assertEqual(result["scope_results"]["active"]["counts"],{"PROGRAM_UNVERIFIED":1,"NOT_WORKING_IN_SAMPLES":1,"WORKING_SAMPLE":4})
        self.assertFalse(result["results"][0]["records"][0]["automatic_removal_allowed"])


class ActiveAuditMediaTests(unittest.TestCase):
    def test_exact_sample_observations_and_scope(self):
        from v2.active_audit_media import observe_sample
        from v2.active_target_tv_audit import attempts
        measure=Mock(return_value={"width":1920,"height":1080,"fps":25,"video_bitrate":4000000})
        languages=Mock(return_value={"asr_tracks":[{"detected_language":"tr","language_probability":0.99,"speech_detected":True}],"webvtt_tracks":[]})
        observation=observe_sample(b"fixture",[],"ffmpeg",None,None,measure=measure,languages=languages)
        self.assertEqual(observation["sample"]["measurements"]["height"],1080)
        self.assertTrue(observation["sample"]["speech"]["turkish_speech_observed"])
        probe=Mock(return_value={"decoded_video":True,"decoded_audio":True,"media_observation":observation})
        report=attempts("https://example.invalid/a",set(),probe)
        self.assertEqual(report["attempts"][0]["media_observation"],observation)
        measure.assert_called_once_with(b"fixture","mpegts")

    def test_subtitle_acceptance_requires_distinct_text_on_same_track(self):
        from v2.active_target_tv_audit import verified_subtitle_tracks
        def observation(digest, index=0, turkish=True):
            tracks = [{"track_index": index, "classified_text_sha256": [digest],
                       "all_samples_turkish": turkish}]
            return {"video": True, "audio": True, "media_observation": {
                "status": "SAMPLE_OBSERVED", "sample": {"subtitle_independent_review": {"tracks": tracks}}}}
        a, b = "a" * 64, "b" * 64
        first = observation(a)
        self.assertEqual(verified_subtitle_tracks([first, observation(b)]), [0])
        for other in (first, observation(b, 1), observation(b, turkish=False),
                      dict(observation(b), multiprogram=True)):
            self.assertEqual(verified_subtitle_tracks([first, other]), [])

    def test_black_frozen_video_without_audio_is_reported_as_partial(self):
        import shutil
        import subprocess
        from v2.active_audit_media import observe_sample
        exe = shutil.which("ffmpeg")
        if not exe:
            self.skipTest("local FFmpeg unavailable")
        sample = subprocess.run(
            [exe, "-v", "error", "-f", "lavfi", "-i", "color=black:s=128x96:r=10:d=4",
             "-c:v", "mpeg2video", "-f", "mpegts", "pipe:1"],
            check=True, capture_output=True, timeout=20).stdout
        observation = observe_sample(sample, [], exe, None, None,
                                     measure=Mock(return_value={}), languages=Mock(return_value={}))
        evidence = observation["sample"]["sample_quality"]
        self.assertIn("BLACK_INTERVAL", evidence["quality_flags"])
        self.assertIn("FREEZE_INTERVAL", evidence["quality_flags"])
        self.assertTrue(evidence["video"])
        self.assertFalse(evidence["audio"])
        self.assertFalse(evidence["full_sample"])

    def test_global_plan_no_archive_probe(self):
        raw=b"#EXTM3U\n"+record("HABER (1)","https://example.invalid/a")+record("TÜRK ARŞİVİ (1)","https://example.invalid/b")
        probe=Mock(return_value={})
        report=audit_active(raw,probe=probe)
        self.assertFalse(report["turkish_archive_scanned"])
        self.assertEqual(report["global_tvg_id_plan"]["group_count"],1)
        self.assertTrue(all(c.args[0]=="https://example.invalid/a" for c in probe.call_args_list))


class Priority79FullScopeTests(unittest.TestCase):
    def test_owner_categories_unknown_included_explicit_foreign_excluded(self):
        raw=b"#EXTM3U\n"+b"".join([
            record("HABER (1)","https://example.invalid/unknown",ident="",country=""),
            record("YEDEKLER (1)","https://example.invalid/backup",country="TR"),
            record("SPOR (1)","https://example.invalid/us",country="US"),
            record("YABANCI ARŞİVİ (1)","https://example.invalid/foreign",country="TR"),
            record("TÜRK ARŞİVİ (1)","https://example.invalid/archive",country="TR")])
        probe=Mock(return_value={})
        report=audit_active(raw,probe=probe,owner_category_review=True)
        self.assertEqual(report["selected_records"],2)
        self.assertEqual(report["target_metadata_unverified_records"],1)
        self.assertEqual(report["skipped"]["EXPLICIT_NON_TARGET_METADATA"],1)
        self.assertEqual({c.args[0] for c in probe.call_args_list},{"https://example.invalid/unknown","https://example.invalid/backup"})
        self.assertFalse(report["playlist_modified"])

    def test_pcm_bypasses_incompatible_path_decoder(self):
        import wave
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        try:
            import numpy as np
        except ImportError:
            self.skipTest("numpy installed in live ASR runtime")
        from v2.spoken_language_sample_review import transcribe_sample
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"audio.wav"
            with wave.open(str(path),"wb") as stream:
                stream.setparams((1,2,16000,0,"NONE","not compressed"))
                stream.writeframes(b"\x00\x40"*16000)
            model=Mock()
            def transcribe(source, **kwargs):
                if isinstance(source,str):
                    raise TypeError("metadata_errors")
                self.assertEqual(source.dtype,np.float32)
                self.assertEqual(len(source),16000)
                self.assertAlmostEqual(float(source[0]),0.5)
                return iter([SimpleNamespace(text="fixture")]),SimpleNamespace(language="tr",language_probability=.98)
            model.transcribe.side_effect=transcribe
            result=transcribe_sample(path,model)
            self.assertTrue(result["speech_detected"])
            self.assertEqual(result["detected_language"],"tr")
            self.assertFalse(result["spoken_turkish_verified"])


class Priority79PipeRegressionTests(unittest.TestCase):
    def test_ffmpeg_pipe_pcm_written_as_bounded_seekable_wav(self):
        import subprocess
        import shutil
        import wave
        from types import SimpleNamespace
        from v2.stage2_unified_runner import language_tracks
        exe=shutil.which("ffmpeg")
        if not exe:
            self.skipTest("local FFmpeg unavailable")
        fixture=subprocess.run([exe,"-nostdin","-v","error","-f","lavfi","-i",
            "sine=frequency=440:sample_rate=16000:duration=2","-c:a","mp2",
            "-f","mpegts","pipe:1"],capture_output=True,check=True,timeout=20).stdout
        observed=[]
        def transcriber(path,model):
            with wave.open(str(path),"rb") as wav:
                self.assertEqual((wav.getnchannels(),wav.getsampwidth(),wav.getframerate()),(1,2,16000))
                frames=wav.getnframes()
                self.assertTrue(8000<frames<=320000)
                self.assertEqual(len(wav.readframes(frames)),frames*2)
                observed.append(frames)
            return {"status":"LANGUAGE_MODEL_HINT_ONLY","detected_language":"tr",
                    "language_probability":.98,"speech_detected":True}
        report=language_tracks(fixture,"mpegts",exe,None,transcriber=transcriber)
        self.assertEqual(report["asr"]["status"],"LANGUAGE_MODEL_HINT_ONLY")
        self.assertEqual(len(observed),1)
        self.assertEqual(report["asr_tracks"][1]["status"],"AUDIO_UNAVAILABLE")

    def test_odd_pcm_rejected_before_model(self):
        from types import SimpleNamespace
        from v2.stage2_unified_runner import language_tracks
        transcriber=Mock()
        def runner(cmd,**kwargs):
            return SimpleNamespace(returncode=0,stdout=b"x"*16001)
        report=language_tracks(b"fixture","mpegts","ffmpeg",None,runner=runner,transcriber=transcriber)
        self.assertEqual(report["asr"]["status"],"AUDIO_UNAVAILABLE")
        transcriber.assert_not_called()


class ShortSampleRetryTests(unittest.TestCase):
    def test_scoped_retry_uses_the_two_rounds_and_counts_record_memberships(self):
        from v2.short_sample_retry import review
        group = [{"url": "https://example.invalid/a", "position": i} for i in [3, 5]]
        quality = dict(full_sample=True, decoder_returncode=0, video=True, audio=True, quality_flags=[])
        metrics = dict(height=720, width=1280, fps=25, video_bitrate=2000000,
                       bitrate_method="video_packet_bytes_per_observed_second")
        def attempt(digest):
            sample = dict(sample_sha256=digest, sample_quality=quality, measurements=metrics)
            return dict(video=True, audio=True, media_observation=dict(status="SAMPLE_OBSERVED", sample=sample))
        pause = Mock()
        probe = Mock(side_effect=[attempt("a"*64), attempt("b"*64)])
        self.assertEqual(review([group], "ffmpeg", probe=probe, pause=pause)["decision_counts"],
                         {"MEASURED_CANDIDATE": 2})
        self.assertEqual(probe.call_count, 2)
        pause.assert_called_once_with(21)
        probe = Mock(return_value=attempt("a"*64))
        self.assertEqual(review([group], "ffmpeg", probe=probe, pause=pause)["decision_counts"],
                         {"INSUFFICIENT_QUALITY_EVIDENCE": 2})

    def test_unrelated_snapshot_is_rejected(self):
        from v2.short_sample_retry import targets
        with self.assertRaises(ValueError):
            targets(b"#EXTM3U")
