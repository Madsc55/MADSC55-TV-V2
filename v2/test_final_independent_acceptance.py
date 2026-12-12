"""Independent offline OWNER and safety acceptance fixtures; no production writes."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from v2.block2_owner_integration import parse_command, bind_exact_selectors
from v2.block2_category_archive import transform
from v2.package_a_transaction import verify_category_delta
from v2.package4_owner_metadata import clean_new_name, prepare_bound_chat_command
from v2.package6_setup_security import exact_head_checks, playlist_integrity, save_recovery, recover_to_isolated_file
from v2.playlist_parts_manager import ROOT, checksum
from v2.safe_dash_review import decode_track

RAW = (b'#EXTM3U\n#EXTINF:-1 group-title="A (2)",One\nhttps://example.invalid/a\n'
       b'#EXTINF:-1 group-title="A (2)",Two\nhttps://example.invalid/b\n'
       b'#EXTINF:-1 group-title="B (1)",Three\nhttps://example.invalid/c\n'
       b'#EXTINF:-1 group-title="C (1)",Four\nhttps://example.invalid/d\n')

class FinalIndependentAcceptance(unittest.TestCase):
    def setUp(self):
        for target in ("socket.socket.connect", "socket.getaddrinfo"):
            guard = patch(target, side_effect=AssertionError("Network forbidden"))
            guard.start()
            self.addCleanup(guard.stop)

    def test_owner_revision_range_and_confirmation(self):
        command = '"A" kategorisinin 1. sırasından 2. sırasına kadar olan kanalları "B" kategorisinin sonuna taşı'
        digest = checksum(RAW)
        spec = parse_command(command, digest)
        self.assertEqual(bind_exact_selectors(RAW, spec), spec)
        with self.assertRaises(ValueError):
            bind_exact_selectors(RAW.replace(b"One", b"Changed"), spec)
        with patch("v2.package4_owner_metadata.prepare_chat_command") as send:
            with self.assertRaises(ValueError):
                prepare_bound_chat_command(None, command, digest, b"", [], "", "fixture",
                                           submit=True, confirmation_sha="0"*64)
            send.assert_not_called()
            prepare_bound_chat_command(None, command, digest, b"", [], "", "fixture")
            self.assertFalse(send.call_args.kwargs["submit"])
            with self.assertRaises(ValueError):
                prepare_bound_chat_command(None, command, digest, b"", [], "", "fixture", submit=True, confirmation_sha=digest)
            prepare_bound_chat_command(None, command, digest, b"", [], "", "fixture", submit=True, confirmation_sha=digest, confirmation_command_sha=checksum(command.encode()))
            self.assertTrue(send.call_args.kwargs["submit"])

    def test_category_roundtrip_and_unrelated_mutation_rejection(self):
        secret = "independent-category-fixture"
        hide = parse_command('"A" kategorisini gizle', checksum(RAW))
        reduced, _, _, archive = transform(RAW, hide, secret)
        verify_category_delta(RAW, reduced, hide, secret, None, archive)
        restore = parse_command('"A" kategorisini geri yükle', checksum(reduced))
        recovered, _, _, updated = transform(reduced, restore, secret, archive)
        verify_category_delta(reduced, recovered, restore, secret, archive, updated)
        self.assertEqual(recovered, RAW)
        with self.assertRaises(ValueError):
            verify_category_delta(reduced, recovered.replace(b"Three", b"Wrong"), restore, secret, archive, updated)

    def test_strict_owner_text_and_delete_selection(self):
        digest = checksum(RAW)
        text = '"A" kategorisinin 1. sırasındaki kanalı sil'
        for bad in (None, "", "0"*63, "G"*64):
            with self.assertRaises(ValueError):
                parse_command(text, bad)
        for bad in (text+"\n", text+"\x00", "x"*16001):
            with self.assertRaises(ValueError):
                parse_command(bad, digest)
        spec = parse_command(text,digest)
        direct = dict(spec)
        del direct["channels"]
        for positions in ([True], [0], [5], [1,1], [], [1]*2501):
            with self.assertRaises(ValueError):
                bind_exact_selectors(RAW,dict(direct,positions=positions))
        with self.assertRaises(ValueError):
            bind_exact_selectors(RAW,dict(spec,positions=[1]))
        self.assertEqual(bind_exact_selectors(RAW,dict(direct,positions=[1]))["positions"],[1])

    def test_category_archive_malformed_identity_rejected(self):
        from v2.secure_archive import encrypt, decrypt
        secret = "independent-category-fixture"
        hide = parse_command('"A" kategorisini gizle',checksum(RAW))
        reduced,_,_,archive = transform(RAW,hide,secret)
        doc = json.loads(decrypt(archive,secret))
        entry = next(iter(doc["categories"].values()))
        entry["label"] = "Unrelated"
        bad = encrypt(json.dumps(doc).encode(),secret)
        restore = parse_command('"A" kategorisini geri yükle',checksum(reduced))
        with self.assertRaises(ValueError):
            transform(reduced,restore,secret,bad)

    def test_duplicate_category_archive_keys_rejected(self):
        from v2.secure_archive import encrypt
        secret = "independent-category-fixture"
        bad=encrypt(b'{"schema":1,"categories":{},"categories":{}}',secret)
        spec=parse_command('"A" kategorisini gizle',checksum(RAW))
        with self.assertRaisesRegex(ValueError,"Duplicate category archive key"):
            transform(RAW,spec,secret,bad)

    def test_name_normalization(self):
        for name, expected in (("  izmir   ışık  ", "İZMİR IŞIK"), ("kanal 7", "KANAL 7")):
            self.assertEqual(clean_new_name(name), expected)
        for name in ("", "a,b", "a\nname", "a\u200bname", "x"*161):
            with self.subTest(name=name), self.assertRaises(ValueError):
                clean_new_name(name)

    def test_network_isolation_and_decoder_boundary(self):
        from v2.shared_url_safe_probe import owner_iptv_scope, vetted_target, SafeFetchError
        from v2.shared_url_identity import url_hashes
        url = "https://example.invalid/live"
        with owner_iptv_scope(url, url_hashes(url), {url}):
            with self.assertRaises(SafeFetchError):
                vetted_target("https://EXAMPLE.invalid:443/live")
        for kind in ("audio", "video"):
            runner = Mock(return_value=Mock(returncode=0, stderr=b""))
            decode_track(b"local fixture", kind, runner=runner)
            args = runner.call_args.args[0]
            self.assertEqual(args[args.index("-protocol_whitelist")+1], "pipe")
            self.assertEqual(args[args.index("-i")+1], "pipe:0")

    def test_recovery_integrity_and_exact_head_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)/"setup-recovery.enc"
            dst = Path(tmp)/"setup-recovered.m3u8"
            secret = "independent-recovery-fixture"
            receipt = save_recovery(RAW, src, secret, checksum(RAW))
            with self.assertRaises(ValueError):
                recover_to_isolated_file(src, dst, secret, dict(receipt, recovery_sha256="0"*64))
            self.assertFalse(dst.exists())
            recover_to_isolated_file(src, dst, secret, receipt)
            self.assertEqual(dst.read_bytes(), RAW)
            with self.assertRaises(FileExistsError):
                recover_to_isolated_file(src,dst,secret,receipt)
            self.assertEqual(dst.read_bytes(),RAW)
        head = "a"*40
        runs = [dict(name=n, head_sha=head, status="completed", conclusion="success")
                for n in ("Offline CI", "V2 Main Production Security Gate")]
        self.assertTrue(exact_head_checks(head, runs))
        self.assertFalse(exact_head_checks(head, runs[:1]))
        self.assertFalse(exact_head_checks("b"*40, runs))
        self.assertFalse(exact_head_checks(head, runs+[dict(runs[0], run_number=2, conclusion="failure")]))

    def test_recovery_rejects_bad_cipher_before_creating_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)/"setup-recovery.enc"
            with patch("v2.package6_setup_security.encrypt",return_value=b"invalid"), patch("v2.package6_setup_security.decrypt",return_value=b"wrong"):
                with self.assertRaisesRegex(ValueError,"before write"):
                    save_recovery(RAW,src,"fixture",checksum(RAW))
            self.assertFalse(src.exists())

    def test_logo_validation_rejects_invalid_direct_inputs(self):
        from v2.package4_owner_metadata import verify_logo_image
        for data in (None, b"", "image", b"x"*2000001):
            with self.subTest(kind=type(data)), self.assertRaisesRegex(ValueError,"Invalid logo bytes"):
                verify_logo_image(data)

    def test_readonly_playlist_and_task_scope(self):
        report = playlist_integrity(ROOT)
        self.assertEqual(report["parts"], 22)
        self.assertFalse(report["playlist_modified"])
        state = json.loads((ROOT/"v2/tasks/state.json").read_text())
        plan = state["owner_system_first_plan_20261208"]
        self.assertEqual(sorted(r["id"] for r in plan["items"]), list(range(1,90)))
        for flag in ("channel_transfer_enabled", "scheduler_enabled"):
            self.assertIs(plan[flag], False)
        self.assertIs(plan["epg_cancelled"], True)
        if plan["channel_search_enabled"] or plan["section2_enabled"]:
            self.assertIs(plan["channel_search_enabled"], True)
            self.assertIs(plan["section2_enabled"], True)
            self.assertEqual(plan["owner_authorized_package"], 8)
            self.assertIs(plan["owner_section2_authorized"], True)
            request = state["package8_one_shot_20261212"]
            self.assertIs(request["authorized"], True)
            self.assertIs(request["publication_allowed"], False)
            self.assertIs(request["scheduler_enabled"], False)
            from v2.package7_manual_discovery import require_owner_context
            from v2.package8_live_discovery import require_context
            env = dict(GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",
                       GITHUB_REF="refs/heads/main", GITHUB_ACTOR="Madsc55",
                       GITHUB_TRIGGERING_ACTOR="Madsc55", GITHUB_RUN_ATTEMPT="1",
                       GITHUB_EVENT_NAME="push")
            require_context(env, state)
            with self.assertRaises(ValueError):
                require_owner_context(dict(env, GITHUB_EVENT_NAME="workflow_dispatch"), state)
            for change in (dict(GITHUB_ACTOR="other"), dict(GITHUB_RUN_ATTEMPT="2"),
                           dict(GITHUB_EVENT_NAME="schedule"), dict(GITHUB_REF="refs/heads/dev")):
                with self.assertRaises(ValueError):
                    require_context(dict(env, **change), state)
        else:
            self.assertIs(plan["channel_search_enabled"], False)
            self.assertIs(plan["section2_enabled"], False)
        self.assertEqual(next(r for r in plan["items"] if r["id"]==37)["status"], "cancelled")

if __name__ == "__main__":
    unittest.main()
