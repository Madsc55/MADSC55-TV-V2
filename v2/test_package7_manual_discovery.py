import base64
import hashlib
import unittest
from unittest.mock import patch
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.package7_manual_discovery import archive_inputs, require_owner_context
import json

class ManualPackageSevenTests(unittest.TestCase):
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
