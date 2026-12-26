#!/usr/bin/env python3
"""Grouped no-network tests for GitHub main safety lock."""
import unittest
import tempfile
from pathlib import Path
from main_actions_security_gate import audit, audit_one,GATE,WRITER_SUSPENDED,preserves_record_multiplicity,safe_favorite_copy,safe_category_reorder,safe_channel_move

def fixture(events="  workflow_dispatch:\n", perms="  contents: read\n",
            job="    runs-on: ubuntu-latest\n    steps:\n      - run: echo safe\n"):
    return "name: test\non:\n"+events+"permissions:\n"+perms+"jobs:\n  verify:\n"+job

class MainActionsGateTests(unittest.TestCase):
    def test_exact_chat_quarantine_release_is_owner_only_and_hash_scoped(self):
        import json
        import hashlib
        from v2.owner_exact_quarantine_release import KEY, PLAY, AUTH, PARTS, is_owner_chat_pr, verify_release_files, release_for
        command={"action":"move","source":"FAVORİLER","target":"ÇALIŞMAYANLAR","range":{"start":2,"end":3},
                 "expected_git_blob_sha":"a"*40,"expected_sha256":"b"*64,
                 "request":"OWNER_DIRECT_COMMAND: exact two favorites to quarantine","owner_override":True}
        row={"status":"AUTHORIZED_ONCE","command":command,"names":["24 TV 1 1080P FHD","24 TV 3 720P HD"],
             "source_counts":[128,126],"target_counts":[139,141],"total_records":18058,
             "user_reported_not_working":True,"independent_three_day_failure_claimed":False,"result_sha256":hashlib.sha256(PLAY.encode()).hexdigest()}
        repo={"full_name":"Madsc55/MADSC55-TV-V2"}
        event={"repository":repo,"pull_request":{"user":{"login":"Madsc55"},"author_association":"OWNER",
               "base":{"ref":"main","repo":repo},"head":{"ref":"owner/ibo-chat-123","repo":repo}}}
        env={"GITHUB_EVENT_NAME":"pull_request","GITHUB_ACTOR":"Madsc55","GITHUB_TRIGGERING_ACTOR":"Madsc55"}
        self.assertTrue(is_owner_chat_pr(event,env))
        self.assertFalse(is_owner_chat_pr(event,dict(env,GITHUB_ACTOR="other")))
        self.assertFalse(is_owner_chat_pr(event,dict(env,GITHUB_TRIGGERING_ACTOR="other")))
        self.assertFalse(is_owner_chat_pr({"repository":repo,"pull_request":dict(event["pull_request"],author_association="CONTRIBUTOR")},env))
        self.assertIsNone(release_for({KEY:row},dict(command,target="YABANCI ARŞİVİ")))
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            files={PLAY,AUTH,PARTS+"/manifest.json",PARTS+"/0000.m3u",PARTS+"/0014.m3u"}
            receipt=dict(command=command,owner_override=True,operation="move",channels=row["names"],
                         base_sha256=command["expected_sha256"],result_sha256=row["result_sha256"])
            row["changed_file_sha256"]={}
            for name in files:
                path=root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                value=json.dumps(receipt).encode() if name==AUTH else name.encode()
                path.write_bytes(value)
                row["changed_file_sha256"][name]=hashlib.sha256(value).hexdigest()
            self.assertTrue(verify_release_files(root,list(files),{KEY:row}))
            self.assertFalse(verify_release_files(root,[*files,"v2/tasks/state.json"],{KEY:row}))
            self.assertFalse(verify_release_files(root,list(files),{}))
            (root/(PARTS+"/0000.m3u")).write_bytes(b"tampered")
            self.assertFalse(verify_release_files(root,list(files),{KEY:row}))

    def test_gitlab_manual_fixture_inputs_remain_owner_only(self):
        source = (Path(__file__).resolve().parents[1] / ".github/workflows/gitlab-manual-source-acceptance.yml").read_text()
        filename = "gitlab-manual-source-acceptance.yml"
        self.assertEqual(audit_one(filename, source), [])
        self.assertIn("github.triggering_actor == 'Madsc55'", source)
        self.assertIn('--public-fixture-id="$PUBLIC_FIXTURE_ID"', source)
        self.assertIn('--fixture-sha256="$FIXTURE_SHA256"', source)
        for modified in (source.replace(" && github.actor == 'Madsc55'", ""),
                         source.replace("contents: read", "contents: write"),
                         source.replace('"$PUBLIC_FIXTURE_ID"', '"'+chr(36)+'{{ inputs.public_fixture_id }}"'),
                         source.replace("  workflow_dispatch:", "  push:\\n  workflow_dispatch:")):
            self.assertIn("GITLAB_MANUAL_DIAGNOSTIC_SCOPE_CHANGED", audit_one(filename, modified))

    def test_national_combined_copy_sort_preserves_other_records(self):
        from main_actions_security_gate import safe_national_copy
        from channel_command_engine import operate
        from playlist_parts_manager import split_records, checksum
        from test_channel_command_engine import SAMPLE
        raw = SAMPLE.replace(b'#EXTM3U\n', '#EXTM3U\n#EXTINF:-1 group-title="ULUSAL-HEPSİ (1)",Z Existing\nhttps://sample.test/national\n'.encode())
        request = "OWNER_DIRECT_COMMAND: copy and sort"
        out, _, _ = operate(raw,dict(action="copy",source="HABER",target="ULUSAL-HEPSİ",channels=["News B","News A"],sort_after=True,request=request,expected_sha256=checksum(raw)))
        old, new = split_records(raw)[1], split_records(out)[1]
        spec = dict(request=request,channels=["News B","News A"])
        self.assertTrue(safe_national_copy(old,new,spec))
        self.assertFalse(safe_national_copy(old,new[:-1],spec))
        self.assertFalse(safe_national_copy(old,new,dict(spec,channels=["Wrong","News A"])))

    def test_national_copy_gate_exact_active_append(self):
        from main_actions_security_gate import safe_national_copy
        from channel_command_engine import operate
        from playlist_parts_manager import split_records, checksum
        from test_channel_command_engine import SAMPLE
        raw = SAMPLE.replace(b'#EXTM3U\n', '#EXTM3U\n#EXTINF:-1 group-title="ULUSAL-HEPSİ (1)",Existing\nhttps://sample.test/national\n'.encode())
        out, _, _ = operate(raw,dict(action="copy",source="HABER",target="ULUSAL-HEPSİ",channels=["News A"],expected_sha256=checksum(raw)))
        old, new = split_records(raw)[1], split_records(out)[1]
        spec = dict(request="OWNER_DIRECT_COMMAND: copy News A",channels=["News A"])
        self.assertTrue(safe_national_copy(old,new,spec))
        self.assertFalse(safe_national_copy(old,new[:-1],spec))
        self.assertFalse(safe_national_copy(old,new,dict(spec,channels=["Wrong"])))

    def test_bein_iz_exact_archive_consolidation(self):
        from main_actions_security_gate import safe_exact_bein_iz_archive_copy_removal
        def row(group, name="BEIN IZ HD TR", url="selected"):
            return f'#EXTINF:-1 group-title="{group}",{name}\nhttps://example.invalid/{url}\n'.encode()
        retain = row("TÜRK ARŞİVİ (1)")
        variant = row("BELGESEL (2)", url="alternate")
        other = row("YEDEKLER (2)", name="Other")
        foreign = row("YABANCI ARŞİVİ (1)", url="different")
        old = [row("BELGESEL (2)"), variant, row("YEDEKLER (2)"), other, retain, foreign]
        result = [variant.replace(b"(2)", b"(1)"), other.replace(b"(2)", b"(1)"), retain, foreign]
        self.assertTrue(safe_exact_bein_iz_archive_copy_removal(old, result))
        self.assertFalse(safe_exact_bein_iz_archive_copy_removal(old, result[:-1]))
        self.assertFalse(safe_exact_bein_iz_archive_copy_removal(old, result[:2] + [foreign, foreign]))
        self.assertFalse(safe_exact_bein_iz_archive_copy_removal(old, result[:1] + [other] + result[2:]))
        self.assertFalse(safe_exact_bein_iz_archive_copy_removal(old, [result[1], result[0]] + result[2:]))
        self.assertFalse(safe_exact_bein_iz_archive_copy_removal(old[:2] + [row("YEDEKLER (2)", url="alternate")] + old[3:], result))

    def test_exact_cgtn_duplicate_removal_preserves_foreign_copy_and_all_other_records(self):
        from main_actions_security_gate import safe_exact_cgtn_archive_copy_removal
        def row(group, name, url):
            return f'#EXTINF:-1 group-title="{group}",{name}\nhttps://example.invalid/{url}\n'.encode()
        group = "TÜRK ARŞİVİ (31)"
        others = [row(group, f"Channel {i}", i) for i in range(29)]
        cgtn = row(group, "CGTN DOCUMENTARY 576P SD", "cgtn")
        foreign = row("YABANCI ARŞİVİ (1)", "CGTN DOCUMENTARY 576P SD", "cgtn")
        old = others + [cgtn, cgtn, foreign]
        new = [r.replace(b"(31)", b"(29)") for r in others] + [foreign]
        self.assertTrue(safe_exact_cgtn_archive_copy_removal(old, new))
        self.assertFalse(safe_exact_cgtn_archive_copy_removal(old, new[:-1]))
        self.assertFalse(safe_exact_cgtn_archive_copy_removal(old, new[:-1] + [foreign.replace(b"/cgtn", b"/changed")]))
        self.assertFalse(safe_exact_cgtn_archive_copy_removal(old[:-1] + [foreign.replace(b"/cgtn", b"/changed")], new))
        self.assertFalse(safe_exact_cgtn_archive_copy_removal(old, [new[1], new[0]] + new[2:]))

    def test_exact_kanal7_name_can_only_change_its_display_suffix(self):
        from main_actions_security_gate import safe_exact_kanal7_turknet_name
        other = b'#EXTINF:-1 group-title="HABER (1)",Other\nhttps://example.invalid/other\n'
        old = '#EXTINF:-1 tvg-name="Kanal 7" group-title="YEDEKLER (1)",09.KANAL 7 TÜRKNET\nhttps://example.invalid/stream\n'.encode()
        new = old.replace(",09.KANAL 7 TÜRKNET".encode(), b",KANAL 7")
        self.assertTrue(safe_exact_kanal7_turknet_name([other, old], [other, new]))
        for candidate in ([new, other], [other, new.replace(b"/stream", b"/changed")],
                          [other, new.replace(b'tvg-name="Kanal 7"', b'tvg-name="KANAL 7"')],
                          [other, new.replace(b",KANAL 7", b",KANAL 7 720P")],
                          [other.replace(b",Other", b",Renamed"), new]):
            self.assertFalse(safe_exact_kanal7_turknet_name([other, old], candidate))
        self.assertFalse(safe_exact_kanal7_turknet_name([old.replace(b"YEDEKLER", b"HABER")],
                                                     [new.replace(b"YEDEKLER", b"HABER")]))

    def test_exact_kanal7_logo_preserves_every_other_byte(self):
        from main_actions_security_gate import safe_exact_kanal7_turknet_logo

        old = '#EXTINF:-1 group-title="ULUSAL",09.KANAL 7 TÜRKNET\nhttps://example.invalid/stream\n'.encode()
        logo = b' tvg-logo="https://raw.githubusercontent.com/tv-logo/tv-logos/main/countries/turkey/kanal-7-tr.png"'
        new = old.replace(b",09.", logo + b",09.")
        other = b'#EXTINF:-1,Other\nhttps://example.invalid/other\n'
        self.assertTrue(safe_exact_kanal7_turknet_logo([old, other], [new, other]))
        self.assertFalse(safe_exact_kanal7_turknet_logo([old, other], [other, new]))
        self.assertFalse(safe_exact_kanal7_turknet_logo([old], [new.replace(b"/stream", b"/changed")]))
        self.assertFalse(safe_exact_kanal7_turknet_logo([old], [new.replace(b"kanal-7-tr.png", b"alternate.png")]))
        self.assertFalse(safe_exact_kanal7_turknet_logo([old], [new.replace(b"09.", b"10.")]))

    def test_production_gate_uses_dynamic_owner_archive_counts(self):
        from main_actions_security_gate import ROOT, GATE
        workflow = (ROOT / ".github/workflows" / GATE).read_text(encoding="utf-8")
        section = workflow.split("def approved_parts_playlist():", 1)[1].split(
            "          applied = ", 1)[0]
        self.assertIn('len(records) != spec.get("total_records")', section)
        self.assertIn('archive_count = counts["ANA ARŞİV"]', section)
        self.assertIn('groups[end_of_backups + 1:end_of_backups + 1 + archive_count]', section)
        self.assertNotIn('Counter(groups)["YEDEKLER"] != 1107', section)
        self.assertNotIn('Counter(groups)["ANA ARŞİV"] != 15703', section)
        self.assertIn('entry["sha256"]', section)
        self.assertIn('entry["records"]', section)

    def test_parts_builder_never_pushes_to_protected_main(self):
        from main_actions_security_gate import ROOT, PARTS_BUILD
        source = (ROOT / ".github/workflows" / PARTS_BUILD).read_text(encoding="utf-8")
        self.assertEqual(audit_one(PARTS_BUILD, source), [])
        unsafe = source.replace('git push origin "HEAD:refs/heads/$branch"',
                                "git push origin HEAD:main")
        self.assertIn("PARTS_BUILD_VALIDATION_OR_WRITE_SCOPE_CHANGED",
                      audit_one(PARTS_BUILD, unsafe))
        untrusted = source.replace("    branches: [main, 'command/ibo-*']", "    branches: [main, unsafe]")
        self.assertIn("PARTS_BUILD_UNAPPROVED_TRIGGER",
                      audit_one(PARTS_BUILD, untrusted))

    def test_trusted_base_hold_blocks_protected_pr_data(self):
        from main_actions_security_gate import setup_protected_diff
        state={"owner_scope_20261222":{"setup_only":True,"release_requires_new_owner_order":True},
               "owner_nine_step_plan_20261223":{"physical_channel_writes_enabled":False}}
        for path in ("MADSC55_TV_IBO_CALISANLAR_TEST.m3u8","YEDEKLER_PLAYLISTESI.m3u8","v2/playlists/parts/manifest.json","v2/archives/file.enc"):
            self.assertTrue(setup_protected_diff(state,[path]))
        self.assertFalse(setup_protected_diff(state,["v2/package6_setup_security.py","v2/tasks/state.json"]))

    def test_old_paket_b_push_audit_is_held(self):
        from main_actions_security_gate import ROOT
        name="paket-b-audit-bridge.yml"
        source=(ROOT/".github/workflows"/name).read_text()
        self.assertEqual(audit_one(name,source),[])
        self.assertIn("false && github.repository",source)
        self.assertIn('require_setup_release("media",root=ROOT)',source)
        self.assertTrue(audit_one(name,source.replace("false && github.repository","github.repository",1)))

    def test_parts_builder_setup_hold_cannot_be_removed(self):
        from main_actions_security_gate import ROOT, PARTS_BUILD
        source=(ROOT/".github/workflows"/PARTS_BUILD).read_text()
        self.assertEqual(audit_one(PARTS_BUILD,source),[])
        for marker in ('false && github.ref','false && startsWith'):
            self.assertTrue(audit_one(PARTS_BUILD,source.replace(marker,marker.replace("false && ","",1),1)))

    def test_owner_aliases_are_allowed_on_command_branch(self):
        from main_actions_security_gate import ROOT, PARTS_BUILD, audit_one
        source = (ROOT / ".github/workflows" / PARTS_BUILD).read_text(encoding="utf-8")
        self.assertIn('"recount", "add", "restore"', source)
        self.assertEqual(audit_one(PARTS_BUILD, source), [])
        self.assertIn("PARTS_BUILD_COMMAND_BRANCH_VALIDATION_CHANGED",
                      audit_one(PARTS_BUILD, source.replace('"recount", "add", "restore"', '"recount"')))

    def test_single_pr_command_branch_requires_owner_and_sha_preflight(self):
        from main_actions_security_gate import ROOT, PARTS_BUILD
        source = (ROOT / ".github/workflows" / PARTS_BUILD).read_text(encoding="utf-8")
        self.assertEqual(audit_one(PARTS_BUILD, source), [])
        changed_owner = source.replace("github.actor == 'Madsc55'", "github.actor != 'Madsc55'")
        self.assertIn("PARTS_BUILD_COMMAND_BRANCH_GUARD_CHANGED",
                      audit_one(PARTS_BUILD, changed_owner))
        bypass = source.replace("git diff --name-status origin/main...HEAD",
                                "git diff --name-status HEAD")
        self.assertIn("PARTS_BUILD_COMMAND_BRANCH_VALIDATION_CHANGED",
                      audit_one(PARTS_BUILD, bypass))

    def test_favorites_copy_preserves_originals_and_rejects_unknown_urls(self):
        source = b'#EXTINF:-1 group-title="YEDEKLER (3)",TRT 1\nhttps://example.test/1\n'
        favorite = b'#EXTINF:-1 group-title="FAVOR\xc4\xb0LER 1 (1)",TRT 1\nhttps://example.test/1\n'
        self.assertTrue(safe_favorite_copy([source], [source, favorite]))
        forged = favorite.replace(b"https://example.test/1", b"https://bad.test/forged")
        self.assertFalse(safe_favorite_copy([source], [source, forged]))
        self.assertFalse(safe_favorite_copy([source], [favorite]))

    def test_owner_category_move_preserves_every_original_channel(self):
        from_source = b'#EXTINF:-1 group-title="YEDEKLER (2)",A\\nhttps://example.test/a\\n'
        moved = from_source.replace(b"YEDEKLER (2)", b"ANA ARSIV (1)")
        self.assertTrue(safe_channel_move([from_source], [moved]))
        self.assertFalse(safe_channel_move([from_source], []))
        self.assertFalse(safe_channel_move([from_source], [moved.replace(b"/a", b"/b")]))

    def test_backup_display_cleanup_is_strictly_name_only(self):
        from main_actions_security_gate import safe_backup_display_rename
        old = '#EXTINF:-1 group-title="🗂️ YEDEKLER (2)",Sözlü TV (1080p) [TEST]\nhttps://sample.test/tv\n'.encode()
        new = '#EXTINF:-1 group-title="🗂️ YEDEKLER (2)",SÖZLÜ TV 1080P\nhttps://sample.test/tv\n'.encode()
        self.assertTrue(safe_backup_display_rename([old], [new]))
        self.assertFalse(safe_backup_display_rename([old], [new.replace(b"/tv", b"/other")]))
        self.assertFalse(safe_backup_display_rename([old], [new.replace(b"1080P", b"1080P FHD")]))
        self.assertFalse(safe_backup_display_rename([old], [old]))

    def test_category_reorder_counts_are_not_deleted(self):
        one = b'#EXTINF:-1 group-title="HABER (3)",A\nhttps://example.test/a\n'
        two = b'#EXTINF:-1 group-title="HABER (3)",B\nhttps://example.test/b\n'
        one2 = one.replace(b"(3)", b"(2)")
        two2 = two.replace(b"(3)", b"(2)")
        self.assertTrue(safe_category_reorder([one, two], [two2, one2]))
        self.assertFalse(safe_category_reorder([one, two], [two2]))

    def test_connector_only_publication(self):
        from main_actions_security_gate import ROOT, OFFLINE_CI
        source=(ROOT/".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertEqual(audit_one(OFFLINE_CI,source),[])
        for command in ("gh pr create --base main", "gh pr merge 1", "git push origin HEAD:main"):
            altered=source.replace("      - name: Upload prepared proposal for connector review",
                "      - run: "+command+"\n      - name: Upload prepared proposal for connector review")
            self.assertTrue(audit_one(OFFLINE_CI,altered))
        self.assertIn("CI_PUBLISHER_FORBIDDEN",audit_one(OFFLINE_CI,
            source.replace("name: Offline CI", "name: Offline CI\n# V2_PLAYLIST_PUBLISH_TOKEN", 1)))

    def test_stage2_publisher_retired(self):
        from main_actions_security_gate import ROOT, OFFLINE_CI
        source=(ROOT/".github/workflows/ci.yml").read_text(encoding="utf-8")
        for job in ("foreign-archive-plan", "foreign-archive-audit", "foreign-archive-wave-review",
                    "stage2-owner-publication", "stage2-pinned-wave-materialization",
                    "encrypted-foreign-audit", "encrypted-archive-materialization"):
            self.assertNotIn("\n  "+job+":",source)
        self.assertNotIn("schedule:",source)
        self.assertEqual(audit_one(OFFLINE_CI,source),[])

    def test_manual_readonly_allowed(self):
        self.assertEqual(audit_one("v2-world-discovery.yml",fixture()),[])
    def test_world_discovery_uses_locked_signed_ffmpeg_fallback(self):
        from main_actions_security_gate import ROOT
        source=(ROOT/".github/workflows/v2-world-discovery.yml").read_text(encoding="utf-8")
        self.assertEqual(audit_one("v2-world-discovery.yml",source),[])
        self.assertIn("APT::Update::Error-Mode=any update",source)
        self.assertNotIn("FFmpeg-Builds/FFmpeg-Builds/releases",source)
        changed=source.replace("apt-get -o Acquire::Retries=2","apt-get --allow-unauthenticated -o Acquire::Retries=2")
        self.assertIn("OWNER_DISCOVERY_PROPOSAL_SCOPE_CHANGED",
                      audit_one("v2-world-discovery.yml",changed))
    def test_685_manual_publisher_is_scoped(self):
        from main_actions_security_gate import ROOT
        source=(ROOT/".github/workflows/run_move_685.yml").read_text(encoding="utf-8")
        self.assertEqual(audit_one("run_move_685.yml",source),[])
        self.assertIn("685_UNAPPROVED_TRIGGER",
                      audit_one("run_move_685.yml",source.replace(
                          "\npermissions:", "\n  push:\n    branches: [main]\npermissions:")))
        self.assertIn("685_WRONG_PERMISSIONS",
                      audit_one("run_move_685.yml",source.replace(
                          "  contents: write", "  contents: read")))
    def test_historical_branch_writers_require_explicit_owner_on_main(self):
        from main_actions_security_gate import ROOT
        for file,error in (
            ("ibo-authorized-500.yml","ONE_TIME_OWNER_CONFIRMATION_REQUIRED"),
            ("run_move_685.yml","685_OWNER_CONFIRMATION_REQUIRED")):
            source=(ROOT/".github/workflows"/file).read_text(encoding="utf-8")
            self.assertEqual(audit_one(file,source),[])
            for bad in (
                source.replace("github.actor == 'Madsc55' && ",""),
                source.replace("github.triggering_actor == 'Madsc55' && ",""),
                source.replace("github.ref_name == 'main'","github.ref_name != 'main'"),
                source.replace("github.run_attempt == 1","github.run_attempt >= 1"),
                source.replace("required: true","required: false"),
                source.replace("required: true","required: true\n        default: OWNER_REVIEW_LEGACY_IBO_IMPORT"),
                source.replace("inputs.confirmation ==","inputs.confirmation !=")):
                with self.subTest(file=file):
                    self.assertIn(error,audit_one(file,bad))

    def test_historical_branch_writers_cannot_expand_to_direct_publication(self):
        from main_actions_security_gate import ROOT
        for file in ("ibo-authorized-500.yml","run_move_685.yml"):
            source=(ROOT/".github/workflows"/file).read_text(encoding="utf-8")
            for command in ("gh pr merge 1", "git push origin HEAD:main"):
                with self.subTest(file=file,command=command):
                    self.assertTrue(audit_one(file,source+"          "+command+"\n"))

    def test_cron_rejected(self):
        text=fixture("  workflow_dispatch:\n  schedule:\n    - cron: '0 2 * * *'\n")
        self.assertIn("UNAPPROVED_TRIGGER",audit_one("v2-world-discovery.yml",text))
    def test_push_rejected(self):
        text=fixture("  workflow_dispatch:\n  push:\n    branches: [main]\n")
        self.assertIn("UNAPPROVED_TRIGGER",audit_one("v2-world-discovery.yml",text))
    def test_contents_write_rejected(self):
        self.assertIn("WORKFLOW_HAS_WRITE_PERMISSION",
                      audit_one("v2-world-discovery.yml",fixture(perms="  contents: write\n")))
    def test_job_write_rejected(self):
        job="    runs-on: ubuntu-latest\n    permissions:\n      contents: write\n    steps:\n      - run: echo safe\n"
        self.assertIn("JOB_HAS_WRITE_PERMISSION",audit_one("v2-world-discovery.yml",fixture(job=job)))
    def test_persisted_checkout_rejected(self):
        job="    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: true\n"
        self.assertIn("PERSISTED_CHECKOUT_WRITE_CREDENTIALS",
                      audit_one("v2-world-discovery.yml",fixture(job=job)))
    def test_manual_git_push_rejected(self):
        job="    runs-on: ubuntu-latest\n    steps:\n      - run: git push origin HEAD:main\n"
        self.assertIn("GIT_MUTATION_COMMAND",audit_one("v2-world-discovery.yml",fixture(job=job)))
    def test_old_writer_still_requires_suspension(self):
        self.assertIn("ORIGINAL_PRODUCTION_WRITER_REENABLED",
                      audit_one(sorted(WRITER_SUSPENDED)[0],fixture()))
    def test_main_gate_rejects_wrong_push_scope(self):
        text=fixture("  workflow_dispatch:\n  push:\n    branches: [main]\n  pull_request:\n    branches: [main]\n")
        self.assertIn("MAIN_GATE_WRONG_PUSH_BRANCHES",audit_one(GATE,text))
    def test_playlist_record_multiplicity_guard(self):
        original = [b"duplicate", b"duplicate", b"single"]
        self.assertFalse(preserves_record_multiplicity(original, [b"duplicate", b"single"]))
        self.assertTrue(preserves_record_multiplicity(original, original))
        self.assertTrue(preserves_record_multiplicity(original, original + [b"new"]))
    def test_symlinked_workflow_rejected_before_parsing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / '.github' / 'workflows'
            folder.mkdir(parents=True)
            target = root / 'safe.yml'
            target.write_text(fixture(), encoding='utf-8')
            (folder / 'v2-world-discovery.yml').symlink_to(target)
            report = audit(root)
            self.assertEqual(report['errors']['v2-world-discovery.yml'],
                             ['SYMLINK_WORKFLOW_FORBIDDEN'])

    def test_invalid_yaml_rejected(self):
        self.assertIn("UNPARSEABLE_YAML",audit_one("v2-world-discovery.yml","on: [bad"))
    def test_autonomous_workflow_requires_security_hold(self):
        held = fixture(job="    if: ${{ false }}\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo held\n").replace("  verify:\n", "  acceptance:\n")
        self.assertEqual(audit_one("full_autonomous_pipeline.yml", held), [])
        enabled = held.replace("    if: ${{ false }}", "    if: ${{ true }}")
        self.assertIn("AUTONOMOUS_PIPELINE_SECURITY_HOLD_REQUIRED",
                      audit_one("full_autonomous_pipeline.yml", enabled))
        writer = held.replace("  contents: read", "  contents: write")
        self.assertIn("WORKFLOW_HAS_WRITE_PERMISSION",
                      audit_one("full_autonomous_pipeline.yml", writer))

    def test_owner_clear_discovery_exact_workflow(self):
        from main_actions_security_gate import ROOT
        source=(ROOT/".github/workflows/full_autonomous_pipeline.yml").read_text(encoding="utf-8")
        self.assertEqual(audit_one("full_autonomous_pipeline.yml",source),[])
        for changed in (source.replace("github.actor == 'Madsc55'","true"),
                        source.replace("v2.owner_turkic_live","v2.full_autonomous_pipeline"),
                        source.replace("contents: read","contents: write")):
            self.assertNotEqual(changed,source)
            self.assertIn("AUTONOMOUS_PIPELINE_SECURITY_HOLD_REQUIRED",audit_one("full_autonomous_pipeline.yml",changed))

    def test_685_retry_requires_explicit_security_hold(self):
        held = """name: YEDEKLER uncertain AV retry (SECURITY HOLD)
on:
  workflow_dispatch:
permissions:
  contents: read
  actions: read
jobs:
  retry:
    if: ${{ false }}
    runs-on: ubuntu-latest
    steps:
      - run: echo paused
"""
        self.assertEqual(audit_one("v2-yedekler-av-audit.yml", held), [])
        without_hold = held.replace("    if: ${{ false }}\n", "")
        self.assertIn("UNSAFE_685_LIVE_RETRY_NOT_SUSPENDED",
                      audit_one("v2-yedekler-av-audit.yml", without_hold))
        enabled = held.replace("    if: ${{ false }}", "    if: ${{ true }}")
        self.assertIn("UNSAFE_685_LIVE_RETRY_NOT_SUSPENDED",
                      audit_one("v2-yedekler-av-audit.yml", enabled))
        extra_job = held + """  hidden_network:
    runs-on: ubuntu-latest
    steps:
      - run: echo unsupported
"""
        self.assertIn("UNSAFE_685_LIVE_RETRY_NOT_SUSPENDED",
                      audit_one("v2-yedekler-av-audit.yml", extra_job))
        scheduled = held.replace("  workflow_dispatch:\n",
                                 "  workflow_dispatch:\n  schedule:\n    - cron: '0 2 * * *'\n")
        self.assertIn("UNAPPROVED_TRIGGER",
                      audit_one("v2-yedekler-av-audit.yml", scheduled))

    def test_yedekler_result_reconcile_is_manual_read_only(self):
        source = """name: YEDEKLER existing result reconciliation
on:
  workflow_dispatch:
permissions:
  contents: read
  actions: read
jobs:
  reconcile:
    runs-on: ubuntu-latest
    steps:
      - run: echo preview-only
"""
        self.assertEqual(audit_one("v2-yedekler-result-reconcile.yml", source), [])
        scheduled = """name: YEDEKLER existing result reconciliation
on:
  workflow_dispatch:
  schedule:
    - cron: '0 2 * * *'
permissions:
  contents: read
  actions: read
jobs:
  reconcile:
    runs-on: ubuntu-latest
    steps:
      - run: echo preview-only
"""
        self.assertIn("UNAPPROVED_TRIGGER",
                      audit_one("v2-yedekler-result-reconcile.yml", scheduled))


class SingleAnaRemovalTest(unittest.TestCase):
    def test_exact_removal_only(self):
        import hashlib
        from main_actions_security_gate import safe_single_ana_removal
        prefix = '#EXTINF:-1 group-title="ANA ARŞİV (3)",'
        a = (prefix + 'A\nhttps://example.invalid/a\n').encode()
        b = (prefix + 'GEM Sport\nhttps://example.invalid/b\n').encode()
        c = (prefix + 'C\nhttps://example.invalid/c\n').encode()
        original = [a, b, c]
        digest = hashlib.sha256(b).hexdigest()
        after = [x.replace(b"(3)", b"(2)") for x in (a, c)]
        self.assertTrue(safe_single_ana_removal(original, after, digest))
        self.assertFalse(safe_single_ana_removal(original, list(reversed(after)), digest))
        self.assertFalse(safe_single_ana_removal(original, after[:1], digest))
        self.assertFalse(safe_single_ana_removal(original, [after[0], after[1].replace(b"/c", b"/x")], digest))
        self.assertFalse(safe_single_ana_removal(original, after, hashlib.sha256(a).hexdigest()))



class ExactMcTvPairRemovalTest(unittest.TestCase):
    def test_exact_pair_only(self):
        import hashlib
        from main_actions_security_gate import safe_exact_mc_tv_pair_removal
        prefix = '#EXTINF:-1 group-title="ANA ARŞİV (4)",'
        a, b, c, d = [(prefix + n + '\nhttps://example.invalid/' + str(i) + '\n').encode()
                      for i, n in enumerate(("A", "MC TV", "MC TV (720P)", "D"))]
        original = [a, b, c, d]
        hashes = tuple(hashlib.sha256(x).hexdigest() for x in (b, c))
        after = [x.replace(b"(4)", b"(2)") for x in (a, d)]
        self.assertTrue(safe_exact_mc_tv_pair_removal(original, after, hashes))
        self.assertFalse(safe_exact_mc_tv_pair_removal(original, after[::-1], hashes))
        self.assertFalse(safe_exact_mc_tv_pair_removal(original, after[:1], hashes))
        self.assertFalse(safe_exact_mc_tv_pair_removal(original, [a, c], hashes))
        self.assertFalse(safe_exact_mc_tv_pair_removal(original, after, hashes[::-1]))
        self.assertFalse(safe_exact_mc_tv_pair_removal(original, after, (hashes[0], hashes[0])))


class OwnerPrefixPushTest(unittest.TestCase):
    def test_exact_owner_prefix_suspended(self):
        from main_actions_security_gate import ROOT, audit_one
        source=(ROOT/".github/workflows/owner-turkic-prefix-live.yml").read_text(encoding="utf-8")
        self.assertEqual(audit_one("owner-turkic-prefix-live.yml",source),[])
        for changed in (source.replace("  workflow_dispatch:", "  workflow_dispatch:\n  push:\n    branches: [main]"),
                        source.replace("contents: read","contents: write"),
                        source.replace("${{ false }}","true"),
                        source.replace("  workflow_dispatch:","  schedule:\n    - cron: '0 * * * *'\n  workflow_dispatch:")):
            self.assertNotEqual(source, changed)
            self.assertTrue(audit_one("owner-turkic-prefix-live.yml",changed))


class ProvisionalMetadataAppendTests(unittest.TestCase):
    def test_exact_append_and_exclusions(self):
        import hashlib, json
        from unittest.mock import patch
        from main_actions_security_gate import safe_provisional_metadata_append
        sha = lambda data: hashlib.sha256(data).hexdigest()
        old = b'#EXTINF:-1 group-title="YEDEKLER (1)",Old\nhttps://example.invalid/old\n'
        other = b'#EXTINF:-1 group-title="ANA ARSIV (1)",Archive\nhttps://example.invalid/archive\n'
        extra = b'#EXTINF:-1 group-title="YEDEKLER (2)" x-av-status="UNVERIFIED",New\nhttps://example.invalid/new\n'
        candidate = [old.replace(b"(1)",b"(2)"),extra,other]
        locked = json.dumps({"retry_queue":[{"url_sha256":sha(str(i).encode())} for i in range(685)]}).encode()
        quarantine = json.dumps({"entries":[{"url":"https://example.invalid/blocked/"+str(i)} for i in range(48)]}).encode()
        proof = dict(added=1,deleted=0,live_tests=0,live_accepted=False,published=False,base_sha256="base",result_sha256="result",candidate_evidence=[dict(name="New",origin="TR",provider="github",url_sha256=sha(b"https://example.invalid/new"),record_sha256=sha(extra))])
        spec = dict(base_sha256="base",result_sha256="result",channels=["New"])
        self.assertFalse(safe_provisional_metadata_append([old,other],candidate,proof,locked,quarantine,spec))
        real_sha = hashlib.sha256
        def pinned(data=b""):
            if data == locked:
                from unittest.mock import Mock
                return Mock(hexdigest=lambda:"b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc")
            return real_sha(data)
        with patch("main_actions_security_gate.hashlib.sha256",side_effect=pinned):
            self.assertTrue(safe_provisional_metadata_append([old,other],candidate,proof,locked,quarantine,spec))
            self.assertFalse(safe_provisional_metadata_append([old,other],candidate[::-1],proof,locked,quarantine,spec))
            self.assertFalse(safe_provisional_metadata_append([old,other],candidate[:-1],proof,locked,quarantine,spec))
            bad = json.dumps({"entries":[{"url":"https://example.invalid/new"}]+[{"url":"https://example.invalid/blocked/"+str(i)} for i in range(47)]}).encode()
            self.assertFalse(safe_provisional_metadata_append([old,other],candidate,proof,locked,bad,spec))
            proof["candidate_evidence"][0]["origin"]="US"
            self.assertFalse(safe_provisional_metadata_append([old,other],candidate,proof,locked,quarantine,spec))


class OwnerPinnedPrefixCopyTests(unittest.TestCase):
    def test_copy_only_eligible_unique_records_and_preserve_sources(self):
        import hashlib
        from main_actions_security_gate import build_pinned_prefix_copy
        def rec(group,name,url,attrs=""):
            return ('#EXTINF:-1 group-title="'+group+'"'+attrs+','+name+'\n'+url+'\n').encode()
        old=rec("YEDEKLER (1)","Old","https://example.invalid/old")
        group="YABANCI ARŞİVİ (6)"
        good=rec(group,"TRT 1","https://example.invalid/tv")
        radio=rec(group,"TRT Radyo","https://example.invalid/radio")
        locked=rec(group,"TRT Haber","https://example.invalid/blocked")
        dup=rec(group,"TRT 2","https://example.invalid/old")
        drm=rec(group,"TRT Spor","https://example.invalid/drm",' encrypted="true"')
        same=rec(group,"TRT 1 HD","https://example.invalid/tv")
        prefix=[good,radio,locked,dup,drm,same]
        original=[old]+prefix
        updated,names=build_pinned_prefix_copy(original,prefix,{hashlib.sha256(b"https://example.invalid/blocked").hexdigest()})
        self.assertEqual(names,["TRT 1"])
        self.assertEqual(updated[2:],prefix)
        self.assertEqual(updated[1],good.replace(group.encode(),b"YEDEKLER (2)"))
    def test_metadata_exclusions(self):
        from owner_metadata_filter import excluded_metadata
        self.assertTrue(excluded_metadata({"name":"Radyo 1"}))
        self.assertTrue(excluded_metadata({"name":"A","categories":["radio"]}))
        self.assertTrue(excluded_metadata({"name":"A","drm":True}))
        self.assertFalse(excluded_metadata({"name":"TRT 1","categories":["general"]}))


class ApprovedLogoFillTests(unittest.TestCase):
    def setUp(self):
        import json
        from v2.approved_logo_fill import approved_entries, blank_logo_record
        from v2.playlist_parts_manager import checksum

        self.row = ('#EXTINF:-1 tvg-logo="" group-title="YEDEKLER (2)",Fixture, TV\r\n'
                    'https://example.invalid/fixture\r\n').encode()
        self.other = self.row.replace(b"Fixture, TV", b"Other")
        self.entry = dict(name="Fixture, TV", country="TR", languages=["tr"],
            url_sha256=checksum(b"https://example.invalid/fixture"),
            publisher_page="https://publisher.example/channel",
            logo_url="https://publisher.example/logo.png", logo_sha256="b" * 64,
            evidence="PUBLISHER_CONFIRMED_RECORD_AND_LOGO")
        self.registry = json.dumps({"version": 1, "records": {checksum(self.row): self.entry}}).encode()
        self.entries = approved_entries(self.registry)
        self.result = blank_logo_record(self.row, self.entry)
        self.spec = dict(operation="metadata", request="OWNER_LOGO_FILL: Fixture", channels=["Fixture, TV"])

    def test_only_logo_changes_without_altering_display_name_or_crlf(self):
        from v2.approved_logo_fill import validate_logo_fill

        self.assertEqual(self.result, self.row.replace(b'tvg-logo=""',
                                                       b'tvg-logo="https://publisher.example/logo.png"'))
        self.assertTrue(validate_logo_fill([self.row, self.other], [self.result, self.other],
                                           self.spec, self.entries))

    def test_logo_change_does_not_authorize_order_url_name_or_other_records(self):
        from v2.approved_logo_fill import validate_logo_fill

        for rows in ([self.other, self.result],
                     [self.result.replace(b"/fixture", b"/changed"), self.other],
                     [self.result.replace(b"Fixture, TV", b"Changed"), self.other],
                     [self.result, self.other.replace(b"/fixture", b"/changed")],
                     [self.result]):
            with self.subTest(rows=rows):
                self.assertFalse(validate_logo_fill([self.row, self.other], rows, self.spec, self.entries))
        self.assertFalse(validate_logo_fill([self.row, self.row], [self.result, self.row],
                                           self.spec, self.entries))
        self.assertFalse(validate_logo_fill([self.row], [self.result],
                                           dict(self.spec, channels=["Not selected"]), self.entries))
        self.assertFalse(validate_logo_fill([self.row], [self.result], self.spec, {}))

    def test_logo_is_not_overwritten_and_protected_groups_are_excluded(self):
        from v2.approved_logo_fill import blank_logo_record

        for row in (self.result,
                    self.row.replace(b"YEDEKLER (2)", "YABANCI ARŞİVİ".encode()),
                    self.row.replace(b"YEDEKLER (2)", "ANA ARŞİV".encode()),
                    self.row.replace(b'group-title=', b'group-title="YEDEKLER" group-title=')):
            with self.subTest(row=row), self.assertRaises(ValueError):
                blank_logo_record(row, self.entry)

    def test_absent_logo_is_inserted_without_rewriting_other_fields(self):
        from v2.approved_logo_fill import blank_logo_record

        row = self.row.replace(b' tvg-logo=""', b"")
        self.assertEqual(blank_logo_record(row, self.entry),
                         row.replace(b',Fixture, TV', b' tvg-logo="https://publisher.example/logo.png",Fixture, TV'))

    def test_head_registry_cannot_authorize_itself(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from v2.approved_logo_fill import REGISTRY, trusted_logo_fill

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = root / REGISTRY
            path.parent.mkdir()
            path.write_bytes(self.registry)
            with patch("v2.approved_logo_fill.subprocess.check_output", return_value=self.registry):
                self.assertTrue(trusted_logo_fill(root, [self.row], [self.result], self.spec))
            with patch("v2.approved_logo_fill.subprocess.check_output",
                       return_value=b'{"version":1,"records":{}}'):
                self.assertFalse(trusted_logo_fill(root, [self.row], [self.result], self.spec))

    def test_non_target_and_non_publisher_assets_cannot_enter_registry(self):
        import json
        from v2.approved_logo_fill import approved_entries
        from v2.playlist_parts_manager import checksum

        for changes in ({"country": "DE", "languages": ["en"]},
                        {"country": "TR", "languages": ["en"]},
                        {"logo_url": "https://not-publisher.example/logo.png"},
                        {"logo_url": "https://publisher.example/logo.png?token=private"}):
            doc = {"version":1, "records": {checksum(self.row): dict(self.entry, **changes)}}
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                approved_entries(json.dumps(doc).encode())




class CanonicalBuildRecoveryTests(unittest.TestCase):
    def test_interruption_before_promotion_preserves_source_and_backup_then_retries(self):
        from unittest.mock import patch
        from v2.playlist_parts_manager import _publish_rebuilt_playlist, checksum
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "playlist.m3u8"
            before, after = b"original", b"verified parts result"
            path.write_bytes(before)
            backup = path.with_name("." + path.name + ".before-" + checksum(before) + ".bak")
            with patch("v2.playlist_parts_manager.os.replace", side_effect=OSError("interrupted")):
                with self.assertRaises(OSError):
                    _publish_rebuilt_playlist(path, before, after)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(backup.read_bytes(), before)
            self.assertEqual(list(path.parent.glob(".canonical-build-*")), [])
            _publish_rebuilt_playlist(path, before, after)
            self.assertEqual(path.read_bytes(), after)
            self.assertEqual(backup.read_bytes(), before)

    def test_stale_parts_or_existing_bad_backup_refused(self):
        from unittest.mock import patch
        from v2 import playlist_parts_manager as manager
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "playlist.m3u8"
            before, after = b"original", b"verified result"
            path.write_bytes(before)
            with patch.object(manager, "PLAYLIST", path), patch.object(manager, "verified_parts", return_value=(after, {"source_sha256": "0" * 64})), patch("v2.setup_scope_guard.require_setup_release"):
                with self.assertRaisesRegex(ValueError, "not bound"):
                    manager.build()
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(path.parent.iterdir()), [path])
            backup = path.with_name("." + path.name + ".before-" + manager.checksum(before) + ".bak")
            backup.write_bytes(b"corrupt backup")
            with self.assertRaisesRegex(ValueError, "does not match"):
                manager._publish_rebuilt_playlist(path, before, after)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(backup.read_bytes(), b"corrupt backup")

    def test_current_verified_parts_are_noop_under_hold(self):
        from unittest.mock import patch
        from v2 import playlist_parts_manager as manager
        before = manager.PLAYLIST.read_bytes()
        with patch("v2.setup_scope_guard.require_setup_release") as release:
            self.assertEqual(manager.build(), before)
            release.assert_not_called()
        self.assertEqual(manager.PLAYLIST.read_bytes(), before)


if __name__=="__main__":
    unittest.main()


class Package8OneShotGateTests(unittest.TestCase):
    def test_exact_readonly_workflow_and_drift(self):
        from main_actions_security_gate import ROOT, audit_one
        name = "package8-live-discovery.yml"
        source = (ROOT / ".github/workflows" / name).read_text()
        self.assertEqual(audit_one(name, source), [])
        for changed in (source.replace("contents: read", "contents: write"), source.replace("workflow_dispatch:", "push:"), source.replace("default: false", "default: true"), source.replace("persist-credentials: false", "persist-credentials: true"), source.replace("github.run_attempt == 1", "true")):
            self.assertTrue(audit_one(name, changed))

class Step7ExistingHealthTests(unittest.TestCase):
    def test_step7_workflow_only_exact_manual(self):
        source=(Path(__file__).resolve().parents[1]/".github/workflows/v2-step7-existing-health.yml").read_text()
        self.assertEqual(audit_one("v2-step7-existing-health.yml",source),[])
        for changed in (source.replace("workflow_dispatch:","push:",1),
                        source.replace("contents: read","contents: write",1),
                        source.replace("github.run_attempt == 1","true",1)):
            self.assertTrue(audit_one("v2-step7-existing-health.yml",changed))

    def test_step7_actual_inventory_and_exact_release(self):
        import json, copy
        from v2.step7_existing_health import selection,existing_release,historical_snapshot,SHA,CONFIRM,RELEASE
        from v2.playlist_parts_manager import PLAYLIST,ROOT
        state=json.loads((ROOT/"v2/tasks/state.json").read_text())
        env=dict(GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",
                 GITHUB_TRIGGERING_ACTOR="Madsc55",GITHUB_REF="refs/heads/main",
                 GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_RUN_ATTEMPT="1",
                 STEP7_CONFIRM=CONFIRM,STEP7_PLAYLIST_SHA=SHA)
        existing_release(state,env)
        for key,value in (("GITHUB_ACTOR","other"),("GITHUB_RUN_ATTEMPT","2"),
                          ("GITHUB_EVENT_NAME","schedule"),("STEP7_PLAYLIST_SHA","0"*64)):
            with self.assertRaises(ValueError):existing_release(state,dict(env,**{key:value}))
        change=copy.deepcopy(state); change[RELEASE]["new_discovery"]=True
        with self.assertRaises(ValueError):existing_release(change,env)
        raw=historical_snapshot(ROOT); _,rows,skips=selection(raw)
        self.assertEqual((len(rows),len({r["url_sha256"] for r in rows})),(1589,1226))
        self.assertEqual(sum(skips.values())+len(rows),18058)
        with self.assertRaises(ValueError):selection(raw+b"\n")

class Step7ExistingQualityTests(unittest.TestCase):
    def test_quality_only_working_receipt_and_release(self):
        import json,copy
        from v2.step7_existing_quality import targets,RECEIPT,CONFIRM
        from v2.step7_existing_health import existing_release,historical_snapshot,SHA,RELEASE
        from v2.playlist_parts_manager import ROOT,PLAYLIST
        raw=historical_snapshot(ROOT);receipt=(ROOT/RECEIPT).read_bytes()
        groups=targets(raw,receipt)
        self.assertEqual((len(groups),sum(map(len,groups.values()))),(415,615))
        with self.assertRaises(ValueError):targets(raw,receipt+b" ")
        state=json.loads((ROOT/"v2/tasks/state.json").read_text())
        env=dict(GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",
                 GITHUB_TRIGGERING_ACTOR="Madsc55",GITHUB_REF="refs/heads/main",
                 GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_RUN_ATTEMPT="1",
                 STEP7_CONFIRM=CONFIRM,STEP7_PLAYLIST_SHA=SHA)
        existing_release(state,env,confirmation=CONFIRM)
        with self.assertRaises(ValueError):existing_release(state,env)
        other=copy.deepcopy(state);del other[RELEASE]["quality_authorization"]
        with self.assertRaises(ValueError):existing_release(other,env,confirmation=CONFIRM)

    def test_quality_multi_segment_collector_and_distinct_sample_guard(self):
        import shutil, subprocess
        from unittest.mock import patch
        from v2.step7_existing_quality import bounded_long_probe, independent_quality_observation
        from v2.yedekler_quality_review import MAX_BYTES
        exe=shutil.which("ffmpeg")
        if not exe:
            self.skipTest("local FFmpeg unavailable")
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)
            subprocess.run([exe,"-nostdin","-hide_banner","-loglevel","error","-f","lavfi","-i","testsrc2=size=128x72:rate=10",
                "-f","lavfi","-i","sine=frequency=600:sample_rate=44100","-t","25","-c:v","mpeg2video","-g","10",
                "-c:a","mp2","-f","hls","-hls_time","5","-hls_list_size","0",
                "-hls_segment_filename",str(out/"seg-%d.ts"),str(out/"list.m3u8")],check=True,timeout=30)
            calls=[]
            def fixture(url,limit,**kw):
                name=url.rsplit("/",1)[-1];calls.append(name)
                return (out/name).read_bytes()[:limit],url
            with patch("v2.yedekler_quality_review.safe_sample",side_effect=fixture),patch(
                "v2.stage2_unified_runner.observe_local",return_value={"measurements":{"height":72}}):
                result=bounded_long_probe("https://example.test/list.m3u8",exe,model=None,labels=[],language_summary=lambda _: {})
            self.assertEqual(len([x for x in calls if x.endswith(".ts")]),5)
            self.assertTrue(result["decoded_video"])
            self.assertTrue(result["decoded_audio"])
            self.assertTrue(result["media_observation"]["sample_quality"]["full_sample"])
            self.assertEqual(result["media_observation"]["quality_sample_eligible"],
                             result["media_observation"]["sample_quality"]["contiguous_timestamps"])
            a=dict(result["media_observation"],quality_sample_eligible=True)
            self.assertFalse(independent_quality_observation({"attempts":[{"media_observation":a},{"media_observation":a}]}))
            self.assertTrue(independent_quality_observation({"attempts":[{"media_observation":a},{"media_observation":dict(a,sample_sha256="b"*64)}]}))

    def test_quality_partial_error_and_ambiguous_program_never_accepted(self):
        from unittest.mock import patch
        from v2.step7_existing_quality import bounded_long_probe, independent_quality_observation
        row=dict(status="MEDIA_20S",video=True,audio=True,video_seconds=20,audio_seconds=20,
                 full_sample=True,contiguous_timestamps=True,quality_flags=[])
        program={"video_pids":[1],"audio_pids":[2]}
        def inspector(url,exe,*,timeout,seconds,language_probe):
            return [dict(row,language_review=language_probe(b"fixture","mpegts"))]
        with patch("shared_url_safe_probe.program_table",return_value=[program,program]):
            r=bounded_long_probe("https://example.test/a","ffmpeg",model=None,labels=[],inspector=inspector,language_summary=lambda _: {})
        self.assertEqual(r["status"],"MULTIPROGRAM_REQUIRES_SELECTION")
        self.assertNotIn("decoded_video",r)
        with patch("shared_url_safe_probe.program_table",return_value=[program]),patch(
            "v2.stage2_unified_runner.observe_local",return_value={}):
            def partial(url,exe,**kwargs):
                return [{"status":"FETCH_FAILED","video":False,"audio":False}]+inspector(url,exe,**kwargs)
            r=bounded_long_probe("https://example.test/a","ffmpeg",model=None,labels=[],inspector=partial,language_summary=lambda _: {})
        self.assertFalse(r["media_observation"]["quality_sample_eligible"])
        self.assertTrue(r["media_observation"]["capture_error_observed"])
        self.assertFalse(independent_quality_observation({"attempts":[r,r]}))
