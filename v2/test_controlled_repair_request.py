import hashlib
import hmac
import json
import unittest
from unittest.mock import patch
from v2.controlled_repair_request import authenticator,validate_request,run
from v2.playlist_parts_manager import checksum

class ControlledTriggerTests(unittest.TestCase):
    def test_request_and_authentication(self):
        raw=b"fixture"
        req=dict(confirmation="STAGE_CONTROLLED_TURKISH_REPAIR",playlist_sha256=checksum(raw),audit_run_id=48386639090)
        validate_request(req,raw)
        with self.assertRaises(ValueError):
            validate_request(req,b"changed")
        secret=b"x"*32
        verify=authenticator(secret)
        bundle=dict(playlist_sha256=checksum(raw),audit_run_id=48386639090,operations=[])
        bundle["signature"]=hmac.new(secret,json.dumps(bundle,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode(),hashlib.sha256).hexdigest()
        self.assertTrue(verify(bundle))
        self.assertFalse(verify(dict(bundle,audit_run_id=1)))
        env=dict(GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",GITHUB_TRIGGERING_ACTOR="Madsc55",GITHUB_EVENT_NAME="push",GITHUB_REF="refs/heads/owner/active-audit-request")
        state={"owner_system_first_plan_20261208":dict(channel_search_enabled=False,channel_transfer_enabled=False,section2_enabled=False,scheduler_enabled=False)}
        with patch("v2.controlled_repair_request.execute",return_value={"operations":0}) as execute:
            self.assertEqual(run(raw,state,env,req,bundle,authenticate=verify,blocked=set(),logo_registry=b"",staging="/tmp"),{"operations":0})
            execute.assert_called_once()
            with self.assertRaises(ValueError):
                run(raw,state,env,req,dict(bundle,audit_run_id=1),authenticate=verify,blocked=set(),logo_registry=b"",staging="/tmp")
            with self.assertRaises(ValueError):
                run(raw,state,dict(env,GITHUB_ACTOR="other"),req,bundle,authenticate=verify,blocked=set(),logo_registry=b"",staging="/tmp")
