"""Network-free regressions for program-bound MPTS proposal primitives."""
import json
import shutil
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from v2.mpts_program_evidence import (
    program_key, record_program, measure_program, observe_program,
    verify_name_logo, archive_indexes, blocked_program, archive_program_proposal,
)
from v2.dedup_archive import SCHEMA
from v2.secure_archive import encrypt
from v2.playlist_parts_manager import checksum, split_records
from v2.turkic_auto_pipeline import OWNER_DIRECT_COMMAND
from v2.test_shared_url_safe_probe import stream_sample

URL = "https://example.invalid/mux.ts"
SECRET = "offline-fixture-passphrase"

def record(n, name):
    return (f'#EXTINF:-1 tvg-id="fixture{n}" group-title="HABER (5)",{name}\n'
            f'#EXTVLCOPT:program={n}\n{URL}\n').encode()

class ProgramEvidenceTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg tools required")
    def test_real_transport_with_two_distinct_programs(self):
        args = ["ffmpeg", "-nostdin", "-loglevel", "error"]
        for source in ("color=red:s=320x240:r=10", "color=blue:s=640x360:r=10"):
            args.extend(["-f", "lavfi", "-i", source])
        args.extend(["-map", "0:v", "-map", "1:v", "-t", "1", "-c:v", "mpeg2video",
                     "-program", "program_num=101:st=0", "-program", "program_num=202:st=1",
                     "-f", "mpegts", "pipe:1"])
        transport = subprocess.check_output(args, timeout=30)
        observations = [observe_program(transport, n, "ffmpeg", None) for n in (101, 202, 303)]
        for observation, size in zip(observations, [(320, 240), (640, 360)]):
            self.assertEqual(observation["status"], "PROGRAM_OBSERVED")
            measured = observation["measurements"]
            self.assertEqual((measured["width"], measured["height"]), size)
        self.assertNotEqual(observations[0]["program_sample_sha256"], observations[1]["program_sample_sha256"])
        self.assertEqual(observations[2]["status"], "PROGRAM_UNVERIFIED")

    def test_program_key_normalization_and_selector(self):
        self.assertEqual(program_key(URL,101),program_key("https://EXAMPLE.invalid:443/mux.ts",101))
        self.assertNotEqual(program_key(URL,101),program_key(URL,102))
        self.assertEqual(record_program(record(101,"TRT 1")),101)
        self.assertIsNone(record_program(record(101,"TRT 1")+b"#EXTVLCOPT:program=102\n"))
        with self.assertRaises(ValueError):
            program_key(URL,True)

    def test_measurement_is_selected_program_and_packet_bitrate(self):
        calls=[]
        def runner(args,**kwargs):
            calls.append(args)
            self.assertEqual(kwargs["input"],b"fixture")
            self.assertIn("p:202:v:0",args)
            self.assertIn("pipe:0",args)
            payload=(dict(streams=[dict(codec_type="video",width=1280,height=720,avg_frame_rate="25/1")])
                     if "-show_streams" in args else
                     dict(packets=[dict(dts_time=0,size=1000000,duration_time=0),
                                   dict(dts_time=10,size=1000000,duration_time=0)]))
            return SimpleNamespace(returncode=0,stdout=json.dumps(payload).encode())
        value=measure_program(b"fixture",202,runner=runner)
        self.assertEqual((value["width"],value["height"],value["fps"],value["video_bitrate"]),(1280,720,25,1600000))
        self.assertEqual(len(calls),2)

    def test_program_only_remux_and_language(self):
        data=stream_sample()
        runner=Mock(return_value=SimpleNamespace(returncode=0,stdout=b"isolated"))
        tracks=dict(asr_tracks=[dict(speech_detected=True,detected_language="tr",language_probability=.95)],
                    webvtt_tracks=[dict(cue_count=2,tag_and_text_turkish_hint=True)],
                    ocr=dict(_identity_text="Fixture TV"))
        with patch("v2.mpts_program_evidence.language_tracks",return_value=tracks) as analyze, \
             patch("v2.mpts_program_evidence.measure_program",return_value={"height":720}):
            value=observe_program(data,202,"ffmpeg",None,runner=runner)
        self.assertIn("0:p:202",runner.call_args.args[0])
        self.assertEqual(analyze.call_args.args[0],b"isolated")
        self.assertTrue(value["language"]["turkish_speech_observed"])
        self.assertEqual(value["language"]["turkish_subtitle_cue_hint_samples"],1)
        self.assertFalse(value["publication_authorized"])
        runner.reset_mock()
        self.assertEqual(observe_program(data,999,"ffmpeg",None,runner=runner)["status"],"PROGRAM_UNVERIFIED")
        runner.assert_not_called()

    def test_name_and_logo_require_independent_program_evidence(self):
        logo=b"fixture logo"
        publisher=dict(program_key=program_key(URL,101),name="Fixture TV",labels=["Fixture TV"],
            publisher_program_verified=True,page_sha256="a"*64,official_logo_program_verified=True,
            logo_sha256=checksum(logo))
        obs=[dict(program_number=101,status="PROGRAM_OBSERVED",sample_sha256=c*64,program_sample_sha256=c*64,branding_text="Fixture TV")
             for c in ("b","c")]
        decode=Mock()
        value=verify_name_logo(URL,101,obs,publisher,logo,decode_logo=decode)
        self.assertTrue(value["identity_verified"])
        self.assertTrue(value["logo_verified"])
        decode.assert_called_once_with(logo)
        repeated_program = [dict(o, program_sample_sha256="b"*64) for o in obs]
        self.assertFalse(verify_name_logo(URL,101,repeated_program,publisher,logo)["identity_verified"])
        self.assertFalse(verify_name_logo(URL,202,obs,publisher)["identity_verified"])
        self.assertFalse(verify_name_logo(URL,101,[obs[0],obs[0]],publisher)["identity_verified"])
        self.assertFalse(verify_name_logo(URL,101,obs,publisher,b"wrong",decode_logo=decode)["logo_verified"])

class ProgramArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deleted=encrypt(json.dumps(dict(schema=1,entries={})).encode(),SECRET)
        cls.dedup=encrypt(json.dumps(dict(schema=SCHEMA,entries={})).encode(),SECRET)

    def proposal(self, raw, reason="OWNER_DELETED"):
        rec=split_records(raw)[1][0]
        spec=dict(authority=OWNER_DIRECT_COMMAND,request="Fixture owner command",
                  expected_sha256=checksum(raw),position=1,record_sha256=checksum(rec),reason=reason)
        identity=dict(program_key=program_key(URL,101),identity_verified=True,name="TRT 1")
        return archive_program_proposal(raw,spec,identity,self.deleted,self.dedup,SECRET)

    def test_one_deleted_four_preserved(self):
        raw=b"#EXTM3U\n"+record(101,"TRT 1")+b"".join(record(n,"Channel "+str(n)) for n in range(102,106))
        result=self.proposal(raw)
        self.assertEqual(result["remaining_records"],split_records(raw)[1][1:])
        self.assertFalse(result["publication_authorized"])
        indexes=archive_indexes(result["encrypted_archive"],self.dedup,SECRET)
        self.assertTrue(blocked_program(URL,101,indexes))
        self.assertTrue(all(not blocked_program(URL,n,indexes) for n in range(102,106)))
        self.assertEqual(indexes[0],set())

    def test_ambiguous_selector_and_duplicate_owner_delete_stop(self):
        raw=b"#EXTM3U\n"+record(101,"TRT 1")+record(102,"Channel B").replace(b"#EXTVLCOPT:program=102\n",b"")
        with self.assertRaisesRegex(ValueError,"Ambiguous shared URL"):
            self.proposal(raw)
        raw=b"#EXTM3U\n"+record(101,"TRT 1")*2+record(102,"Channel B")
        with self.assertRaisesRegex(ValueError,"Ambiguous program occurrence"):
            self.proposal(raw)
        result=self.proposal(raw,"EXACT_PROGRAM_COPY")
        self.assertEqual(result["archive_schema"],SCHEMA)
        self.assertEqual(len(result["remaining_records"]),2)
        indexes=archive_indexes(self.deleted,result["encrypted_archive"],SECRET)
        self.assertFalse(blocked_program(URL,102,indexes))

    def test_missing_archive_fails_closed(self):
        with self.assertRaises(ValueError):
            archive_indexes(self.deleted,None,SECRET)


class IntegrationGuardTests(unittest.TestCase):
    def test_legacy_delete_cannot_blacklist_shared_program_url(self):
        from v2.block2_archive_proposal import archive_selection
        raw=b"#EXTM3U\n"+record(101,"TRT 1")+record(102,"Channel B")
        spec=dict(authority=OWNER_DIRECT_COMMAND,request="Fixture owner command",
                  expected_sha256=checksum(raw),positions=[1],reason="OWNER_DELETED")
        with self.assertRaisesRegex(ValueError,"Program-scoped archive"):
            archive_selection(raw,spec,SECRET)

    def test_alternate_audio_is_not_language_tag_proof(self):
        from v2.stage2_subtitle_rendition import observe_audio_renditions
        root="https://example.invalid/master.m3u8"
        data={root:b'#EXTM3U\n#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="a",NAME="Turkish",LANGUAGE="tr",URI="audio.m3u8"\n#EXT-X-STREAM-INF:BANDWIDTH=1000,AUDIO="a"\nvideo.m3u8\n',
              "https://example.invalid/audio.m3u8":b"#EXTM3U\n#EXTINF:3,\naudio.aac\n",
              "https://example.invalid/audio.aac":b"fixture"}
        analyzer=Mock(return_value=dict(speech_detected=True,detected_language="en"))
        with patch("v2.stage2_subtitle_rendition.public_asset",return_value=True):
            result=observe_audio_renditions(root,read=lambda u,*a:data[u],analyze_audio=analyzer)
        self.assertEqual(result[0]["declared_language"],"tr")
        self.assertEqual(result[0]["speech"]["detected_language"],"en")
        self.assertFalse(result[0]["publication_authorized"])
        analyzer.assert_called_once_with(b"fixture","aac")

    def test_review_retains_conflicting_program_claims_without_admission(self):
        from v2.discover import candidate_pool
        text=(b"#EXTM3U\n"+record(101,"TRT 1")+record(102,"Channel B")).decode()
        pool,review=candidate_pool([("fixture",text)],"#EXTM3U\n",{"fixture":"TR"})
        self.assertEqual(pool,[])
        self.assertEqual({r["program_number"] for r in review},{101,102})


class ScopedIntegrationTests(unittest.TestCase):
    def test_verified_candidate_same_url_distinct_program(self):
        from v2.mpts_program_evidence import verified_program_candidates
        row=dict(url=URL,program_number=102,name="Channel B",country="TR",tvg_id="b")
        k=program_key(URL,102)
        proof=dict(program_key=k,identity_verified=True,logo_verified=True,
                   distribution_rights_verified=True,clear_stream_verified=True,name="Channel B")
        existing=[dict(url=URL,program_number=101)]
        self.assertEqual(len(verified_program_candidates([row],existing,(set(),set()),{k:proof})),1)
        self.assertEqual(verified_program_candidates([row],existing,(set(),{k}),{k:proof}),[])
        self.assertEqual(verified_program_candidates([row],[dict(url=URL)],(set(),set()),{k:proof}),[])
        self.assertEqual(verified_program_candidates([row],existing,(set(),set()),{}),[])


    def test_conflicting_program_claim_cannot_borrow_valid_sibling_proof(self):
        from v2.mpts_program_evidence import verified_program_candidates
        a=dict(url=URL,program_number=102,name="Channel B",country="TR",tvg_id="b")
        b=dict(url=URL,program_number=103,name="Channel C",country="TR",tvg_id="c")
        proofs={program_key(URL,r["program_number"]):dict(program_key=program_key(URL,r["program_number"]),
            name=r["name"],identity_verified=True,logo_verified=True,distribution_rights_verified=True,
            clear_stream_verified=True) for r in (a,b)}
        for conflict in (dict(a,country="US"),dict(a,drm=True),dict(a,name="Other TV"),dict(a,tvg_id="other")):
            for rows in ([a,conflict,b],[conflict,a,b]):
                result=verified_program_candidates(rows,[],(set(),set()),proofs)
                self.assertEqual([r["program_number"] for r in result],[103])
                self.assertFalse(result[0]["publication_authorized"])

class ProductionWiringTests(unittest.TestCase):
    def test_subtitle_independent_samples_and_negative_language(self):
        from v2.turkish_webvtt_evidence import independent_subtitle_review
        a="WEBVTT\n\n00:00:01.000 --> 00:00:05.000\n"+("Bugün İstanbul'da hava çok güzel ve herkes dışarıda. "*3)
        b="WEBVTT\n\n00:00:02.000 --> 00:00:06.000\n"+("Türkiye'de yeni bir gün başladı, şimdi haberleri dinliyoruz. "*3)
        classifier=Mock(return_value={"language":"tr","confidence":.99})
        self.assertTrue(independent_subtitle_review([a,b],classifier)["subtitle_language_verified"])
        self.assertFalse(independent_subtitle_review([a,a],classifier)["subtitle_language_verified"])
        classifier.return_value={"language":"en","confidence":.99}
        self.assertFalse(independent_subtitle_review([a,b],classifier)["subtitle_language_verified"])

    def test_candidate_program_review_requires_both_archive_and_backup_inputs(self):
        from v2.discover import candidate_pool
        with self.assertRaisesRegex(ValueError,"Both authenticated"):
            candidate_pool([],"#EXTM3U\n",{},program_proofs={})

    def test_archive_command_rejects_stale_base(self):
        from v2.package_a_transaction import prepare_transaction
        spec=dict(authority=OWNER_DIRECT_COMMAND,request="Fixture owner command",
                  action="program_archive",expected_sha256="0"*64)
        with self.assertRaisesRegex(ValueError,"Stale owner request"):
            prepare_transaction(b"#EXTM3U\n",spec,SECRET,{})


    def test_program_admission_after_scoped_delete_preserves_siblings(self):
        from v2.mpts_program_evidence import prepare_program_admission
        from v2.playlist_parts_manager import split_records
        raw=b"#EXTM3U\n"+b"".join(record(n,"TRT "+str(n)).replace(b"HABER (5)",b"YEDEKLER (5)") for n in range(101,106))
        raw+='#EXTINF:-1 group-title="ANA ARŞİV (1)",Protected Fixture\nhttps://example.invalid/protected\n'.encode("utf-8")
        deleted,dedup=(encrypt(json.dumps(dict(schema=s,entries={})).encode(),SECRET) for s in (1,SCHEMA))
        spec=dict(authority=OWNER_DIRECT_COMMAND,request="Fixture owner command",
                  expected_sha256=checksum(raw),position=1,record_sha256=checksum(split_records(raw)[1][0]),reason="OWNER_DELETED")
        identity=dict(program_key=program_key(URL,101),identity_verified=True,name="TRT 101")
        archived=archive_program_proposal(raw,spec,identity,deleted,dedup,SECRET)
        current=b"#EXTM3U\n"+b"".join(archived["remaining_records"])
        backups=b"#EXTM3U\n"+record(108,"TRT 108")
        rows=[dict(url=URL,program_number=n,name="TRT "+str(n),country="TR",tvg_id=str(n)) for n in (101,102,106,108)]
        proofs={program_key(URL,r["program_number"]):dict(program_key=program_key(URL,r["program_number"]),name=r["name"],
            identity_verified=True,logo_verified=True,distribution_rights_verified=True,clear_stream_verified=True,
            independent_av_verified=True,logo="https://example.invalid/logo.png") for r in rows}
        with patch("v2.stage1_metadata_refresh.public_asset",return_value=True):
            result=prepare_program_admission(current,backups,rows,proofs,
                dict(deleted=archived["encrypted_archive"],dedup=dedup),SECRET,dict(spec,expected_sha256=checksum(current)))
        self.assertEqual(result["added_programs"],[program_key(URL,106)])
        self.assertEqual([record_program(r) for r in split_records(result["result"])[1]],[102,103,104,105,106,None])
        self.assertEqual(split_records(result["result"])[1][-1],split_records(raw)[1][-1])
        self.assertFalse(result["publication_authorized"])

    def test_subtitle_rendition_classifier_wired(self):
        from v2.stage2_subtitle_rendition import observe_rendition
        root="https://example.invalid/master.m3u8"
        data={root:b'#EXTM3U\n#EXT-X-MEDIA:TYPE=SUBTITLES,GROUP-ID="s",LANGUAGE="tr",URI="sub.m3u8"\n#EXT-X-STREAM-INF:BANDWIDTH=1000,SUBTITLES="s"\nvideo.m3u8\n',
              "https://example.invalid/sub.m3u8":b"#EXTM3U\n#EXTINF:4,\na.vtt\n#EXTINF:4,\nb.vtt\n"}
        for path,words in (("a","Bugün İstanbul'da hava çok güzel ve herkes dışarıda. "),("b","Türkiye'de yeni bir gün başladı, şimdi haberleri dinliyoruz. ")):
            data["https://example.invalid/"+path+".vtt"]=("WEBVTT\n\n00:00:01.000 --> 00:00:05.000\n"+words*3).encode()
        with patch("v2.stage2_subtitle_rendition.public_asset",return_value=True):
            result=observe_rendition(root,read=lambda u,*a:data[u],classify=lambda _:dict(language="tr",confidence=.99))
        self.assertTrue(result["independent_review"]["subtitle_language_verified"])


    def test_owner_program_admission_gate_and_materialization_hold(self):
        from v2.package_a_transaction import prepare_transaction,materialize_transaction
        from v2.shared_url_identity import url_hashes
        raw=b"#EXTM3U\n"+record(101,"TRT 101").replace(b"HABER (5)",b"YEDEKLER (1)")
        raw+=b'#EXTINF:-1 group-title="A (1)",Fixture\nhttps://example.invalid/other\n'
        archives={kind:encrypt(json.dumps(dict(schema=schema,entries={})).encode(),SECRET)
                  for kind,schema in (("deleted",1),("dedup",SCHEMA))}
        row=dict(url=URL,program_number=102,name="TRT 102",country="TR",tvg_id="102")
        k=program_key(URL,102)
        proof=dict(program_key=k,name=row["name"],identity_verified=True,logo_verified=True,
                   distribution_rights_verified=True,clear_stream_verified=True,independent_av_verified=True,
                   logo="https://example.invalid/logo.png")
        spec=dict(authority=OWNER_DIRECT_COMMAND,request="Fixture owner command",action="program_admit",
                  expected_sha256=checksum(raw),program_proofs={k:proof})
        backup=b"#EXTM3U\n"+record(108,"TRT 108")
        with patch("v2.package_a_transaction.mandatory_category_blocks",return_value=url_hashes(URL)):
            with self.assertRaisesRegex(ValueError,"Protected URL"):
                prepare_transaction(raw,spec,SECRET,archives,[row],backup_raw=backup)
        with patch("v2.package_a_transaction.mandatory_category_blocks",return_value=set()),patch("v2.stage1_metadata_refresh.public_asset",return_value=True):
            result,parts,manifest,updated=prepare_transaction(raw,spec,SECRET,archives,[row],backup_raw=backup)
        self.assertIn(b"#EXTVLCOPT:program=102",result)
        self.assertEqual(updated,archives)
        self.assertEqual(manifest["source_sha256"],checksum(raw))
        with self.assertRaisesRegex(ValueError,"independent production publication"):
            materialize_transaction(raw,spec,SECRET,archives,None,[row],backup_raw=backup)

    def test_pinned_local_subtitle_classifier(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from v2.turkish_webvtt_evidence import local_subtitle_classifier,configured_subtitle_classifier
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"fixture.bin"
            data=b"fixture model"
            path.write_bytes(data)
            model=Mock()
            model.predict.return_value=(["__label__tr"],[.99])
            loader=Mock(return_value=model)
            classify=local_subtitle_classifier(path,checksum(data),loader=loader)
            self.assertEqual(classify("fixture text"),dict(language="tr",confidence=.99))
            with self.assertRaisesRegex(ValueError,"digest mismatch"):
                local_subtitle_classifier(path,"0"*64,loader=loader)
            loader.assert_called_once_with(str(path))
        self.assertIsNone(configured_subtitle_classifier({}))
        with self.assertRaises(ValueError):
            configured_subtitle_classifier({"V2_SUBTITLE_MODEL_PATH":"/fixture"})


class WaveOneProgramPreflightTests(unittest.TestCase):
    def test_selected_capture_binding_and_fail_closed(self):
        from v2.mpts_program_evidence import prepare_verified_program_measurements
        samples = [b"first fixture", b"second fixture"]
        digests = [checksum(x) for x in samples]
        def observe(data, number, *args, **kwargs):
            return dict(status="PROGRAM_OBSERVED", program_number=number,
                        sample_sha256=checksum(data), program_sample_sha256=checksum(data+b"program"),
                        publication_authorized=False)
        with patch("v2.mpts_program_evidence.observe_program", side_effect=observe):
            result = prepare_verified_program_measurements(URL, samples, 101, None, None,
                                                            expected_sample_hashes=digests)
            self.assertEqual(result["program_key"], program_key(URL,101))
            self.assertFalse(result["publication_authorized"])
            with self.assertRaises(ValueError):
                prepare_verified_program_measurements(URL, samples, 101, None, None,
                                                       expected_sample_hashes=digests[::-1])

    def test_archive_preflight_rejects_unreviewed_ciphertext_before_transaction(self):
        from v2.mpts_program_evidence import prepare_authenticated_program_archive
        with patch("v2.package_a_transaction.prepare_transaction") as tx:
            with self.assertRaisesRegex(ValueError, "Archive digest mismatch"):
                prepare_authenticated_program_archive(b"", {"action":"program_archive"}, {},
                    {"deleted":b"fixture","dedup":b"fixture"}, SECRET,
                    expected_archive_hashes={"deleted":"0"*64,"dedup":"0"*64}, locked_inventory=None)
            tx.assert_not_called()
