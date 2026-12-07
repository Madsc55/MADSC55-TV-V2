"""Section 1 regression checks. No discovery, playback, EPG or writes to MAIN."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from v2.diaspora_publisher_pages import inspect, PAGES
from v2 import owner_turkic_live as live
from v2.shared_url_safe_probe import SafeFetchError
from v2.stage1_metadata_refresh import confirm, metadata_failure_reason


class Section1SourceRegressions(unittest.TestCase):
    def test_historical_broadcaster_receipt_is_title_only_and_matches_registration(self):
        path = Path(__file__).parent / "reports/diaspora-publisher-pages-20261206.json"
        report = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(report["scope"], "FIRST_PARTY_PAGE_TITLE_ONLY")
        self.assertEqual([(r["channel"], r["publisher_page"]) for r in report["results"]],
                         [(name, url) for name, url, _ in PAGES])
        for r in report["results"]:
            self.assertEqual(r["status"], "PUBLISHER_PAGE_IDENTITY_MATCH")
            self.assertIn(r["matched_field"], {"title", "og:title"})
        for key in ("stream_requested", "language_from_playback_verified",
                    "redistribution_authorization_verified"):
            self.assertIs(report[key], False)

    def test_titles_are_not_inferred_from_body_or_media_manifest(self):
        entry = PAGES[0]
        read = Mock(return_value=("text/html", "utf-8", b"<title>Euro Days</title><p>Euro D</p>"))
        self.assertEqual(inspect(entry, read)["status"], "IDENTITY_NOT_CONFIRMED")
        read.assert_called_once_with(entry[1])
        read.return_value = ("application/vnd.apple.mpegurl", "utf-8", b"#EXTM3U")
        self.assertEqual(inspect(entry, read)["status"], "NOT_HTML")
        read.return_value = ("text/html", "utf-8", b'<meta property="og:title" content="EURO D">')
        self.assertEqual(inspect(entry, read)["status"], "PUBLISHER_PAGE_IDENTITY_MATCH")

    def test_dns_failure_does_not_stop_later_provider_or_start_playback(self):
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",Haber\nhttps://fixture.invalid/a\n'
               b'#EXTINF:-1 group-title="YEDEKLER (1)",Backup\nhttps://fixture.invalid/b\n')
        channels = [dict(id="Fixture1.tr", name="Fixture One", country="TR"),
                    dict(id="Fixture2.tr", name="Fixture Two", country="TR")]
        streams = [dict(channel=ch["id"], url=f"https://fixture.invalid/{i}.m3u8")
                   for i, ch in enumerate(channels)]
        with (tempfile.TemporaryDirectory() as tmp,
              patch.object(live, "fetch", side_effect=[json.dumps(channels), json.dumps(streams)]),
              patch.object(live, "get_quality_decoder", return_value="fixture-not-executed"),
              patch.object(live, "publisher_identity", side_effect=[SafeFetchError("DNS_UNVERIFIED"), {}]) as identity,
              patch.object(live, "bounded_get") as probe,
              patch.object(live, "review") as playback,
              patch.object(live, "materialize") as write):
            receipt = live.run(raw, set(), Path(tmp))
        self.assertEqual(identity.call_count, 2)
        probe.assert_not_called()
        playback.assert_not_called()
        self.assertEqual(write.call_args.args[1][0], raw)
        self.assertEqual(receipt["candidate_failures"], {"DNS_UNVERIFIED": 1, "PUBLISHER_UNCONFIRMED": 1})
        self.assertEqual(receipt["publisher_checks"], 2)
        self.assertEqual(receipt["attempted"], 0)
        self.assertEqual(receipt["added"], 0)
        self.assertFalse(receipt["published"])

    def test_publisher_diagnostics_preserve_feed_distinctions_and_redact_errors(self):
        url = "https://fixture.invalid/exact"
        row = dict(url=url, tvg_id="assigned", logo="")
        match = ("Fixture.tr", "https://fixture.invalid/publisher", ["Fixture"], [])
        reasons = []
        verified = confirm(row, match, {}, read=lambda *_: b'<title>Fixture</title><a href="/variant">x</a>',
                           diagnostics=reasons)
        self.assertEqual(verified, {})
        self.assertEqual(reasons, ["PUBLISHER_STREAM_MISSING"])
        for code in ("ASSET_HTTP_403", "ASSET_HTTP_429", "ASSET_HTTP_503"):
            self.assertEqual(metadata_failure_reason(ValueError(code)), code)
        self.assertEqual(metadata_failure_reason(ValueError("response body: fixture-secret")), "ValueError")
