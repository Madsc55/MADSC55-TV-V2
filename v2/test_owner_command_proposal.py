"""Offline regression for the single-PR OWNER path; no network or publication."""
import hashlib
import unittest
from unittest.mock import patch

from owner_command_proposal import allowed_paths, preflight, required_checks_pass, reuse_chat_proposal, verify_merged_tree, REQUIRED
from test_channel_command_engine import SAMPLE
from playlist_parts_manager import checksum


class OwnerCommandProposalTests(unittest.TestCase):
    def setUp(self):
        self.blob = hashlib.sha1(b"blob " + str(len(SAMPLE)).encode() + b"\0" + SAMPLE).hexdigest()
        self.command = {"action": "move", "source": "HABER", "target": "TÜRK ARŞİVİ",
                        "range": {"start": 2, "end": 2},
                        "expected_git_blob_sha": self.blob,
                        "request": "OWNER_DIRECT_COMMAND: move News B"}

    def test_only_production_part_indices(self):
        for n in (0, 9, 10, 19, 20, 21, 22, 99, 9999):
            self.assertEqual(allowed_paths([f"v2/playlists/parts/{n:04d}.m3u"]), n < 22)

    def test_owner_requires_complete_current_pr_jobs(self):
        from owner_command_proposal import checked_pr_jobs
        import json
        head = "b" * 40
        jobs = {"Offline CI": "offline-tests",
                "V2 Main Production Security Gate": "Verify suspended publishers, no cron and immutable IBO",
                "Package A source setup receipts": "offline-contract"}
        runs = [dict(name=name, head_sha=head, event="pull_request", run_number=3, id=i,
                     run_attempt=2, status="completed", conclusion="success")
                for i, name in enumerate(jobs, 1)]
        response = dict(total_count=3, workflow_runs=runs)
        for override in ({}, {"conclusion": "skipped"}, {"run_attempt": 1}, {"head_sha": "c"*40}):
            def read(argv, root):
                rid = int(argv[-1].split("/")[-2])
                row = runs[rid-1]
                job = dict(row, name=jobs[row["name"]], run_id=rid)
                if rid == 3:
                    job.update(override)
                return json.dumps(dict(total_count=1, jobs=[job]))
            with patch("owner_command_proposal.run", side_effect=read):
                self.assertEqual(checked_pr_jobs(".", head, response), not override)
        with patch("owner_command_proposal.run") as read:
            self.assertFalse(checked_pr_jobs(".", head, dict(response, total_count=4)))
            for invalid in (dict(runs[0], event="push"), dict(runs[0], run_attempt=True)):
                self.assertFalse(checked_pr_jobs(".", head, dict(response, workflow_runs=[invalid]+runs[1:])))
            read.assert_not_called()
        self.assertFalse(required_checks_pass(runs + [dict(runs[0], conclusion="failure")], head))

    def test_job_receipts_must_belong_to_the_reviewed_proposal(self):
        from owner_command_proposal import checked_pr_jobs
        import json
        head, base, branch = "a"*40, "b"*40, "owner/ibo-chat-123"
        link = dict(number=123, head=dict(ref=branch, sha=head), base=dict(ref="main", sha=base))
        names = {"Offline CI": "offline-tests",
                 "V2 Main Production Security Gate": "Verify suspended publishers, no cron and immutable IBO",
                 "Package A source setup receipts": "offline-contract"}
        runs = [dict(name=name, head_sha=head, head_branch=branch, id=i, pull_requests=[link],
                     run_number=3, run_attempt=1, event="pull_request", status="completed", conclusion="success")
                for i, name in enumerate(names, 1)]
        def check(first):
            return checked_pr_jobs(".", head, dict(total_count=3, workflow_runs=[first]+runs[1:]),
                                   proposal=(123, branch, base))
        with patch("owner_command_proposal.run") as read:
            for change in (dict(id=2), dict(head_branch="other"), dict(pull_requests=[]),
                           dict(pull_requests=[dict(link, number=124)]),
                           dict(pull_requests=[dict(link, base=dict(ref="main", sha="c"*40))])):
                self.assertFalse(check(dict(runs[0], **change)))
            read.assert_not_called()
            read.side_effect = [json.dumps(dict(total_count=1, jobs=[
                dict(r, name=names[r["name"]], run_id=r["id"])])) for r in runs]
            self.assertTrue(check(runs[0]))

    def test_finish_explains_missing_pr_association_without_merging(self):
        import json
        from owner_command_proposal import REPO, finish_proposal
        head, base, branch = "a"*40, "b"*40, "owner/ibo-chat-123"
        pr = f"https://github.com/{REPO}/pull/123"
        info = dict(headRefOid=head, headRefName=branch, baseRefName="main",
                    baseRefOid=base, state="OPEN", isCrossRepository=False, isDraft=False)
        rows = [dict(name=name, head_sha=head, head_branch=branch, id=i,
                     pull_requests=[], run_number=3, run_attempt=1,
                     event="pull_request", status="completed", conclusion="success")
                for i, name in enumerate(sorted(REQUIRED), 1)]
        response = dict(total_count=3, workflow_runs=rows)
        with patch("owner_command_proposal.run", side_effect=[
            f"https://github.com/{REPO}.git", json.dumps(info), json.dumps(response)
        ]) as run:
            self.assertEqual(finish_proposal(".", pr, head, base),
                             {"status": "CHECKS_NOT_PASSED", "pr": pr,
                              "reason": "UNVERIFIED_PR_ASSOCIATION"})
            self.assertEqual(run.call_count, 3)

    def test_exact_command_preview(self):
        bound, report, result = preflight(SAMPLE, self.command)
        self.assertEqual(bound["expected_sha256"], checksum(SAMPLE))
        self.assertEqual(report["selected"], ["News B"])
        self.assertEqual(report["before_total"], report["after_total"])
        self.assertNotEqual(result, checksum(SAMPLE))

    def test_no_stale_or_unauthorized_command(self):
        for command in ({**self.command, "expected_git_blob_sha": "0"*40},
                        {**self.command, "expected_sha256": "0"*64},
                        {**self.command, "request": "not an owner command"}):
            with self.assertRaises(ValueError):
                preflight(SAMPLE, command)

    def test_allow_only_canonical_playlist_files(self):
        self.assertTrue(allowed_paths(["MADSC55_TV_IBO_CALISANLAR_TEST.m3u8",
                                      "v2/playlists/parts/0009.m3u", "v2/ibo_authorized_change.json"]))
        for path in (".github/workflows/ci.yml", "v2/playlists/parts/pending_command.json",
                     "v2/playlists/parts/../other", "madsc-epg.xml"):
            self.assertFalse(allowed_paths([path]))
        self.assertFalse(allowed_paths([]))

    def test_retry_reuses_only_exact_parent_and_tree(self):
        for parent, tree, approved in (("base", "tree", True),
                                       ("other", "tree", False),
                                       ("base", "other", False)):
            with self.subTest(parent=parent, tree=tree), patch(
                "owner_command_proposal.run",
                side_effect=["advertised", "", "head", parent, "tree"]
                + ([tree] if parent == "base" else []),
            ):
                if approved:
                    self.assertEqual(reuse_chat_proposal(".", "owner/ibo-chat-1", "base"), "head")
                else:
                    with self.assertRaises(ValueError):
                        reuse_chat_proposal(".", "owner/ibo-chat-1", "base")

    def test_merge_readback_requires_exact_tree_and_parents(self):
        for parents, actual, expected in (("base head", "same", True),
                                           ("base head", "other", False),
                                           ("base", "same", True),
                                           ("wrong head", "same", False)):
            with self.subTest(parents=parents, actual=actual), patch(
                "owner_command_proposal.run",
                side_effect=["", "", parents, actual, "same", ""],
            ):
                self.assertEqual(verify_merged_tree(".", "a" * 40, "head", "base"), expected)

    def test_merge_readback_requires_current_protected_playlist_and_receipts(self):
        from owner_command_proposal import PLAYLIST_PATH, PARTS_PATH
        merge = "a" * 40
        for changed in ("", PLAYLIST_PATH, PARTS_PATH + "/manifest.json",
                        PARTS_PATH + "/0021.m3u", "v2/ibo_authorized_change.json",
                        "v2/playlists/channel_status.json"):
            with self.subTest(changed=changed), patch(
                "owner_command_proposal.run",
                side_effect=["", "", "base head", "same", "same", changed],
            ) as git:
                self.assertEqual(verify_merged_tree(".", merge, "head", "base"), not changed)
                git.assert_called_with(["git", "diff", "--no-renames", "--name-only",
                                        merge, "FETCH_HEAD", "--", PLAYLIST_PATH, PARTS_PATH,
                                        "v2/ibo_authorized_change.json",
                                        "v2/playlists/channel_status.json"], ".")

    def test_all_three_latest_exact_head_checks_required(self):
        head = "a"*40
        self.assertEqual(REQUIRED, {"Offline CI", "V2 Main Production Security Gate",
                                   "Package A source setup receipts"})
        rows = [dict(name=name, head_sha=head, event="pull_request", run_number=1,
                     run_attempt=1, status="completed", conclusion="success")
                for name in sorted(REQUIRED)]
        self.assertTrue(required_checks_pass(rows, head))
        for missing in REQUIRED:
            with self.subTest(missing=missing):
                self.assertFalse(required_checks_pass([r for r in rows if r["name"] != missing], head))
        package_a = next(r for r in rows if r["name"] == "Package A source setup receipts")
        self.assertFalse(required_checks_pass([*rows, dict(package_a, run_attempt=2,
                            status="completed", conclusion="failure")], head))
        self.assertFalse(required_checks_pass([*rows, dict(package_a, run_attempt=2,
                            status="in_progress", conclusion=None)], head))
        self.assertFalse(required_checks_pass([r for r in rows if r != package_a] +
                            [dict(package_a, event="push")], head))
        self.assertFalse(required_checks_pass([r for r in rows if r != package_a] +
                            [dict(package_a, head_sha="b"*40)], head))
        self.assertFalse(required_checks_pass(rows, "b"*40))
        self.assertFalse(required_checks_pass([*rows, dict(rows[0], run_attempt=2,
                            status="completed", conclusion="failure")], head))
        self.assertFalse(required_checks_pass([*rows, dict(rows[0], run_number=2,
                            status="in_progress", conclusion=None)], head))

    def test_resume_merged_pr_never_merges_again(self):
        import json
        from owner_command_proposal import REPO, finish_proposal
        head, base, merge = "a"*40, "b"*40, "c"*40
        pr = f"https://github.com/{REPO}/pull/123"
        info = dict(headRefOid=head, headRefName="owner/ibo-chat-123", baseRefName="main",
                    baseRefOid=merge, state="MERGED", mergeCommit={"oid": merge},
                    isCrossRepository=False, isDraft=False)
        with patch("owner_command_proposal.run", side_effect=[
            f"https://github.com/{REPO}.git", json.dumps(info), '{"workflow_runs":[]}'
        ]) as run, patch("owner_command_proposal.pr_checks_blocker", return_value=None), patch(
                "owner_command_proposal.verify_finished_proposal", return_value={"status":"MERGED"}) as readback:
            self.assertEqual(finish_proposal(".",pr,head,base)["status"],"MERGED")
            readback.assert_called_once_with(".",pr,head,base,merge)
            self.assertEqual(run.call_count,3)
        info["state"]="CLOSED"
        with patch("owner_command_proposal.run", side_effect=[
            f"https://github.com/{REPO}.git", json.dumps(info)
        ]) as run:
            with self.assertRaises(ValueError):
                finish_proposal(".",pr,head,base)
            self.assertEqual(run.call_count,2)

    def test_finished_proposal_requires_readback_and_main_checks(self):
        import json
        from owner_command_proposal import REPO, verify_finished_proposal
        head, base, merge = "a"*40, "b"*40, "c"*40
        pr = f"https://github.com/{REPO}/pull/123"
        with patch("owner_command_proposal.verify_merged_tree",return_value=False), patch(
                "owner_command_proposal.run") as run:
            self.assertEqual(verify_finished_proposal(".",pr,head,base,merge)["status"],
                             "MERGED_READBACK_UNVERIFIED")
            run.assert_not_called()
        for blocker in ("REQUIRED_WORKFLOWS_NOT_PASSED", None):
            with patch("owner_command_proposal.verify_merged_tree",return_value=True), patch(
                    "owner_command_proposal.run", return_value=json.dumps({"workflow_runs":[]})) as run, patch(
                    "owner_command_proposal.pr_checks_blocker",return_value=blocker) as checks, patch(
                    "owner_command_proposal.read_main_payload",return_value={"records":22,"parts":22}) as physical:
                result=verify_finished_proposal(".",pr,head,base,merge)
                self.assertEqual(result["status"],"MERGED_MAIN_CHECKS_NOT_PASSED" if blocker else "MERGED")
                self.assertIn("event=push",run.call_args.args[0])
                checks.assert_called_once_with(".",merge,{"workflow_runs":[]},event="push")
                if blocker:
                    physical.assert_not_called()
                else:
                    physical.assert_called_once_with(".",merge,base)
                    self.assertEqual(result["physical_readback"],{"records":22,"parts":22})

    def test_actual_git_main_readback_requires_all_parts_and_base_receipt(self):
        import json
        import subprocess
        import tempfile
        from pathlib import Path
        from owner_command_proposal import PLAYLIST_PATH, PARTS_PATH, read_main_payload

        def git(root, *args):
            return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.PIPE, text=True).strip()

        with tempfile.TemporaryDirectory() as folder:
            folder=Path(folder)
            remote=folder/"origin.git"
            work=folder/"work"
            git(folder,"init","--bare",str(remote))
            git(folder,"init","-b","main",str(work))
            git(work,"config","user.email","owner-test@example.invalid")
            git(work,"config","user.name","OWNER test")
            git(work,"remote","add","origin",str(remote))
            groups=["YEDEKLER","ANA ARŞİV"]+[f"TV {i}" for i in range(20)]
            header=b"#EXTM3U\n"
            rows=[(f'#EXTINF:-1 group-title="{group}" tvg-id="t{i}",Test {i}\nhttps://example.invalid/{i}.m3u8\n').encode()
                  for i,group in enumerate(groups)]
            original=header+b"".join(rows)
            (work/PLAYLIST_PATH).write_bytes(original)
            git(work,"add","--",PLAYLIST_PATH)
            git(work,"commit","-m","base")
            base=git(work,"rev-parse","HEAD")
            rows[-1]=rows[-1].replace(b"Test 21",b"Test amended")
            result=header+b"".join(rows)
            (work/PLAYLIST_PATH).write_bytes(result)
            parts=work/PARTS_PATH
            parts.mkdir(parents=True)
            entries=[]
            for i,(group,row) in enumerate(zip(groups,rows)):
                name=f"{i:04d}.m3u"
                (parts/name).write_bytes(row)
                entries.append(dict(file=name,group=group,records=1,sha256=checksum(row)))
            (parts/"manifest.json").write_text(json.dumps(dict(version=1,header_hex=header.hex(),source_sha256=checksum(original),
                                                                  total_records=22,entries=entries)))
            auth=work/"v2/ibo_authorized_change.json"
            auth.write_text(json.dumps(dict(base_sha256=checksum(original),result_sha256=checksum(result))))
            git(work,"add","--all")
            git(work,"commit","-m","canonical proposal")
            merge=git(work,"rev-parse","HEAD")
            git(work,"push","origin","main")
            report=read_main_payload(work,merge,base)
            self.assertEqual(report["records"],22)
            self.assertEqual(report["parts"],22)
            self.assertEqual(report["playlist_sha256"],checksum(result))
            self.assertEqual(report["main_readback_commit"],merge)
            # Corrupt only the working tree: independent Git readback stays valid.
            (work/PLAYLIST_PATH).write_bytes(b"not the committed playlist")
            self.assertEqual(read_main_payload(work,merge,base)["playlist_sha256"],checksum(result))
            (work/PLAYLIST_PATH).write_bytes(result)
            # A later protected change invalidates the previous acceptance.
            auth.write_text(json.dumps(dict(base_sha256="0"*64,result_sha256=checksum(result))))
            git(work,"add","--all")
            git(work,"commit","-m","wrong authorization")
            later=git(work,"rev-parse","HEAD")
            git(work,"push","origin","main")
            with self.assertRaises(ValueError):
                read_main_payload(work,merge,base)
            with self.assertRaises(ValueError):
                read_main_payload(work,later,base)

    def test_exact_main_checks_cannot_substitute_pr_or_branch(self):
        import json
        from owner_command_proposal import pr_checks_blocker
        head="a"*40
        names={"Offline CI":"offline-tests","V2 Main Production Security Gate":"Verify suspended publishers, no cron and immutable IBO","Package A source setup receipts":"offline-contract"}
        rows=[dict(name=name,head_sha=head,head_branch="main",id=i,run_number=4,run_attempt=1,
                   event="push",status="completed",conclusion="success") for i,name in enumerate(names,1)]
        with patch("owner_command_proposal.run",side_effect=[
            json.dumps(dict(total_count=1,jobs=[dict(row,name=names[row["name"]],run_id=row["id"])]))
            for row in rows]):
            self.assertIsNone(pr_checks_blocker(".",head,dict(total_count=3,workflow_runs=rows),event="push"))
        for bad in (dict(rows[0],head_branch="other"),dict(rows[0],event="pull_request"),
                    dict(rows[0],conclusion="failure"),dict(rows[0],status="in_progress",conclusion=None)):
            with patch("owner_command_proposal.run") as run:
                self.assertIsNotNone(pr_checks_blocker(".",head,dict(total_count=3,workflow_runs=[bad]+rows[1:]),event="push"))
                run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
