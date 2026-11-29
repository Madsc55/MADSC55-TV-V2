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
