"""Offline security regressions for OWNER's read-only evidence status job."""
import base64
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
from unittest.mock import Mock, patch
import zipfile

import yaml
from v2 import owner_evidence_access as ev
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2 import main_actions_security_gate as gate

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 21, tzinfo=timezone.utc)
FAKE = "fixture-do-not-disclose-SECRET"


def event():
    return {"action": "created", "repository": {"full_name": ev.REPO},
            "issue": {"number": 1428}, "sender": {"login": "Madsc55"},
            "comment": {"user": {"login": "Madsc55"}, "author_association": "OWNER",
                        "body": "/owner-status"}}


def environment(temp):
    return {**{key: FAKE + "-" + key for key in ev.SECRET_NAMES},
            "GH_TOKEN": FAKE + "-read-token", "RUNNER_TEMP": str(temp),
            "GITHUB_REPOSITORY": ev.REPO, "GITHUB_EVENT_NAME": "issue_comment",
            "GITHUB_REF": "refs/heads/main", "GITHUB_RUN_ATTEMPT": "1",
            "GITHUB_ACTOR": "Madsc55", "GITHUB_TRIGGERING_ACTOR": "Madsc55"}


def artifact():
    return {"artifacts": [{"id": ev.ARTIFACT_ID, "name": ev.ARTIFACT_NAME,
                          "expired": False, "expires_at": "2027-02-19T00:15:09Z",
                          "size_in_bytes": 771763, "workflow_run": {
                              "id": ev.RUN_ID, "repository_id": ev.REPOSITORY_ID,
                              "head_repository_id": ev.REPOSITORY_ID, "head_sha": ev.ARTIFACT_HEAD}}]}


def zip_manifest(payload=b"manifest fixture", name="manifest.json"):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(name, payload)
    return out.getvalue()


def encrypted_inputs(temp):
    env = environment(temp)
    secret = FAKE
    digest = "a" * 64
    deleted = encrypt(b'{"schema":1,"entries":{}}', secret)
    dedup = encrypt(json.dumps({"schema": SCHEMA, "entries": {}}).encode(), secret)
    evidence = encrypt(json.dumps({"schema": "MADSC55-INDEPENDENT-SOURCE-1",
                                  "evidence": {digest: {"url_sha256": digest}}}).encode(), secret)
    for name, data in (("DELETED_BROKEN_ARCHIVE", deleted), ("DEDUP_ARCHIVE", dedup),
                       ("V2_INDEPENDENT_SOURCE_EVIDENCE", evidence)):
        env[name + "_B64"] = base64.b64encode(data).decode()
        env[name + "_SHA256"] = hashlib.sha256(data).hexdigest()
    env["V2_ARCHIVE_PASSPHRASE"] = secret
    env["OWNER_APPROVED_DISCOVERY_RIGHTS_JSON"] = json.dumps([{
        "url_sha256": digest, "distribution_rights_verified": True,
        "authorization_reference": "fixture-only",
        "expires_at": time.time() + 3600, "publisher_page": "https://publisher.test/rights"}])
    return env


class OwnerEvidenceAccessTests(unittest.TestCase):
    def test_artifact_retention_and_provenance_fail_closed(self):
        ev.validate_artifact_metadata(artifact(), NOW)
        for field, value in (("expired", True), ("expires_at", "2026-12-20T00:00:00Z"),
                             ("id", 1), ("name", "different"), ("size_in_bytes", ev.MAX_ZIP + 1)):
            data = artifact()
            data["artifacts"][0][field] = value
            reader = Mock(return_value=json.dumps(data).encode())
            with self.subTest(field=field), self.assertRaises(ValueError):
                ev.fetch_manifest({}, Path("."), now=NOW, reader=reader)
            reader.assert_called_once()
        data = artifact()
        data["artifacts"][0]["workflow_run"]["head_repository_id"] = 1
        with self.assertRaises(ValueError):
            ev.validate_artifact_metadata(data, NOW)

    def test_corrupt_missing_or_expired_artifact_never_falls_back(self):
        for payload in (b"not a zip", zip_manifest(name="wrong.json"),
                        zip_manifest(name="../manifest.json")):
            reader = Mock(side_effect=[json.dumps(artifact()).encode(), payload])
            with self.assertRaises((ValueError, zipfile.BadZipFile)):
                ev.fetch_manifest({}, Path("."), now=NOW, reader=reader)
        reader = Mock(side_effect=[json.dumps(artifact()).encode(), RuntimeError(FAKE)])
        with self.assertRaises(RuntimeError):
            ev.fetch_manifest({}, Path("."), now=NOW, reader=reader)
        self.assertEqual(reader.call_count, 2)
        reader = Mock(side_effect=[json.dumps(artifact()).encode(), zip_manifest()])
        self.assertEqual(ev.fetch_manifest({}, Path("."), now=NOW, reader=reader), b"manifest fixture")

    def test_bad_historical_digest_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError, "pinned 685"):
                ev.check_inputs(ROOT, encrypted_inputs(Path(d)), Path(d),
                                fetch=lambda *_: b"corrupt historical inventory")

    def test_real_archive_readers_and_ciphertext_authentication(self):
        with tempfile.TemporaryDirectory() as d:
            temp = Path(d)
            env = encrypted_inputs(temp)
            with patch("v2.package_a_transaction.mandatory_category_blocks", return_value={"b"*64}):
                for name in ("DELETED_BROKEN_ARCHIVE_SHA256", "DEDUP_ARCHIVE_SHA256",
                             "V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256",
                             "V2_ARCHIVE_PASSPHRASE"):
                    with self.subTest(name=name), self.assertRaises(Exception):
                        ev.check_inputs(ROOT, {**env, name: "0"*64}, temp,
                                        fetch=lambda *_: b"fixed fixture")
                report = ev.check_inputs(ROOT, env, temp, fetch=lambda *_: b"fixed fixture")
            self.assertEqual(report, {"historical_count": 1, "blocked_count": 1,
                                     "rights_count": 1, "identity_evidence_count": 1,
                                     "matched_digest_count": 1})
            self.assertEqual(list(temp.iterdir()), [temp / "common-independent-evidence.enc"])
            self.assertNotIn(FAKE, json.dumps(report))

    def test_secret_errors_and_helper_output_not_disclosed_and_cleanup(self):
        with tempfile.TemporaryDirectory() as d:
            parent = Path(d)
            root, runner_temp = parent / "repo", parent / "runner"
            root.mkdir()
            runner_temp.mkdir()
            env = environment(runner_temp)
            seen, masked, output = [], [], []
            def fail(_root, _env, temp):
                seen.append(temp)
                (temp / "private").write_text(FAKE)
                print(FAKE)
                raise RuntimeError(FAKE + " https://private.invalid/channel")
            self.assertEqual(ev.run_status(env, event(), root=root, check=fail,
                                           mask=masked.append, emit=output.append), 1)
            self.assertEqual(output, [ev.REJECTED])
            self.assertEqual(set(masked), {env[k] for k in (*ev.SECRET_NAMES, "GH_TOKEN")})
            self.assertFalse(seen[0].exists())
            self.assertEqual(list(runner_temp.iterdir()), [])
            self.assertNotIn(FAKE, "".join(output))
            self.assertNotIn("https://", "".join(output))
            output.clear()
            self.assertEqual(ev.run_status(env, event(), root=root,
                check=lambda *_: {"secret": FAKE}, mask=masked.append, emit=output.append), 1)
            self.assertEqual(output, [ev.REJECTED])

    def test_personal_status_uses_sealed_scope_without_publication_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            parent = Path(d)
            root, runner_temp = parent / "repo", parent / "runner"
            (root / "v2/tasks").mkdir(parents=True)
            runner_temp.mkdir()
            state = root / "v2/tasks/state.json"
            policy = {"authorized":True,"personal_playback_only":True,
                      "publication_allowed":False,"public_repository_publication_allowed":False,
                      "scheduler_enabled":False}
            state.write_text(json.dumps({"package8_manual_review_20261222":policy}))
            env = environment(runner_temp)
            for key in ev.SECRET_NAMES:
                if key != "V2_ARCHIVE_PASSPHRASE":
                    env.pop(key)
            output, legacy = [], Mock()
            receipt = {"archive_blocked_count": 280, "decision_count": 152,
                       "historical_count": 0, "historical_hold_verified": False}
            self.assertEqual(ev.run_status(env,event(),root=root,check=legacy,
                check_personal=lambda *_:receipt,mask=lambda _:None,emit=output.append),0)
            legacy.assert_not_called()
            self.assertEqual(json.loads(output[0]),dict(receipt,status="OWNER_PERSONAL_INPUTS_READ",
                publication_allowed=False,publication_evidence_verified=False))
            output.clear()
            self.assertEqual(ev.run_status(env,event(),root=root,check=legacy,
                check_personal=lambda *_:dict(receipt,historical_count=1),
                mask=lambda _:None,emit=output.append),1)
            self.assertEqual(output,[ev.REJECTED])
            policy["publication_allowed"]=True
            state.write_text(json.dumps({"package8_manual_review_20261222":policy}))
            self.assertEqual(ev.run_status(env,event(),root=root,check=legacy,
                mask=lambda _:None,emit=lambda _:None),1)
            legacy.assert_not_called()

    def test_personal_status_still_authenticates_archives_and_decisions(self):
        with tempfile.TemporaryDirectory() as d:
            temp = Path(d)
            env = encrypted_inputs(temp)
            with patch("v2.package8_repository_inputs.repository_inputs",return_value=env), \
                 patch("v2.package_b_readonly_acceptance.archive_coverage") as coverage, \
                 patch("v2.package_b_readonly_acceptance.verified_decision_blob",return_value=(b"cipher",{"a":{} })), \
                 patch("v2.package_a_transaction.mandatory_category_blocks",return_value={"b"*64}):
                receipt=ev.check_personal_inputs(ROOT,env,temp,fetch=lambda *_:b"manifest")
            coverage.assert_called_once()
            self.assertEqual(receipt,{"archive_blocked_count":0,"decision_count":1,
                "historical_count":1,"historical_hold_verified":True})
            with patch("v2.package8_repository_inputs.repository_inputs",return_value=env), \
                 patch("v2.package_b_readonly_acceptance.archive_coverage",side_effect=ValueError("invalid")):
                with self.assertRaises(ValueError):
                    ev.check_personal_inputs(ROOT,env,temp,fetch=lambda *_:b"manifest")

    def test_mask_command_escapes_newlines_and_percent(self):
        with patch("builtins.print") as out:
            ev.mask_value("fixture%\r\nline")
        out.assert_called_once_with("::add-mask::fixture%25%0D%0Aline", flush=True)

    def test_unauthorized_schedule_fork_rerun_and_missing_secret(self):
        with tempfile.TemporaryDirectory() as d:
            parent = Path(d)
            root, runner_temp = parent / "repo", parent / "runner"
            root.mkdir()
            runner_temp.mkdir()
            original = environment(runner_temp)
            for key, value in (("GITHUB_ACTOR", "other"), ("GITHUB_TRIGGERING_ACTOR", "other"),
                               ("GITHUB_EVENT_NAME", "schedule"), ("GITHUB_EVENT_NAME", "pull_request"),
                               ("GITHUB_EVENT_NAME", "pull_request_target"),
                               ("GITHUB_REPOSITORY", "fork/repo"), ("GITHUB_REF", "refs/heads/fork"),
                               ("GITHUB_RUN_ATTEMPT", "2"), (ev.SECRET_NAMES[0], "")):
                check, output = Mock(), []
                self.assertEqual(ev.run_status({**original, key: value}, event(), root=root,
                                               check=check, mask=lambda _: None, emit=output.append), 1)
                check.assert_not_called()
                self.assertEqual(output, [ev.REJECTED])
            for key in ("issue", "body", "sender", "author", "pull_request"):
                data = event()
                if key == "issue":
                    data["issue"]["number"] = 905
                elif key == "body":
                    data["comment"]["body"] = "/owner-propose {}"
                elif key == "sender":
                    data["sender"]["login"] = "other"
                elif key == "author":
                    data["comment"]["author_association"] = "MEMBER"
                else:
                    data["issue"]["pull_request"] = {}
                check = Mock()
                self.assertEqual(ev.run_status(original, data, root=root, check=check,
                                               mask=lambda _: None, emit=lambda _: None), 1)
                check.assert_not_called()

    def test_get_only_child_receives_no_archive_secrets(self):
        with tempfile.TemporaryDirectory() as d:
            temp = Path(d)
            env = environment(temp)
            child = Mock(return_value=subprocess.CompletedProcess([], 0, stdout=b"{}", stderr=b""))
            path = f"repos/{ev.REPO}/actions/artifacts/{ev.ARTIFACT_ID}/zip"
            self.assertEqual(ev.api_read(path, env, temp, runner=child), b"{}")
            args, kwargs = child.call_args
            self.assertEqual(args[0], ["gh", "api", "--method", "GET", path])
            self.assertFalse(set(ev.SECRET_NAMES) & set(kwargs["env"]))
            self.assertTrue(kwargs["capture_output"])
            with self.assertRaises(ValueError):
                ev.api_read("repos/other/repo", env, temp, runner=child)

    def test_exact_workflow_job_scope_and_permission_drift_rejected(self):
        source = (ROOT / ".github/workflows/owner-chat-preview.yml").read_text()
        workflow = yaml.load(source, Loader=yaml.BaseLoader)
        self.assertEqual(set(workflow["on"]), {"issue_comment"})
        self.assertEqual(workflow["permissions"], {"contents": "read"})
        job = workflow["jobs"]["evidence-readonly"]
        self.assertEqual(job["permissions"], {"contents": "read", "actions": "read"})
        for condition in ("github.repository == 'Madsc55/MADSC55-TV-V2'",
                          "github.event_name == 'issue_comment'", "github.event.action == 'created'",
                          "github.ref == 'refs/heads/main'", "github.run_attempt == 1",
                          "github.event.issue.number == 1428", "!github.event.issue.pull_request",
                          "github.actor == 'Madsc55'", "github.triggering_actor == 'Madsc55'",
                          "github.event.sender.login == 'Madsc55'",
                          "github.event.comment.user.login == 'Madsc55'",
                          "github.event.comment.author_association == 'OWNER'",
                          "github.event.comment.body == '/owner-status'"):
            self.assertIn(condition, job["if"])
        env_steps = [s for s in job["steps"] if "env" in s]
        self.assertEqual(len(env_steps), 1)
        self.assertEqual(set(env_steps[0]["env"]), {*ev.SECRET_NAMES, "GH_TOKEN"})
        self.assertTrue(all(env_steps[0]["env"][n] == "$" + "{{ secrets." + n + " }}"
                            for n in ev.SECRET_NAMES))
        self.assertEqual(env_steps[0]["run"], "PYTHONPATH=v2:. python -B -m v2.owner_evidence_access")
        proposal = workflow["jobs"]["proposal"]
        self.assertEqual(proposal["permissions"], {"contents": "write"})
        self.assertNotIn("secrets.", source[source.index("  proposal:"):])
        self.assertNotIn("upload-artifact", source)
        self.assertEqual(gate.audit_one("owner-chat-preview.yml", source), [])
        for changed in (source + "\n",
                        source.replace("      actions: read", "      actions: write", 1),
                        source.replace("      actions: read", "      actions: read\n      pull-requests: write", 1),
                        source.replace("  issue_comment:", "  schedule:\n    - cron: '0 * * * *'\n  issue_comment:", 1),
                        source.replace("  issue_comment:", "  pull_request_target:\n  issue_comment:", 1)):
            self.assertEqual(gate.audit_one("owner-chat-preview.yml", changed),
                             ["OWNER_CHAT_PREVIEW_SCOPE_CHANGED"])


if __name__ == "__main__":
    unittest.main()
