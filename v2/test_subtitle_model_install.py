"""Verify the provisioned language model without accessing any channel."""
import os
import unittest
from pathlib import Path
from unittest.mock import patch
from v2.turkish_webvtt_evidence import configured_subtitle_classifier

MODEL_SHA256 = "8f3472cfe8738a7b6099e8e999c3cbfae0dcd15696aac7d7738a8039db603e83"

class SubtitleModelInstallTests(unittest.TestCase):
    def test_missing_and_partial_configuration(self):
        self.assertIsNone(configured_subtitle_classifier({}))
        with self.assertRaises(ValueError):
            configured_subtitle_classifier({"V2_SUBTITLE_MODEL_PATH": "/missing/lid.176.ftz"})

    @unittest.skipUnless(os.environ.get("V2_VERIFY_REAL_SUBTITLE_MODEL") == "1",
                         "Requires independently provisioned model")
    def test_real_model(self):
        self.assertEqual(os.environ["V2_SUBTITLE_MODEL_SHA256"], MODEL_SHA256)
        self.assertEqual(Path(os.environ["V2_SUBTITLE_MODEL_PATH"]).name, "lid.176.ftz")
        classify = configured_subtitle_classifier(os.environ)
        for text, language in (
            ("Bugün Türkiye genelinde hava sıcaklıkları yükseliyor. Yarın birçok bölgede yağmur bekleniyor. Meteoroloji uzmanları vatandaşları dikkatli olmaları konusunda uyardı.", "tr"),
            ("The weather forecast predicts heavy rain tomorrow. Residents should prepare for changing conditions and follow local weather reports.", "en"),
        ):
            result = classify(text)
            self.assertEqual(result["language"], language)
            self.assertGreaterEqual(result["confidence"], 0.5)
            self.assertLessEqual(result["confidence"], 1.0)
        with patch("fasttext.load_model") as loader:
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                configured_subtitle_classifier(dict(os.environ, V2_SUBTITLE_MODEL_SHA256="0"*64))
            loader.assert_not_called()

if __name__ == "__main__":
    unittest.main()
