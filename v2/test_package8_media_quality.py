import unittest
from unittest.mock import patch
from v2.package8_media_quality import assess, relay_readiness, review_stream, language_observations

class PackageEightTests(unittest.TestCase):
    def test_language_evidence_keeps_speech_and_subtitles_separate(self):
        def capture(digest, lang, probability):
            return dict(capture_status="CAPTURED",sample_sha256=digest*64,
                asr=dict(speech_detected=True,detected_language=lang,language_probability=probability))
        tr=capture("a","tur",.95)
        other=capture("b","en",.91)
        unknown=capture("c","tr",.3)
        invalid=capture("d","tr",1.2)
        subtitles=dict(status="CUES_OBSERVED",segment_sha256="e"*64,
            cue_count=3,tag_and_text_turkish_hint=True)
        result=language_observations([tr,tr,other,unknown,invalid],subtitles)
        self.assertEqual(result["speech_sample_counts"],{"en":1,"tr":1})
        self.assertTrue(result["turkish_speech_observed"])
        self.assertTrue(result["mixed_speech_observed"])
        self.assertEqual(result["turkish_subtitle_cue_hint_samples"],1)
        self.assertFalse(result["turkish_subtitle_language_verified"])
        self.assertFalse(result["publication_authorized"])
        result=language_observations([other],subtitles)
        self.assertFalse(result["turkish_speech_observed"])
        self.assertEqual(result["turkish_subtitle_cue_hint_samples"],1)
        self.assertEqual(language_observations([],dict(subtitles,cue_count=0))["turkish_subtitle_cue_hint_samples"],0)

    def test_secondary_audio_track_is_reported_without_admission(self):
        capture=dict(capture_status="CAPTURED",sample_sha256="a"*64,
            asr_tracks=[dict(speech_detected=True,detected_language=lang,language_probability=.95)
                        for lang in ("en","tr")])
        result=language_observations([capture])
        self.assertTrue(result["turkish_speech_observed"])
        self.assertTrue(result["mixed_speech_observed"])
        self.assertFalse(result["publication_authorized"])

    def test_incomplete_is_never_archive(self):
        row={"url_sha256":"a"*64,"rounds":[]}
        self.assertEqual(assess(row,[],None,historical_playable=False)["status"],"REVIEW_REQUIRED")
        self.assertFalse(assess(row,[],None,historical_playable=False)["archive_eligible"])
        row["rounds"] = [{"evidence": []}] * 3
        self.assertEqual(assess(row,[],None,historical_playable=False)["status"],"REVIEW_REQUIRED")
        self.assertFalse(assess(row,[],None,historical_playable=False)["archive_eligible"])

    def test_hard_failure_requires_three_independent_rounds_and_no_history(self):
        rounds=[dict(started=i*121,finished=i*121+1,evidence=[{"status":"ORIGINAL_HTTP_404","video":False,"audio":False}]) for i in range(3)]
        row={"url_sha256":"a"*64,"rounds":rounds}
        self.assertTrue(assess(row,[],None,historical_playable=False)["archive_eligible"])
        self.assertFalse(assess(row,[],None,historical_playable=True)["archive_eligible"])
        rounds[1]["evidence"][0]["status"]="TIMEOUT"
        self.assertFalse(assess(row,[],None,historical_playable=False)["archive_eligible"])

    def test_stable_requires_distinct_samples_and_actual_raster(self):
        e=dict(status="MEDIA_60S",full_sample=True,video=True,audio=True,decoder_returncode=0,quality_flags=[],contiguous_timestamps=True,av_timestamp_evidence={"status":"AV_TIMESTAMP_ALIGNED"},video_seconds=60,audio_seconds=60)
        row=dict(url_sha256="a"*64,country="TR",rounds=[dict(started=i*181,finished=i*181+60,healthy_60s=True,startup_seconds=2,evidence=[e]) for i in range(3)])
        captures=[dict(capture_status="CAPTURED",sample_sha256=str(i)*64,asr=dict(speech_detected=True,language_probability=.9,detected_language="tr"),measurements=dict(width=1920,height=1080,fps=25,video_bitrate=3000000)) for i in range(3)]
        with patch("v2.package8_media_quality.corroborated_identity",return_value=dict(identity_evidence_verified=True,observed_channel_id="Test.tr")):
            self.assertEqual(assess(row,captures,None,historical_playable=False)["quality_label"],"1080P FHD")
            for bad in ({"status":"AV_TIMESTAMP_MISMATCH"},{"status":"AV_TIMESTAMP_UNVERIFIED"},None):
                e["av_timestamp_evidence"]=bad
                self.assertEqual(assess(row,captures,None,historical_playable=False)["status"],"REVIEW_REQUIRED")
            e["av_timestamp_evidence"]={"status":"AV_TIMESTAMP_ALIGNED"}
            bad_captures=[dict(c,asr=dict(c["asr"],language_probability=1.2)) for c in captures]
            self.assertEqual(assess(row,bad_captures,None,historical_playable=False)["status"],"REVIEW_REQUIRED")
            captures[0]["measurements"]["fps"]=0
            self.assertEqual(assess(row,captures,None,historical_playable=False)["status"],"REVIEW_REQUIRED")

    def test_unreviewed_target_never_probed(self):
        with patch("v2.package8_media_quality.clear_hls_tree") as clear:
            with self.assertRaises(ValueError):
                review_stream({"url":"https://example.invalid/a","country":"US"},None,None,None,set(),set())
            clear.assert_not_called()

    def test_youtube_link_is_not_relay_rights(self):
        self.assertEqual(relay_readiness(dict(country="TR",publisher_link_confirmed=True,youtube_channel_page="https://www.youtube.com/@example"),now=1)["status"],"BLOCKED")

    def test_relay_review_requires_current_broadcaster_grant(self):
        grant = dict(country="TR", publisher_link_confirmed=True,
                     youtube_channel_page="https://www.youtube.com/@example",
                     redistribution_authorization_verified=True, authorization_expires_at=20)
        self.assertEqual(relay_readiness(grant, now=19),
                         {"status": "AUTHORIZED_RELAY_REVIEW_REQUIRED", "relay_started": False})
        for row in [grant, dict(grant, authorization_expires_at=19)]:
            self.assertEqual(relay_readiness(row, now=20)["status"], "BLOCKED")


class WorkflowRuntimeTests(unittest.TestCase):
    def test_quality_preflight_requires_authenticated_permanent_decisions(self):
        from v2 import package8_workflow as workflow
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import base64, hashlib, json
        from v2.secure_archive import encrypt
        from v2.dedup_archive import SCHEMA
        secret = "quality-fixture-passphrase"
        a = encrypt(b'{"schema":1,"entries":{}}',secret)
        b = encrypt(json.dumps({"schema":SCHEMA,"entries":{}}).encode(),secret)
        env={"V2_ARCHIVE_PASSPHRASE": secret}
        for name, blob in (("DELETED_BROKEN_ARCHIVE",a),("DEDUP_ARCHIVE",b)):
            env[name+"_B64"]=base64.b64encode(blob).decode()
            env[name+"_SHA256"]=hashlib.sha256(blob).hexdigest()
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"v2/tasks").mkdir(parents=True)
            (root/"v2/tasks/state.json").write_text("{}")
            with patch.object(workflow,"require_owner_context"), patch.object(workflow,"configured_rights") as rights:
                with self.assertRaises(ValueError):
                    workflow.preflight(root,env)
                rights.assert_not_called()

    def test_production_entrypoints_import_without_network(self):
        from v2 import package7_production_proposal, package8_workflow
        from v2 import package8_media_quality, owner_prefix_live
        self.assertIs(package8_media_quality.owner_iptv_scope, owner_prefix_live.owner_iptv_scope)
        self.assertIs(package7_production_proposal.owner_iptv_scope, owner_prefix_live.owner_iptv_scope)
        self.assertTrue(callable(package8_workflow.preflight))

    def test_physical_swap_keeps_urls_primary_id_and_measured_labels(self):
        from v2.package8_workflow import physical_proposal
        from v2.playlist_parts_manager import checksum, split_records, category
        from v2.channel_command_engine import record_url, record_name, key
        from v2.stage1_metadata_refresh import attr
        raw=(b'#EXTM3U\n'
             b'#EXTINF:-1 tvg-id="main" group-title="HABER (1)",TEST TV\nhttps://example.invalid/main.m3u8\n'
             b'#EXTINF:-1 tvg-id="backup" group-title="YEDEKLER (1)",TEST TV\nhttps://example.invalid/alt.m3u8\n')
        unrelated = b'#EXTINF:-1 tvg-id="other" group-title="YEDEKLER (99)",OTHER\nhttps://example.invalid/other\n'
        raw = raw.replace(b'#EXTINF:-1 tvg-id="backup"', unrelated + b'#EXTINF:-1 tvg-id="backup"')
        main=checksum(b'https://example.invalid/main.m3u8')
        alt=checksum(b'https://example.invalid/alt.m3u8')
        plan={'base_sha256':checksum(raw),'plans':[{'primary_tvg_id':'main','winner_url_sha256':alt,
              'quality_label':'1080P FHD','alternatives':[{'url_sha256':main,'tvg_id':'main.alt.'+main,'quality_label':'720P HD'}]}]}
        evidence=[dict(url_sha256=h,channel_id='Test.tr',region_identity='Test.tr',status='STABLE_REVIEWED') for h in (main,alt)]
        result,parts,manifest=physical_proposal(raw,plan,evidence)
        records=split_records(result)[1]
        self.assertEqual(len(records),3)
        self.assertEqual(records.pop(1), unrelated)
        self.assertEqual(record_url(records[0]),'https://example.invalid/alt.m3u8')
        self.assertEqual(attr(records[0].splitlines()[0].decode(),'tvg-id'),'main')
        self.assertEqual(record_name(records[0]),'TEST TV 1080P FHD')
        self.assertEqual(key(category(records[1])),key('YEDEKLER'))
        self.assertEqual(attr(records[1].splitlines()[0].decode(),'tvg-id'),'main.alt.'+main)
        self.assertEqual(record_name(records[1]),'TEST TV 720P HD')
        self.assertEqual(manifest['total_records'],3)
        with self.assertRaises(ValueError):
            physical_proposal(raw,plan,evidence[:1])


class PersonalObservationIsolationTests(unittest.TestCase):
    def test_personal_result_never_claims_distribution_or_archive(self):
        from v2.package8_media_quality import personal_playback_review
        import hashlib
        url = "https://example.invalid/live.m3u8"
        row = dict(url=url,url_sha256=hashlib.sha256(url.encode()).hexdigest(),
                   channel_id="test",country="TR",publisher_url_confirmed=True,
                   distribution_rights_verified=False)
        proof = dict(publisher_url_confirmed=True,channel_id="test",publisher_page_sha256="a"*64)
        with patch("v2.package8_media_quality._review_stream", return_value={"status":"STABLE_REVIEWED"}) as worker:
            result = personal_playback_review(row,("test",["test"]),None,None,set(),set(),publisher_proof=proof)
            self.assertTrue(result["personal_playback_observed"])
            self.assertFalse(result["publication_authorized"])
            self.assertFalse(result["archive_eligible"])
            self.assertFalse(result["distribution_rights_verified"])
            self.assertNotIn("status",result)
            worker.assert_called_once()
            for bad in (dict(proof,channel_id="other"),dict(proof,publisher_url_confirmed=False)):
                with self.assertRaises(ValueError):
                    personal_playback_review(row,("test",["test"]),None,None,set(),set(),publisher_proof=bad)
        with self.assertRaises(ValueError):
            review_stream(row,("test",["test"]),None,None,set(),set())
        with self.assertRaises(ValueError):
            review_stream(row,("test",["test"]),None,None,set(),set(),personal_observation=True)


class PersonalCandidateStageTests(unittest.TestCase):
    def test_private_stage_never_admits_publication(self):
        import json
        import tempfile
        from pathlib import Path
        from v2.playlist_parts_manager import checksum
        from v2.package7_production_proposal import personal_candidate_receipt, append_verified
        from v2.package8_workflow import write_personal_candidate_stage
        from v2.secure_archive import decrypt
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER",OLD\nhttps://example.invalid/old\n'
        backup=b'#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER",OTHER\nhttps://example.invalid/other\n'
        url="https://example.invalid/live.m3u8"
        row=dict(url=url,url_sha256=checksum(url.encode()),channel_id="fixture",name="Fixture TV",country="TR",
                 distribution_rights_verified=False)
        obs=dict(personal_playback_observed=True,publication_authorized=False,distribution_rights_verified=False,
                 archive_eligible=False,playlist_modified=False)
        publisher=dict(publisher_url_confirmed=True,channel_id="fixture",publisher_page_sha256="a"*64)
        logo=dict(channel_id="fixture",url_sha256=row["url_sha256"],publisher_page_sha256="a"*64,
                  evidence={"logo":dict(channel_id="fixture",url="https://example.invalid/logo.png",
                             official_origin_verified=True,content_verified=True,content_sha256="b"*64)})
        rows=[(row,obs,publisher,logo)]
        receipt=personal_candidate_receipt(raw,backup,rows,set())
        self.assertEqual(len(receipt["candidates"]),1)
        self.assertFalse(receipt["publication_allowed"])
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"package8-personal-stage.enc"
            write_personal_candidate_stage(path,receipt,"test-long-private-passphrase")
            self.assertNotIn(url.encode(),path.read_bytes())
            self.assertEqual(json.loads(decrypt(path.read_bytes(),"test-long-private-passphrase")),receipt)
            with self.assertRaises(FileExistsError):
                write_personal_candidate_stage(path,receipt,"test-long-private-passphrase")
        with self.assertRaises(ValueError):
            append_verified(raw,[dict(row,logo="https://example.invalid/logo.png")],set())
        for test_rows, blocks, backup_raw in [(rows,{row["url_sha256"]},backup),(rows*2,set(),backup),
            (rows,set(),backup.replace(b"https://example.invalid/other",url.encode())),
            ([(row,dict(obs,personal_playback_observed=False),publisher,logo)],set(),backup),
            ([(row,obs,publisher,dict(logo,publisher_page_sha256="c"*64))],set(),backup)]:
            with self.assertRaises(ValueError):
                personal_candidate_receipt(raw,backup_raw,test_rows,blocks)
