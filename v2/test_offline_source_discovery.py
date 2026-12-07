"""Exercise the common discovery entry point with two local catalogue sources."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from v2 import discover


class OfflineSourceDiscoveryTests(unittest.TestCase):
    def test_pool_and_source_loss_from_existing_snapshots(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            live = root / "main.m3u8"
            live.write_text("#EXTM3U\n")
            first = root / "first.m3u"
            second = root / "second.m3u"
            sample = ('#EXTM3U\n#EXTINF:-1 tvg-id="Test.tr",TEST CHANNEL\n'
                      'https://example.invalid/test.m3u8\n')
            for path in (first, second):
                path.write_text(sample)
            reports = (root / "baseline.json", root / "degraded.json")
            args = ["discover", "--offline",
                    "--offline-source", f"iptv-org-tr={first}",
                    "--offline-source", f"iptv-org-az={second}"]
            with (patch.object(discover, "LIVE", live),
                  patch.object(discover, "read_source", side_effect=AssertionError("network requested")),
                  patch("sys.argv", [*args, "--offline-report", str(reports[0])])):
                discover.main()
            baseline = json.loads(reports[0].read_text())
            self.assertEqual(baseline["mode"], "offline-source-snapshots")
            self.assertEqual(baseline["source_count"], 2)
            self.assertEqual(baseline["total_unique_candidates"], 1)
            self.assertEqual(set(baseline["candidates"][0]["source_ids"]), {"iptv-org-tr", "iptv-org-az"})
            self.assertNotIn("https://example.invalid/test.m3u8", reports[0].read_text())
            self.assertFalse(baseline["production_accepted"])

            second.write_text("#EXTM3U\n#EXT-X-TARGETDURATION:6\n")
            with (patch.object(discover, "LIVE", live),
                  patch.object(discover, "read_source", side_effect=AssertionError("network requested")),
                  patch("sys.argv", [*args, "--offline-report", str(reports[1]),
                                     "--previous-report", str(reports[0])])):
                with self.assertRaisesRegex(SystemExit, "Source-loss regression"):
                    discover.main()
            degraded = json.loads(reports[1].read_text())
            self.assertEqual(degraded["source_loss_audit"]["findings"][0]["source"], "iptv-org-az")
            self.assertEqual(degraded["errors"][0]["error"], "NoChannelInventory")
            self.assertEqual(live.read_text(), "#EXTM3U\n")
