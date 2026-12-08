import io
import hashlib
import unittest
from unittest.mock import Mock
from v2.setup22_live_acceptance import ITEMS, require_manual, pinned_object

class Setup22Tests(unittest.TestCase):
    def test_exact_scope(self):
        self.assertEqual(len(ITEMS),22)
        self.assertEqual(set(ITEMS),set(range(13,28))|{46,47,48,49,52,53,54})
    def test_manual_hold(self):
        env={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REF":"refs/heads/main",
             "GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2","GITHUB_ACTOR":"Madsc55",
             "GITHUB_TRIGGERING_ACTOR":"Madsc55"}
        plan=dict.fromkeys(("section2_enabled","channel_search_enabled","channel_transfer_enabled","scheduler_enabled"),False)
        state={"owner_system_first_plan_20261208":plan}
        require_manual(env,state)
        with self.assertRaises(ValueError):
            require_manual(dict(env,GITHUB_EVENT_NAME="schedule"),state)
        plan["channel_search_enabled"]=True
        with self.assertRaises(ValueError):
            require_manual(env,state)
    def test_read_only_pinned_object(self):
        data=b"fixture"
        client=Mock()
        client.get_object.return_value={"VersionId":"v1","ContentLength":len(data),"Body":io.BytesIO(data)}
        digest=hashlib.sha256(data).hexdigest()
        self.assertEqual(pinned_object(client,"bucket","key","v1",digest),data)
        client.put_object.assert_not_called()
        client.delete_object.assert_not_called()
        client.get_object.return_value={"VersionId":"wrong","ContentLength":len(data),"Body":io.BytesIO(data)}
        with self.assertRaises(ValueError):
            pinned_object(client,"bucket","key","v1",digest)

    def test_redirect_restricts_host_path_and_scheme(self):
        from v2.source_provider_setup import approved_redirect
        original="https://gitea.com/api/v1/version"
        self.assertEqual(approved_redirect(original,"https://gitea.cn/api/v1/version"),"https://gitea.cn/api/v1/version")
        for target in ("http://gitea.cn/api/v1/version","https://127.0.0.1/api/v1/version",
                       "https://gitea.cn/api/v1/repos/search","https://gitea.cn/api/v1/version?q=tv",
                       "https://user@gitea.cn/api/v1/version"):
            with self.subTest(target=target),self.assertRaises(ValueError):
                approved_redirect(original,target)

    def test_missing_configuration_and_redaction(self):
        from v2.setup22_live_acceptance import missing, diagnostic
        self.assertEqual(missing({"A":"secret","B":""},("A","B","C")),["B","C"])
        self.assertEqual(diagnostic(ValueError("secret")), "ValueError")

    def test_inventory_evidence_is_read_only(self):
        from v2.setup22_live_acceptance import inventory_evidence
        raw=b'#EXTM3U\n#EXTINF:-1 tvg-id="same" group-title="TEST (2)",One\nhttps://example.org/a.m3u8\n#EXTINF:-1 tvg-id="same" group-title="TEST (2)",Two\nhttps://example.org/b.m3u8\n'
        result=inventory_evidence(raw,{"playlist_sha256":hashlib.sha256(raw).hexdigest(),"parts":22})
        self.assertEqual(result["physical_records"],2)
        self.assertEqual(result["distinct_stream_id_collision_groups"],1)
        self.assertFalse(result["packages"]["1000"]["exact_target"])
        self.assertNotIn("example.org",str(result))
