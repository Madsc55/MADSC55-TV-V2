"""Offline regression tests for stream URL equivalence."""
import unittest
from v2.shared_url_identity import normalized_url


class PackageOneURLProtection(unittest.TestCase):
    def test_equivalent_urls(self):
        self.assertEqual(normalized_url("https://EXAMPLE.com.:443/live#x"),
                         normalized_url("https://example.com/live"))
        self.assertEqual(normalized_url("http://example.com:80"),
                         normalized_url("http://example.com/"))

    def test_distinct_stream_selectors(self):
        base = "https://example.com/live"
        for other in (base + "?program=2", base + "?token=abc",
                      "https://example.com:8443/live", base + "/"):
            self.assertNotEqual(normalized_url(base), normalized_url(other))

    def test_invalid_authority(self):
        for url in ("https://user@example.com/live", "https://example.com:0/live",
                    "https://example.com:bad/live"):
            self.assertIsNone(normalized_url(url))


    def test_exclusion_inventory_rejects_partially_parsed_snapshot(self):
        from unittest.mock import patch
        from v2.discover import parse_exclusion_inventory
        from v2.package6_setup_security import guarded_inventory_candidates
        raw = b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/a\n"
        self.assertEqual(len(parse_exclusion_inventory(raw.decode())), 1)
        for tail in (b"#EXTINF:-1,Missing address\n",
                     b"#EXTINF:-1,Invalid address\nnot a URL\n",
                     b"https://example.invalid/orphan\n"):
            with patch("v2.package6_setup_security.guarded_candidates") as next_stage:
                with self.assertRaisesRegex(ValueError, "Incomplete exclusion inventory"):
                    guarded_inventory_candidates([], raw, raw + tail, deleted=None, dedup=None, secret=None)
                next_stage.assert_not_called()

    def test_normalized_queue_and_distinct_alternatives(self):
        from v2.discovery_metadata_queue import queue_candidates, sha
        existing = "https://example.invalid/live"
        archived = "https://example.invalid/retired"
        alias = "https://EXAMPLE.INVALID.:443/live"
        stale = "https://EXAMPLE.INVALID.:443/retired"
        alternatives = [existing + "?program=2", "https://example.invalid/LIVE"]
        prior = [{"url": stale, "url_sha256": sha(stale), "status": "AV_UNVERIFIED"}]
        rows = queue_candidates([alias, stale, *alternatives, alternatives[0].replace(
            "example.invalid", "EXAMPLE.INVALID:443")], [existing], {}, {}, prior, {sha(archived)})
        self.assertEqual(len(rows), 2)
        self.assertEqual({normalized_url(r["url"]) for r in rows}, set(alternatives))
        self.assertTrue(all(r["url_sha256"] == sha(r["url"]) for r in rows))

    def test_both_archives_are_authenticated_and_all_reasons_block_rediscovery(self):
        from base64 import b64encode
        import json
        from hashlib import sha256
        from v2.dedup_archive import SCHEMA
        from v2.package_a_transaction import authenticated_blocks
        from v2.secure_archive import encrypt
        from v2.shared_url_identity import url_hashes

        secret = "test-fixture-archive-policy-only"

        def archived_doc(schema, url, reason):
            block = b"#EXTINF:-1,Fixture\n" + url.encode() + b"\n"
            entry = {"record_b64": b64encode(block).decode(),
                     "record_sha256": sha256(block).hexdigest(),
                     "url_sha256": sha256(url.encode()).hexdigest(), "reason": reason}
            return encrypt(json.dumps({"schema": schema, "entries": {"fixture": entry}}).encode(), secret)

        a = archived_doc(1, "https://EXAMPLE.invalid:443/deleted", "CONFIRMED_DEAD")
        b = archived_doc(SCHEMA, "https://EXAMPLE.invalid:443/copy", "IDENTICAL_URL_DUPLICATE")
        blocked = authenticated_blocks(a, b, secret)
        for url in ("https://example.invalid/deleted", "https://example.invalid/copy"):
            self.assertTrue(url_hashes(url) & blocked)
        for pair in ((None, b), (a, None), (b"tampered", b)):
            with self.assertRaises((ValueError, KeyError)):
                authenticated_blocks(*pair, secret)

    def test_final_admission_requires_scope_clear_and_unique_address(self):
        from v2.block3_turkic_admission import admit
        from v2.playlist_parts_manager import checksum
        from v2.test_block3_turkic_admission import candidate

        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n'
               b'#EXTINF:-1 group-title="YEDEKLER (1)",Backup\nhttps://example.invalid/b\n')
        rows = [candidate("https://EXAMPLE.invalid.:443/a"),
                candidate("https://EXAMPLE.invalid.:443/b"),
                dict(candidate("https://example.invalid/foreign"), origin="DE"),
                dict(candidate("https://example.invalid/foreign-speech"), origin="DE",
                     language="az", speech_review_verified=True),
                dict(candidate("https://example.invalid/radio"), media_type="audio"),
                dict(candidate("https://example.invalid/drm"), drm_protected=True),
                dict(candidate("https://example.invalid/unknown"), encryption_status="UNKNOWN"),
                dict(candidate("https://example.invalid/diaspora"), origin="DE",
                     language="tr", speech_review_verified=True),
                candidate("https://example.invalid/b?program=2"),
                candidate("https://EXAMPLE.invalid:443/b?program=2")]
        result, _, _, report = admit(raw, rows, set(), checksum(raw))
        self.assertEqual(report["added"], 2)
        self.assertIn(b"https://example.invalid/diaspora\n", result)
        self.assertIn(b"https://example.invalid/b?program=2\n", result)
        self.assertNotIn(b"/foreign", result)


    def test_legacy_direct_entrypoints_stop_before_io(self):
        from v2 import import_all_available_candidates, turkish_discovery

        for legacy in (import_all_available_candidates, turkish_discovery):
            with self.subTest(module=legacy.__name__):
                with self.assertRaisesRegex(SystemExit, "Legacy direct .* disabled"):
                    legacy.main()


    def test_hash_only_policy_records_cannot_certify_complete_exclusion(self):
        import json
        from v2.dedup_archive import SCHEMA
        from v2.package_a_transaction import authenticated_blocks
        from v2.secure_archive import encrypt
        secret = "local-regression-archives-only"
        old = encrypt(json.dumps({"schema": 1, "entries": {},
                                  "stream_policy_blocks": {"a" * 64: "ENCRYPTED_STREAM"}}).encode(), secret)
        dedup = encrypt(json.dumps({"schema": SCHEMA, "entries": {}}).encode(), secret)
        with self.assertRaisesRegex(ValueError, "lack verified normalized"):
            authenticated_blocks(old, dedup, secret)

    def test_explicit_foreign_row_cannot_inherit_target_feed_scope(self):
        from v2.discover import candidate_pool
        text = ('#EXTM3U\n'
                '#EXTINF:-1 tvg-country="US" tvg-language="eng",Foreign\n'
                'https://example.invalid/foreign\n'
                '#EXTINF:-1 tvg-country="DE" tvg-language="tur",Diaspora\n'
                'https://example.invalid/diaspora\n'
                '#EXTINF:-1 tvg-country="KZ" tvg-language="kaz",Turkic\n'
                'https://example.invalid/turkic\n')
        rows, _ = candidate_pool([("fixture", text)], "#EXTM3U\n", {"fixture": "TR"})
        self.assertEqual({row["name"] for row in rows}, {"Diaspora", "Turkic"})

    def test_legacy_av_probe_is_not_called_for_encrypted_or_partial_manifest(self):
        from unittest.mock import Mock, patch
        from v2 import real_ibo_scan
        for status, data in (
            (200, b'#EXTM3U\n#EXT-X-KEY:METHOD=AES-128,URI="ignored"\n#EXTINF:6,\nclip.ts\n'),
            (206, b'#EXTM3U\n#EXT-X-TARGETDURATION:6\n#EXTINF:6,\nclip.ts\n'),
            (200, b'#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=100\nchild.m3u8\n'),
        ):
            with self.subTest(status=status, data=data):
                response = Mock(status=status, headers={}, **{"read.return_value": data})
                import contextlib
                with (patch.object(real_ibo_scan.urllib.request, "urlopen", return_value=contextlib.nullcontext(response)),
                      patch.object(real_ibo_scan, "probe") as probe):
                    self.assertIsNone(real_ibo_scan.check_hls({"url": "https://example.invalid/live.m3u8"}, 1))
                    probe.assert_not_called()


    def test_archive_readiness_receipt_never_claims_external_restore(self):
        import json
        from v2.dedup_archive import SCHEMA
        from v2.discovery_archive_readiness import verify_archives
        from v2.playlist_parts_manager import checksum
        from v2.secure_archive import encrypt
        secret = "local-regression-archives-only"
        deleted, dedup = (encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), secret)
                          for schema in (1, SCHEMA))
        params = dict(deleted_sha256=checksum(deleted), dedup_sha256=checksum(dedup), secret=secret)
        receipt = verify_archives(deleted, dedup, **params)
        self.assertEqual(receipt["status"], "ARCHIVE_INPUTS_AUTHENTICATED")
        self.assertFalse(receipt["storage_provenance_verified"])
        self.assertFalse(receipt["playlist_modified"])
        with self.assertRaisesRegex(ValueError, "reviewed SHA-256"):
            verify_archives(deleted, dedup + b"bad", **params)

    def test_retired_provisional_writer_refuses_any_delta(self):
        from v2.package_a_physical_publish import apply
        with self.assertRaisesRegex(ValueError, "Metadata-only publication disabled"):
            apply({"records_hex": ["00"]})


    def test_backup_pool_exclusion_preserves_distinct_alternatives(self):
        from v2.discover import candidate_pool
        def catalogue(url):
            return '#EXTM3U\n#EXTINF:-1 tvg-country="TR",TEST TV\n'+url+'\n'
        backup=catalogue("https://example.invalid/a")
        candidate=catalogue("https://EXAMPLE.INVALID:443/a")+catalogue("https://example.invalid/a?program=2")
        rows,_=candidate_pool([("fixture",candidate)],"#EXTM3U\n",{"fixture":"TR"},backup_text=backup)
        self.assertEqual([r["url"] for r in rows],["https://example.invalid/a?program=2"])
        with self.assertRaises(ValueError):
            candidate_pool([], "#EXTM3U\n", {}, blocked=None)

    def test_online_backup_failure_precedes_source_requests(self):
        from unittest.mock import patch
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from v2 import discover
        with TemporaryDirectory() as work:
            root=Path(work)
            main=root/"main.m3u"
            main.write_text("#EXTM3U\n")
            a,b=root/"a.enc",root/"b.enc"
            a.write_bytes(b"fixture")
            b.write_bytes(b"fixture")
            with patch.object(discover,"LIVE",main), patch.object(discover,"BACKUPS",root/"missing.m3u"), patch("v2.package_a_transaction.authenticated_blocks",return_value=set()), patch.object(discover,"read_source",side_effect=AssertionError("network")), patch("sys.argv",["discover","--deleted-broken-archive",str(a),"--dedup-archive",str(b)]):
                with self.assertRaises((OSError,ValueError)):
                    discover.main()


    def test_legacy_online_routes_reject_partial_exclusion_before_network(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from v2 import discover, rediscover_historical_candidates as recovery

        raw = b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/a\n"
        with TemporaryDirectory() as work:
            root = Path(work)
            main, backup = root / "main.m3u", root / "backup.m3u"
            a, b = root / "a.enc", root / "b.enc"
            a.write_bytes(b"fixture")
            b.write_bytes(b"fixture")
            archives = ["--deleted-broken-archive", str(a), "--dedup-archive", str(b)]
            recover = ["recovery", "--main", str(main), "--backup", str(backup),
                       "--old", str(root / "old.json"), "--new", str(root / "new.json"),
                       "--sources", str(root / "sources.json"), "--output", str(root / "out.json")]
            for broken in (main, backup):
                main.write_bytes(raw)
                backup.write_bytes(raw)
                broken.write_bytes(raw + b"#EXTINF:-1,Missing URL\n")
                with self.subTest(broken=broken.name):
                    with (
                        patch("v2.package7_manual_discovery.require_owner_context"),
                        patch("v2.package_a_transaction.authenticated_blocks", return_value=set()),
                        patch.object(discover, "LIVE", main),
                        patch.object(discover, "BACKUPS", backup),
                        patch("v2.package2_connectors.read_catalogue") as network,
                        patch.object(recovery, "fetch") as historical_fetch,
                    ):
                        with patch("sys.argv", ["discover"] + archives):
                            with self.assertRaisesRegex(ValueError, "Incomplete exclusion inventory"):
                                discover.main()
                        with patch("sys.argv", recover + archives):
                            with self.assertRaisesRegex(ValueError, "Incomplete exclusion inventory"):
                                recovery.main()
                        network.assert_not_called()
                        historical_fetch.assert_not_called()

    def test_historical_empty_catalogue_is_incomplete_not_success(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from v2 import rediscover_historical_candidates as recovery

        with TemporaryDirectory() as work:
            root = Path(work)
            raw = b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/a\n"
            for name in ("main.m3u", "backup.m3u"):
                (root / name).write_bytes(raw)
            for name in ("a.enc", "b.enc"):
                (root / name).write_bytes(b"fixture")
            for name in ("old.json", "new.json"):
                (root / name).write_text(json.dumps({"channel_results": []}))
            (root / "sources.json").write_text(json.dumps({"sources": [
                {"id": "fixture", "url": "https://example.invalid/catalogue"}]}))
            argv = ["recovery"]
            for key, name in (("main", "main.m3u"), ("backup", "backup.m3u"),
                              ("deleted-broken-archive", "a.enc"), ("dedup-archive", "b.enc"),
                              ("old", "old.json"), ("new", "new.json"),
                              ("sources", "sources.json"), ("output", "out.json")):
                argv.extend(["--" + key, str(root / name)])
            with (
                patch("sys.argv", argv),
                patch("v2.package7_manual_discovery.require_owner_context"),
                patch("v2.package_a_transaction.authenticated_blocks", return_value=set()),
                patch.object(recovery, "fetch", return_value="#EXTM3U\n"),
                patch.object(recovery, "candidate_pool") as pool,
            ):
                with self.assertRaisesRegex(SystemExit, "coverage is incomplete"):
                    recovery.main()
                pool.assert_not_called()
            result = json.loads((root / "out.json").read_text())
            self.assertEqual(result["sources"][0]["status"], "FETCH_FAILED")

    def test_archive_coverage_legacy_record_hash_and_distinct_witnesses(self):
        import base64
        import hashlib
        import json
        from v2.dedup_archive import SCHEMA
        from v2.discovery_archive_readiness import verify_url_coverage
        from v2.secure_archive import encrypt
        secret = "local-regression-only"
        digest = lambda b: hashlib.sha256(b).hexdigest()

        def ledger(schema, url, reason):
            block = b"#EXTINF:-1,Fixture\n" + url.encode() + b"\n"
            return encrypt(json.dumps({"schema": schema, "entries": {"old": {
                "record_b64": base64.b64encode(block).decode(),
                "record_sha256": digest(block),
                "url_sha256": digest(url.encode()), "reason": reason}}}).encode(), secret)

        deleted = ledger(1, "https://EXAMPLE.invalid:443/deleted", "OWNER_DELETED")
        dedup = ledger(SCHEMA, "https://EXAMPLE.invalid:443/copy", "IDENTICAL_URL_DUPLICATE")
        args = dict(deleted_sha256=digest(deleted), dedup_sha256=digest(dedup), secret=secret,
                    expected_urls=["https://example.invalid/deleted", "https://example.invalid/copy"],
                    distinct_urls=["https://example.invalid/deleted?program=2",
                                   "https://example.invalid/COPY"])
        report = verify_url_coverage(deleted, dedup, **args)
        self.assertTrue(report["url_coverage_witnesses_verified"])
        self.assertFalse(report["storage_provenance_verified"])
        self.assertNotIn("https://", str(report))
        with self.assertRaisesRegex(ValueError, "witness mismatch"):
            verify_url_coverage(deleted, dedup, **dict(args, distinct_urls=args["expected_urls"]))
        with self.assertRaisesRegex(ValueError, "witness mismatch"):
            verify_url_coverage(deleted, dedup, **dict(args, expected_urls=args["distinct_urls"]))


if __name__ == "__main__":
    unittest.main()
