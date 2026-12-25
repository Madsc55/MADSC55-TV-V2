"""Offline, no-network acceptance for the narrowly scoped move-only CI fast path."""
from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from channel_command_engine import operate, record_name, parts_for
from fast_channel_move_scope import eligible_pr, safe_move_bytes, safe_existing_command_bytes
from playlist_parts_manager import checksum
from test_channel_command_engine import SAMPLE

PLAYLIST = "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"


class FastMoveScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.parts = self.root / "v2/playlists/parts"
        self.parts.mkdir(parents=True)
        # Fast path remains strictly order-preserving. Use an already sorted fixture.
        fixture = SAMPLE.replace(b",S\xc3\xb6zl\xc3\xbc TV", b",Z TV").replace(b",Turkish abroad", b",AAA abroad")
        self.original, _, _ = operate(fixture, {"action": "recount",
            "expected_sha256": checksum(fixture)})
        command = {"action": "move", "expected_sha256": checksum(self.original),
                   "source": "YEDEKLER", "target": "YABANCI ARŞİVİ",
                   "range": {"start": 2, "end": 3}}
        self.candidate, _, report = operate(self.original, command)
        payloads, manifest = parts_for(self.candidate, checksum(self.original))
        for name, data in payloads.items():
            (self.parts / name).write_bytes(data)
        (self.parts / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False), encoding="utf-8"
        )
        self.spec = {"base_sha256": checksum(self.original),
                     "result_sha256": checksum(self.candidate), "operation": "move",
                     "request": "Move the requested two source channels to target archive",
                     "channels": report["selected"]}
        (self.root / PLAYLIST).write_bytes(self.candidate)
        (self.root / "v2/ibo_authorized_change.json").write_text(
            json.dumps(self.spec, ensure_ascii=False), encoding="utf-8"
        )

    def test_fast_path_keeps_security_and_skips_only_media_on_moves(self):
        from playlist_parts_manager import ROOT
        gate = (ROOT / ".github/workflows/v2-main-production-safety-gate.yml").read_text(
            encoding="utf-8")
        offline = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("id: move_scope", gate)
        self.assertIn("id: move_scope", offline)
        self.assertIn('git show "$BASE_SHA:v2/fast_channel_move_scope.py"', gate)
        self.assertIn('git show "$BASE_SHA:v2/fast_channel_move_scope.py"', offline)
        section = gate.split(
            "      - name: Ensure FFmpeg is available for real local decoded-media regression"
        )[1].split("      - name: Issue 497 targeted uncertain retry", 1)[0]
        self.assertIn("if: steps.move_scope.outputs.eligible != 'true'", section)
        self.assertNotIn("--allow-unauthenticated", section)
        self.assertNotIn("AllowInsecureRepositories", section)
        self.assertNotIn("trusted=yes", section)
        self.assertIn("Pinned release unavailable; using signed Ubuntu packages", section)
        self.assertIn("bash scripts/install_ci_ffmpeg.sh 1200s", section)
        helper = (ROOT / "scripts/install_ci_ffmpeg.sh").read_text(encoding="utf-8")
        self.assertIn('420s|1200s)', helper)
        self.assertIn('timeout --kill-after=15s "$install_timeout" sudo', helper)
        self.assertIn("APT::Update::Error-Mode=any", helper)
        self.assertIn("Acquire::AllowInsecureRepositories=false", helper)
        self.assertIn("Acquire::AllowDowngradeToInsecureRepositories=false", helper)
        self.assertIn("APT::Get::AllowUnauthenticated=false", helper)
        self.assertNotIn("--allow-unauthenticated", helper)
        self.assertNotIn("trusted=yes", helper)
        self.assertIn("bash scripts/install_ci_ffmpeg.sh 420s", offline)
        self.assertIn('install_ci_ffmpeg /etc/apt/sources.list.d/ubuntu.sources', helper)
        self.assertIn("for attempt in 1 2 3; do", section)
        self.assertIn("timeout --kill-after=15s 240s sudo", section)
        self.assertIn("Acquire::Retries=2", section)
        self.assertIn('if [ "$attempt" -eq 3 ]; then', section)
        self.assertIn("Signed OCR dependencies unavailable after three bounded attempts", section)
        self.assertIn('sleep "$((attempt * 15))"', section)
        self.assertRegex(section, r"Signed OCR dependencies unavailable[^\n]*\n\s+exit 1")
        self.assertIn('install -y --no-install-recommends "${ocr_missing[@]}"', section)
        self.assertIn("tesseract-ocr", section)
        self.assertIn("sha256sum -c -", section)
        self.assertIn(
            "b979d3dc0e574da03186e30704e220a12118ea631adb5cdaf5f26704c9c3a019",
            section)
        self.assertIn("autobuild-2026-12-08-12-40/ffmpeg-n8.1.4-6-gb017be31ff-linux64-gpl-8.1.tar.xz", section)
        self.assertLess(section.index("sha256sum -c -"), section.index("tar -xJf"))
        self.assertIn("drawtext", section)
        self.assertIn("tesseract --list-langs", section)
        self.assertIn("grep -Fxq tur", section)
        self.assertIn(
            "      - name: Fail closed on changes to production trigger/write policy\n"
            "        env:\n"
            "          GH_TOKEN: ${{ github.token }}\n"
            "        run: PYTHONPATH=v2 python v2/main_actions_security_gate.py",
            gate)
        self.assertIn(
            "      - name: Preserve original IBO category and backup invariants\n"
            "        run: python v2/test_playlist_invariants.py", gate)
        self.assertIn("Test channel move invariants and workflow security only", offline)

    def test_historical_replays_require_full_path(self):
        from playlist_parts_manager import ROOT
        import yaml
        for path, job, names in [
            (".github/workflows/v2-main-production-safety-gate.yml", "production-lock",
             ["Identify exact authorized 685 migration", "Build #497 preview from exact historical artifact (no scan, no playlist write)", "Generate SHA-bound 685 uncertain retry plan (offline; no network probes)"]),
            (".github/workflows/ci.yml", "offline-tests",
             ["Run cross-block offline acceptance", "Verify foreign archive offline batch and checkpoint", "Verify deep AV decision lock"]),
        ]:
            doc = yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
            steps = {step.get("name"): step for step in doc["jobs"][job]["steps"]}
            for name in names:
                self.assertIn("steps.move_scope.outputs.eligible != 'true'", steps[name.split(" #", 1)[0].rstrip()]["if"] if name not in steps else steps[name]["if"])

    def test_one_move_passes_and_labels_are_consistent(self):
        self.assertTrue(safe_move_bytes(
            self.original, self.candidate, self.spec, self.parts))
        self.assertEqual(len(self.spec["channels"]), 2)

    def test_current_owner_receipt_and_mixed_part_fast_path(self):
        import hashlib
        from playlist_parts_manager import category,logical,split_records
        command={"action":"move","source":"YEDEKLER","target":"YABANCI ARŞİVİ",
                 "range":{"start":2,"end":3},"expected_sha256":checksum(self.original),
                 "expected_git_blob_sha":hashlib.sha1(b"blob "+str(len(self.original)).encode()+b"\0"+self.original).hexdigest(),
                 "owner_override":True,"request":"OWNER_DIRECT_COMMAND: exact two move"}
        candidate,_,report=operate(self.original,command)
        spec=dict(base_sha256=checksum(self.original),result_sha256=checksum(candidate),
                  operation="move",request=command["request"],channels=report["selected"],
                  command=command,owner_override=True)
        payloads,manifest=parts_for(candidate,checksum(self.original))
        entries=manifest["entries"]
        first,second=entries[-2:]
        mixed=payloads[first["file"]]+payloads[second["file"]]
        payloads[first["file"]]=mixed
        del payloads[second["file"]]
        first["records"]+=second["records"]
        first["sha256"]=checksum(mixed)
        first["groups"]=list(dict.fromkeys(logical(category(r)) for r in split_records(mixed)[1]))
        manifest["entries"]=entries[:-1]
        for path in self.parts.glob("*.m3u"):
            path.unlink()
        for name,data in payloads.items():
            (self.parts/name).write_bytes(data)
        (self.parts/"manifest.json").write_text(json.dumps(manifest))
        self.assertTrue(safe_move_bytes(self.original,candidate,spec,self.parts))
        self.assertFalse(safe_move_bytes(self.original,candidate,dict(spec,channels=["wrong","wrong"]),self.parts))
        first["groups"]=list(reversed(first["groups"]))
        (self.parts/"manifest.json").write_text(json.dumps(manifest))
        self.assertFalse(safe_move_bytes(self.original,candidate,spec,self.parts))

    def test_unrelated_stale_count_still_disqualifies_fast_path(self):
        old = self.original.replace(b"HABER (2)", b"HABER (73)")
        new = self.candidate.replace(b"HABER (2)", b"HABER (73)")
        self.assertNotEqual(new, self.candidate)
        spec = {**self.spec, "base_sha256": checksum(old), "result_sha256": checksum(new)}
        self.assertFalse(safe_move_bytes(old, new, spec, self.parts))

    def test_existing_reorder_uses_same_verified_parts_and_rejects_tampering(self):
        candidate, _, report = operate(self.original, {
            "action": "reorder", "source": "HABER", "channels": [{"position": 2}],
            "position": 1, "expected_sha256": checksum(self.original)})
        # The exact reorder validator must preserve every record.
        payloads, manifest = parts_for(candidate, checksum(self.original))
        for p in self.parts.glob("*.m3u"):
            p.unlink()
        for name, data in payloads.items():
            (self.parts / name).write_bytes(data)
        (self.parts / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        spec = {"base_sha256": checksum(self.original), "result_sha256": checksum(candidate),
                "operation": "reorder", "request": "OWNER_DIRECT_COMMAND: exact reorder",
                "channels": report["selected"]}
        self.assertTrue(safe_existing_command_bytes(self.original, candidate, spec, self.parts))
        self.assertFalse(safe_existing_command_bytes(self.original, candidate,
            {**spec, "request": "not owner"}, self.parts))
        changed = candidate.replace(b"https://sample.test/1", b"https://sample.test/invalid")
        self.assertFalse(safe_existing_command_bytes(self.original, changed,
            {**spec, "result_sha256": checksum(changed)}, self.parts))
        self.assertFalse(safe_existing_command_bytes(self.original, candidate,
            {**spec, "operation": "remove"}, self.parts))

    def test_denies_missing_record_or_modified_url(self):
        lost = self.candidate.replace(
            b"https://sample.test/3", b"https://sample.test/missing", 1)
        self.assertFalse(safe_move_bytes(
            self.original, lost, {**self.spec, "result_sha256": checksum(lost)}, self.parts))
        changed = self.candidate.replace(b"https://sample.test/4", b"https://sample.test/5")
        self.assertFalse(safe_move_bytes(
            self.original, changed, {**self.spec, "result_sha256": checksum(changed)}, self.parts))

    def test_denies_missing_or_stale_manifest_and_false_authorization(self):
        self.assertFalse(safe_move_bytes(
            self.original, self.candidate,
            {**self.spec, "channels": ["Only One"]}, self.parts))
        self.assertFalse(safe_move_bytes(
            self.original, self.candidate,
            {**self.spec, "operation": "copy"}, self.parts))
        (self.parts / "manifest.json").unlink()
        with self.assertRaises(OSError):
            safe_move_bytes(self.original, self.candidate, self.spec, self.parts)

    def test_owner_only_allowed_files(self):
        base = "a" * 40
        allowed = (PLAYLIST + "\0v2/ibo_authorized_change.json\0"
                   "v2/playlists/parts/manifest.json\0"
                   "v2/playlists/parts/0000.m3u\0").encode()
        def git(args, **_kwargs):
            if args[1] == "diff":
                return allowed
            if args[1] == "show":
                return self.original
            raise AssertionError(args)
        with patch("fast_channel_move_scope.subprocess.check_output", side_effect=git):
            self.assertTrue(eligible_pr(base, "Madsc55/MADSC55-TV-V2",
                "Madsc55/MADSC55-TV-V2", "Madsc55", "command/ibo-checked", self.root))
            self.assertFalse(eligible_pr(base, "Madsc55/MADSC55-TV-V2",
                "Madsc55/MADSC55-TV-V2", "Untrusted", "command/ibo-checked", self.root))
            self.assertFalse(eligible_pr(base, "Madsc55/MADSC55-TV-V2",
                "fork/MADSC55-TV-V2", "Madsc55", "command/ibo-checked", self.root))
            self.assertFalse(eligible_pr(base, "Madsc55/MADSC55-TV-V2",
                "Madsc55/MADSC55-TV-V2", "Madsc55", "fix/workflow", self.root))

    def test_code_or_workflow_changes_must_run_full_suite(self):
        base = "a" * 40
        paths = (PLAYLIST + "\0v2/ibo_authorized_change.json\0"
                 "v2/playlists/parts/manifest.json\0"
                 ".github/workflows/v2-main-production-safety-gate.yml\0").encode()
        with patch("fast_channel_move_scope.subprocess.check_output", return_value=paths):
            self.assertFalse(eligible_pr(base, "Madsc55/MADSC55-TV-V2",
                "Madsc55/MADSC55-TV-V2", "Madsc55", "command/ibo-owner", self.root))


if __name__ == "__main__":
    unittest.main()
