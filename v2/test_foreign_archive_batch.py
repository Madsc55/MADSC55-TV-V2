import json
import tempfile
import unittest
from pathlib import Path
from foreign_archive_plan import next_group
from nonforeign_fresh_full import inventory
from foreign_archive_batch import batch, digest

class ForeignAuditTests(unittest.TestCase):
    def test_scope_and_resume(self):
        raw=('#EXTM3U\n#EXTINF:-1 group-title="YABANCI ARŞİVİ (2)",TRT\nhttps://example.org/a\n'
             '#EXTINF:-1 group-title="YABANCI ARŞİVİ (2)",TV\nhttps://example.org/b\n').encode()
        self.assertEqual(len(inventory(raw,"foreign")),2)
        def probe(row):
            return {**{k:v for k,v in row.items() if k!="url"},"rounds":[{}, {}, {}]}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"batch-0.json"
            first=batch(raw,0,p,probe,expected=2)
            self.assertTrue(first["complete"])
            self.assertEqual(batch(raw,0,p,lambda _:self.fail("retested"),resume=p,expected=2),first)
    def test_plan_rejects_stale(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            self.assertEqual(next_group(p,"a"),list(range(20)))
            (p/"batch-0.json").write_text(json.dumps({"playlist_sha256":"b","batch":0,"scope":"foreign"}))
            with self.assertRaises(ValueError):
                next_group(p,"a")

    def test_foreign_name_does_not_exclude_speech_candidate(self):
        from foreign_archive_batch import language_candidate
        row={"turkic_metadata_hint":"Belirsiz/diğer","rounds":[{"evidence":[{"video":True,"audio":True}]}],
             "language_review":[{"asr":{"speech_detected":True,"detected_language":"az"}}]}
        result=language_candidate(row)
        self.assertTrue(result["candidate"])
        self.assertFalse(result["reorder_eligible"])
        self.assertFalse(result["identity_verified"])

    def test_asr_error_does_not_discard_ocr_or_subtitle(self):
        from types import SimpleNamespace
        from v2.foreign_language_sample import sample
        def runner(args,**kwargs):
            if args[0]=="tesseract":
                data="Türkçe haber".encode()
            elif "0:a:0" in args:
                data=b"a"*32000
            elif "0:v:0" in args:
                data=b"image"
            else:
                data="WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nGünaydın\n".encode("utf-8")
            return SimpleNamespace(returncode=0,stdout=data)
        def asr(wav,model):
            self.assertIsInstance(wav,Path)
            raise TypeError("fixture")
        result=sample(b"media","mpegts",Path("/usr/bin/ffmpeg"),None,runner,asr)
        self.assertEqual(result["asr"]["error"],"TypeError")
        self.assertEqual(result["ocr"]["status"],"OCR_HINT")
        self.assertEqual(result["webvtt"]["cue_count"],1)

    def test_reorder_preserves_checkpoint_slots_and_duplicates(self):
        from foreign_archive_checkpoint import stable_inventory
        prefix=b'#EXTM3U\n'
        def rec(name,url):
            return ('#EXTINF:-1 group-title="YABANCI ARŞİVİ (3)",'+name+'\nhttps://example.org/'+url+'\n').encode()
        a,b,c=rec("A","same"),rec("B","same"),rec("C","other")
        original=prefix+a+b+a+c
        reordered=prefix+c+a+b+a
        rows=stable_inventory(reordered,original)
        self.assertEqual([x["record_sha256"] for x in rows],[x["record_sha256"] for x in inventory(original,"foreign")])
        with self.assertRaises(ValueError):
            stable_inventory(prefix+c+a+b+c,original)
        def probe(row):
            return {**{k:v for k,v in row.items() if k!="url"},"rounds":[{}, {}, {}]}
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"batch-0.json"
            first=batch(original,0,path,probe,expected=4)
            self.assertEqual(batch(reordered,0,path,lambda _:self.fail("retested"),resume=path,expected=4,baseline=original),first)

    def test_wave_reorder_only_independently_reviewed_healthy_occurrence(self):
        from foreign_archive_reorder import prepare_wave
        def rec(name):
            return ('#EXTINF:-1 group-title="YABANCI ARŞİVİ (3)",'+name+'\nhttps://example.org/'+name+'\n').encode()
        a,b,c=map(rec,("A","B","C"))
        raw=b'#EXTM3U\n'+a+b+c
        row={k:v for k,v in inventory(raw,"foreign")[2].items() if k!="url"}
        row.update(classification="AV_60S_VERIFIED",healthy_rounds=3,rounds=[
            {"healthy_60s":True,"evidence":[{"full_sample":True,"video":True,"audio":True}]} for _ in range(3)])
        review=dict(row,identity_evidence_verified=True,channel_id="C.tr",observed_channel_id="C.tr",
                    origin_review_verified=True,broadcast_origin="TR")
        result,manifest=prepare_wave(raw,raw,[row],[review],"Owner approved foreign reorder")
        self.assertEqual(result,b'#EXTM3U\n'+c+a+b)
        self.assertEqual(manifest["operation"],"reorder")
        self.assertEqual(prepare_wave(raw,raw,[row],[],"Owner approved foreign reorder"),(raw,None))

    def test_legacy_av_requires_replay_and_new_receipt_does_not(self):
        from foreign_archive_wave_review import needs_language_replay
        row={"rounds":[{"evidence":[{"video":True,"audio":True}]}]}
        self.assertTrue(needs_language_replay(row))
        row.update(language_engine_version=2,language_review=[{"sample_sha256":"a"*64,"asr":{},"ocr":{},"webvtt":{}}])
        self.assertFalse(needs_language_replay(row))

    def test_independent_publisher_not_metadata_alone(self):
        from foreign_archive_wave_review import independent_review
        from v2.stage1_metadata_refresh import directory_index
        url="https://example.org/live.m3u8"
        source={"url":url,"tvg_id":""}
        index=directory_index([{"id":"A.tr","name":"A","country":"TR","website":"https://example.org/"}],
                              [{"channel":"A.tr","url":url}],[])
        row={"position":1,"url_sha256":"a"*64,"record_sha256":"b"*64,"healthy_rounds":3,
             "rounds":[{"evidence":[{"video":True,"audio":True}]}]}
        self.assertIsNone(independent_review(source,row,index,lambda *a:b"<title>A</title>"))
        proof=independent_review(source,row,index,lambda *a:b'<title>A</title><video src="/live.m3u8"></video>')
        self.assertTrue(proof["identity_evidence_verified"])
        self.assertEqual(proof["broadcast_origin"],"TR")

    def test_wave_manifest_physical_parts_and_prefix(self):
        from foreign_archive_apply import build_proposal,materialize,REQUEST
        from foreign_archive_reorder import prepare_wave
        from foreign_archive_checkpoint import digest
        from playlist_parts_manager import split_records
        def rec(name,group):
            return ('#EXTINF:-1 group-title="'+group+'",'+name+'\nhttps://example.org/'+name+'\n').encode()
        before=rec("X","OTHER")
        a,b,c=[rec(n,"YABANCI ARŞİVİ (3)") for n in ("A","B","C")]
        after=rec("Y","OTHER2")
        raw=b'#EXTM3U\n'+before+a+b+c+after
        row={k:v for k,v in inventory(raw,"foreign")[2].items() if k!="url"}
        row.update(classification="AV_60S_VERIFIED",healthy_rounds=3,rounds=[
            {"healthy_60s":True,"evidence":[{"full_sample":True,"video":True,"audio":True}]} for _ in range(3)])
        proof=dict(row,identity_evidence_verified=True,channel_id="C.tr",observed_channel_id="C.tr",
                   origin_review_verified=True,broadcast_origin="TR",publisher_page_sha256="a"*64)
        expected,manifest=prepare_wave(raw,raw,[row],[proof],REQUEST)
        receipt={"baseline_sha256":digest(raw),"current_sha256":digest(raw),"completed_records":1,
                 "reviewed":[proof],"manifest":manifest,"result_sha256":digest(expected)}
        proposal=build_proposal(raw,raw,[row],receipt)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"proposal"
            self.assertTrue(materialize(root,proposal))
            written=(root/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
            self.assertEqual(split_records(written)[1],[before,c,a,b,after])
            self.assertEqual(written,expected)
        with self.assertRaises(ValueError):
            build_proposal(raw,raw,[row],dict(receipt,result_sha256="0"*64))

    def test_one_pass_asr_threshold_and_partial_protection(self):
        from foreign_archive_reorder import prepare_wave
        raw=(b'#EXTM3U\n#EXTINF:-1 group-title="YABANCI AR\xc5\x9e\xc4\xb0V\xc4\xb0",A\nhttps://example.org/a\n'
             b'#EXTINF:-1 group-title="YABANCI AR\xc5\x9e\xc4\xb0V\xc4\xb0",B\nhttps://example.org/b\n')
        row={k:v for k,v in inventory(raw,"foreign")[1].items() if k!="url"}
        media={"full_sample":True,"video":True,"audio":True,"quality_flags":[]}
        asr={"speech_detected":True,"detected_language":"tr","language_probability":0.85}
        row.update(rounds=[{"evidence":[media]}, {}, {}],
                   language_review=[{"sample_sha256":"a"*64,"asr":asr}])
        request="Owner approved one pass reorder"
        self.assertIsNotNone(prepare_wave(raw,raw,[row],[],request)[1])
        asr["language_probability"]=0.849
        self.assertIsNone(prepare_wave(raw,raw,[row],[],request)[1])
        asr["language_probability"]=0.99
        media["full_sample"]=False
        self.assertIsNone(prepare_wave(raw,raw,[row],[],request)[1])

    def test_quick_scan_never_filters_foreign_prefix(self):
        from foreign_archive_batch import quick_language_probe
        from foreign_archive_reorder import one_pass_av,one_pass_language
        for prefix in ("DE","FR","US","NL","UK","AR","RU","Unknown"):
            row={"position":1,"url":"https://example.org/live","name":prefix+": TV"}
            def inspect(url,exe,**kwargs):
                self.assertEqual(url,row["url"])
                self.assertEqual(kwargs["seconds"],20)
                kwargs["language_probe"](b"fixture","mpegts")
                return [{"video":True,"audio":True,"full_sample":True,"quality_flags":[]}]
            result=quick_language_probe(row,None,lambda *_:{"asr":{"speech_detected":True,
                "detected_language":"tr","language_probability":0.95}},inspect)
            result["language_review"]=result["local_language_captures"]
            self.assertTrue(one_pass_av(result))
            self.assertTrue(one_pass_language(result))
            self.assertFalse(result["red_eligible"])

    def test_quick_failure_not_dead(self):
        from foreign_archive_batch import quick_language_probe
        row={"position":1,"url":"https://example.org/live"}
        result=quick_language_probe(row,None,lambda *_:self.fail("no media"),
            lambda *a,**k:[{"video":False,"audio":False,"status":"TIMEOUT"}])
        self.assertEqual(result["classification"],"QUICK_RECHECK_REQUIRED")
        self.assertFalse(result["red_eligible"])
