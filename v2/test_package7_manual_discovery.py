import base64
import hashlib
import unittest
from unittest.mock import patch
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.package7_manual_discovery import archive_inputs, require_owner_context
import json

class ManualPackageSevenTests(unittest.TestCase):
    def test_diagnostic_pool_rejects_incomplete_backup_snapshot(self):
        from v2.package7_manual_discovery import diagnostic_candidate_pool
        from v2.playlist_parts_manager import checksum
        raw = b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/a\n"
        with self.assertRaisesRegex(ValueError, "Incomplete exclusion inventory"):
            diagnostic_candidate_pool(raw, raw + b"#EXTINF:-1,Missing address\n", [],
                                      expected_sha256=checksum(raw), approved_sources={})

    def test_owner_only_main(self):
        env = dict(GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_REF="refs/heads/main",
                   GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2", GITHUB_ACTOR="Madsc55",
                   GITHUB_TRIGGERING_ACTOR="Madsc55")
        state = {"owner_system_first_plan_20261208": {
            "channel_search_enabled":True, "section2_enabled":True, "owner_section2_authorized":True, "owner_authorized_package":7, "scheduler_enabled":False}}
        require_owner_context(env,state)
        for flag in ("channel_search_enabled", "section2_enabled"):
            held = {"owner_system_first_plan_20261208": dict(state["owner_system_first_plan_20261208"], **{flag: False})}
            with self.assertRaises(ValueError):
                require_owner_context(env,held)
            missing = {"owner_system_first_plan_20261208": dict(state["owner_system_first_plan_20261208"])}
            del missing["owner_system_first_plan_20261208"][flag]
            with self.assertRaises(ValueError):
                require_owner_context(env,missing)
        for key in env:
            with self.assertRaises(ValueError):
                require_owner_context(dict(env, **{key:"wrong"}),state)

    def test_archive_authentication_required(self):
        secret = "package7-offline-fixture"
        a = encrypt(b'{"schema":1,"entries":{}}',secret)
        b = encrypt(json.dumps({"schema":SCHEMA,"entries":{}}).encode(),secret)
        env = dict(DELETED_BROKEN_ARCHIVE_B64=base64.b64encode(a).decode(),
                   DEDUP_ARCHIVE_B64=base64.b64encode(b).decode(),
                   DELETED_BROKEN_ARCHIVE_SHA256=hashlib.sha256(a).hexdigest(),
                   DEDUP_ARCHIVE_SHA256=hashlib.sha256(b).hexdigest(),
                   V2_ARCHIVE_PASSPHRASE=secret)
        self.assertEqual(archive_inputs(env),(a,b))
        for key in env:
            with self.assertRaises(Exception):
                archive_inputs(dict(env, **{key:""}))
        with self.assertRaises(ValueError):
            archive_inputs(dict(env, DEDUP_ARCHIVE_SHA256="0"*64))


class DiagnosticCandidatePoolTests(unittest.TestCase):
    def test_missing_archives_is_not_admission(self):
        from v2.package7_manual_discovery import diagnostic_candidate_pool
        def row(name,url,attrs=""):
            return '#EXTINF:-1 '+attrs+','+name+'\n'+url+'\n'
        live=("#EXTM3U\n"+row("TRT 1","https://example.invalid/existing")).encode()
        backup=("#EXTM3U\n"+row("TRT 2","https://example.invalid/backup")).encode()
        tr="#EXTM3U\n"+row("TRT 3","https://example.invalid/new")+row("TRT 1","https://example.invalid/existing")+row("TRT 2","https://example.invalid/backup")+row("TRT Radyo","https://example.invalid/radio")
        eu="#EXTM3U\n"+row("TRT 3","https://example.invalid/new")
        sources=[dict(source="tr",scope="TR",content=tr),dict(source="eu",scope="EU-DIASPORA",content=eu)]
        kwargs=dict(expected_sha256=hashlib.sha256(live).hexdigest(),approved_sources={"tr":"TR","eu":"EU-DIASPORA"})
        r=diagnostic_candidate_pool(live,backup,sources,**kwargs)
        self.assertEqual(len(r["candidates"]),1)
        self.assertEqual(r["candidates"][0]["source_ids"],["tr","eu"])
        self.assertFalse(r["publication_allowed"])
        self.assertFalse(r["archive_exclusions_verified"])
        self.assertNotIn("https://",json.dumps(r))
        self.assertEqual(diagnostic_candidate_pool(live,backup,sources,known_blocked={hashlib.sha256(b"https://example.invalid/new").hexdigest()},**kwargs)["candidates"],[])
        with self.assertRaises(ValueError):
            diagnostic_candidate_pool(live,backup,[dict(source="yt",scope="YOUTUBE",content=eu)],expected_sha256=kwargs["expected_sha256"],approved_sources={"yt":"YOUTUBE"})


class GlobalDispatchTests(unittest.TestCase):
    def test_owner_context_rejects_non_main(self):
        from v2.paket_c_global_dispatch import require_context
        env=dict(GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_REF="refs/heads/main",
                 GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",GITHUB_TRIGGERING_ACTOR="Madsc55")
        require_context(env)
        with self.assertRaises(ValueError):
            require_context(dict(env,GITHUB_REF="refs/heads/dev"))
