"""Regression tests use a pinned real snapshot; no repository data is written."""
import copy
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from v2 import owner_chat_move as m
from v2.playlist_parts_manager import ROOT,verified_parts,split_records
from v2.stream_health_job import current_daily_scope,daily_music_only_addresses
from v2.step7_existing_health import historical_snapshot,selection,SHA

BASE="c605b2fdc4f387f7c167ed940735275e20dd375f"
BASE_SHA="48a7c7bc68963d2223032ec895a9cc75690e5bc3d8d899c7b2bd781883b58bae"
BRANCH="owner/ibo-chat-42"
POLICY={"enabled":True,"operation":"move","maximum_records":10,
        "protected_groups_unchanged":True,"explicit_owner_comment":True}

def fixture_bytes(path):
    return subprocess.check_output(["git","show",BASE+":"+path],cwd=ROOT,timeout=30)

class ReusableOwnerMoveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.tmp.name)
        manifest=json.loads(fixture_bytes(f"{m.PARTS}/manifest.json"))
        cls.paths=[m.PLAY,m.AUTH,m.BLOCK685,m.BLOCK48,"v2/tasks/state.json",
                   f"{m.PARTS}/manifest.json",*[f"{m.PARTS}/{e['file']}" for e in manifest["entries"]]]
        for p in cls.paths:
            f=cls.root/p
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(fixture_bytes(p))
        cls.raw=(cls.root/m.PLAY).read_bytes()
        if m.checksum(cls.raw)!=BASE_SHA or len(manifest["entries"])!=22:
            raise RuntimeError("Pinned fixture changed")
        cls.state=json.loads((cls.root/"v2/tasks/state.json").read_bytes())
        cls.state[m.POLICY]=POLICY
        cls.old=historical_snapshot(ROOT)
        if m.checksum(cls.old)!=SHA:
            raise RuntimeError("Pinned historical fixture changed")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def request(self,root=None,base=BASE):
        root=root or self.root
        raw=(root/m.PLAY).read_bytes()
        bucket=m.grouped(raw)[1][m.key("FAVORİLER")]
        blocked=m.blocked_urls(root,raw)
        eligible=[(i,r) for i,r in enumerate(bucket,1)
                  if m.url_hashes(m.record_url(r)) and not m.url_hashes(m.record_url(r))&blocked
                  and not m.excluded_record(r)][:2]
        self.assertEqual(len(eligible),2)
        return {"expected_main_sha":base,
            "owner_move":{"action":"move","source":"FAVORİLER","target":"ÇALIŞMAYANLAR",
                "channels":[{"position":i} for i,r in eligible],
                "expected_git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest(),
                "expected_sha256":m.checksum(raw),"request":"OWNER_DIRECT_COMMAND: isolated regression only"},
            "records":[{"position":i,"name":m.record_name(r),"record_sha256":m.checksum(r)} for i,r in eligible]}

    def comment(self,request):
        return {"id":42,"issue_url":m.ISSUE_URL,"user":{"login":"Madsc55"},
                "author_association":"OWNER","created_at":"2026-12-26T00:00:00Z",
                "updated_at":"2026-12-26T00:00:00Z",
                "body":"/owner-propose "+json.dumps(request,ensure_ascii=False)}

    def test_owner_comment_is_exact_unedited_and_unique(self):
        request=self.request()
        comment=self.comment(request)
        self.assertEqual(m.parse_comment(comment,42),request)
        for change in ({"id":43},{"issue_url":m.ISSUE_URL+"0"},{"user":{"login":"other"}},
                       {"author_association":"MEMBER"},{"updated_at":"later"},
                       {"body":'/owner-propose {"owner_move":{},"owner_move":{}}'}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                m.parse_comment(dict(comment,**change),42)

    def test_real_snapshot_two_moves_no_write(self):
        request=self.request()
        bound,changed=m.candidate_payloads(self.root,request,BASE,self.state)
        self.assertTrue(bound["owner_override"])
        self.assertEqual(len(changed),5)
        self.assertEqual(m.checksum((self.root/m.PLAY).read_bytes()),BASE_SHA)
        self.assertEqual(len(split_records(changed[m.PLAY])[1]),18058)
        before=m.grouped(self.raw)[1]
        after=m.grouped(changed[m.PLAY])[1]
        self.assertEqual(len(after[m.key("FAVORİLER")]),len(before[m.key("FAVORİLER")])-2)
        self.assertEqual(len(after[m.QUARANTINE]),len(before[m.QUARANTINE])+2)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"candidate"
            shutil.copytree(self.root,root)
            for p,data in changed.items():
                (root/p).write_bytes(data)
            (root/"v2/tasks/state.json").write_text(json.dumps(self.state))
            self.assertEqual(verified_parts(root/m.PARTS)[0],changed[m.PLAY])
            with self.assertRaises(ValueError):
                m.candidate_payloads(root,request,BASE,self.state)
            fresh_base="a"*40
            _,second=m.candidate_payloads(root,self.request(root,fresh_base),fresh_base,self.state)
            self.assertEqual(len(split_records(second[m.PLAY])[1]),18058)
            with patch("v2.step7_existing_health.historical_snapshot",return_value=self.old):
                old,_,rows,skips=current_daily_scope(root,changed[m.PLAY])
            _,old_rows,old_skips=selection(self.old)
            self.assertEqual(old,self.old)
            self.assertEqual(skips,old_skips)
            self.assertEqual(daily_music_only_addresses(rows),daily_music_only_addresses(old_rows))

    def test_stale_protected_and_ambiguous_requests_rejected(self):
        request=self.request()
        mutations=[
            lambda r:r.update(expected_main_sha="0"*40),
            lambda r:r["owner_move"].update(expected_sha256="0"*64),
            lambda r:r["owner_move"].update(expected_git_blob_sha=None),
            lambda r:r["owner_move"].update(target="YEDEKLER"),
            lambda r:r["owner_move"].update(target="YABANCI ARŞİVİ"),
            lambda r:r["owner_move"].update(source="ÇALIŞMAYANLAR"),
            lambda r:r["owner_move"].update(action="remove"),
            lambda r:r["owner_move"].update(owner_override=True),
            lambda r:r["records"][0].update(record_sha256="0"*64),
            lambda r:r["records"][0].update(name="wrong"),
            lambda r:r["records"].append(r["records"][0]),
            lambda r:r["owner_move"].update(channels=[{"position":1}]),
            lambda r:r["records"].extend([r["records"][0]]*10),
        ]
        for i,mutate in enumerate(mutations):
            changed=copy.deepcopy(request)
            mutate(changed)
            with self.subTest(case=i),self.assertRaises(ValueError):
                m.candidate_payloads(self.root,changed,BASE,self.state)
        with self.assertRaises(ValueError):
            m.candidate_payloads(self.root,request,BASE,{})

    def test_authenticated_chat_entry_routes_only_owner(self):
        from v2 import owner_chat_preview as preview
        request=self.request()
        event={"action":"created","repository":{"full_name":m.REPO},
               "issue":{"number":1428},"sender":{"login":"Madsc55"},
               "comment":self.comment(request)}
        with patch.object(preview,"make_proposal",return_value={"status":"BRANCH_PUSHED"}) as call:
            self.assertEqual(preview.handle(event,propose=True)["status"],"BRANCH_PUSHED")
            call.assert_called_once_with(preview.ROOT,request["owner_move"],
                                         proposal_branch=BRANCH,move_envelope=request)
        for bad in (dict(event,sender={"login":"other"}),
                    dict(event,action="edited"),dict(event,issue={"number":905})):
            with patch.object(preview,"make_proposal") as call,self.assertRaises(ValueError):
                preview.handle(bad,propose=True)
            call.assert_not_called()

    def test_independent_gate_replays_only_exact_changed_files(self):
        request=self.request()
        _,expected=m.candidate_payloads(self.root,request,BASE,self.state)
        def fixture(root,base,path):
            if base!=BASE:
                raise ValueError("stale base")
            if path=="v2/tasks/state.json":
                return json.dumps(self.state).encode()
            return (self.root/path).read_bytes()
        event={"pull_request":{"base":{"sha":BASE},"head":{"ref":BRANCH}}}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"candidate"
            shutil.copytree(self.root,root)
            for p,data in expected.items():
                (root/p).write_bytes(data)
            with patch.object(m,"git_bytes",side_effect=fixture),patch.object(m.subprocess,"check_output",return_value=BASE+"\n"):
                fetch=lambda i:self.comment(request)
                self.assertTrue(m.verify_candidate(root,list(expected),event,fetch=fetch))
                self.assertFalse(m.verify_candidate(root,list(expected)+["v2/archives/extra"],event,fetch=fetch))
                self.assertFalse(m.verify_candidate(root,list(expected),event,fetch=lambda i:dict(self.comment(request),author_association="MEMBER")))
                (root/m.AUTH).write_bytes(expected[m.AUTH]+b" ")
                self.assertFalse(m.verify_candidate(root,list(expected),event,fetch=fetch))

if __name__=="__main__":
    unittest.main()
