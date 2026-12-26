import datetime as dt
import io
import json
import zipfile
import tempfile
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch
from v2 import stream_health_job as j

SHA="a"*40
ENV={"GITHUB_REPOSITORY":j.REPO,"GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"schedule",
     "GITHUB_RUN_ATTEMPT":"1","STREAM_HEALTH_DRY_RUN_ENABLED":"true","GITHUB_SHA":SHA,"GITHUB_RUN_ID":"1"}
def command(args,**kw):
    return SHA+"\n" if args[1]=="rev-parse" else ""
class JobTests(unittest.TestCase):
    def test_daily_summary_distinguishes_urls_records_and_mixed_hosts(self):
        from v2 import stream_health_monitor as policy
        from v2.stream_health_job import daily_observation_summary
        from v2.stream_health_runner import run_day
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (3)",One\nhttps://example.com/a\n'
               b'#EXTINF:-1 group-title="HABER (3)",Two\nhttps://example.com/a\n'
               b'#EXTINF:-1 group-title="HABER (3)",Three\nhttps://example.com/b\n')
        def probe(url, *args, **kwargs):
            return (policy.outcome(policy.OK, "decoded_av") if url.endswith("/a")
                    else policy.outcome(policy.DEAD, "http_404"))
        report = run_day(lambda: raw, expected_sha256=policy.digest(raw), today="2026-12-21",
                         blocked=set(), archive_complete=True, probe=probe, eligible=lambda row: True)
        summary = daily_observation_summary(report)
        self.assertEqual((summary["unique_urls"], summary["scope_records"]), (2, 3))
        self.assertEqual(summary["url_status_counts"], {policy.OK: 1, policy.DEAD: 1})
        self.assertEqual(summary["record_status_counts"], {policy.OK: 2, policy.DEAD: 1})
        self.assertEqual(summary["record_reason_counts"], {"decoded_av": 2, "http_404": 1})
        self.assertEqual(summary["host_observation_counts"], {"distinct": 1, "mixed_status": 1})
        self.assertNotIn("example.com", str(summary))

    def test_summary_exposes_homogeneous_legacy_error_reason_and_skip_count(self):
        from v2 import stream_health_monitor as policy
        from v2.stream_health_runner import run_day
        from v2.stream_health_job import daily_observation_summary
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.com/a\n'
               b'#EXTINF:-1 group-title="YABANCI ARSIVI",Two\nhttps://example.com/b\n')
        report = run_day(lambda:raw, expected_sha256=policy.digest(raw), today="2026-12-21",
                         blocked=set(), archive_complete=True,
                         probe=lambda *a,**k:policy.outcome(policy.UNCERTAIN,"dns"),
                         eligible=lambda _:True)
        item = next(iter(report["observations"].values()))
        self.assertEqual(item["day_result"],policy.outcome(policy.UNCERTAIN,"dns"))
        item["day_result"] = policy.outcome(policy.UNCERTAIN,"inconsistent")
        summary = daily_observation_summary(report)
        self.assertEqual(summary["record_reason_counts"],{"dns":1})
        self.assertEqual(summary["excluded_records"],1)

    def test_exact_main_schedule_hold(self):
        self.assertEqual(j.source_from_env(ENV,Path("."),command=command)["head_sha"],SHA)
        for key,value in (("GITHUB_REF","refs/heads/dev"),("GITHUB_EVENT_NAME","pull_request"),
                ("GITHUB_RUN_ATTEMPT","2"),("STREAM_HEALTH_DRY_RUN_ENABLED","false"),
                ("GITHUB_SHA","b"*40),("GITHUB_REPOSITORY","other/repo")):
            with self.assertRaises(ValueError):
                j.source_from_env(dict(ENV,**{key:value}),Path("."),command=command)
        with self.assertRaisesRegex(ValueError,"Tracked"):
            j.source_from_env(ENV,Path("."),command=lambda args,**kw:SHA if args[1]=="rev-parse" else " M file")
    def test_setup_hold_stops_before_exclusions_and_decoder(self):
        with tempfile.TemporaryDirectory() as dir:
            root=Path(dir)
            (root/"v2/tasks").mkdir(parents=True)
            (root/"v2/tasks/state.json").write_text(json.dumps(
                {"owner_scope_20261222":{"channel_testing_on_hold":True}}))
            with patch.object(j,"source_from_env",return_value={}), \
                 patch.object(j,"verified_exclusion_inputs") as exclusions, \
                 patch.object(j,"run_day") as probe:
                with self.assertRaisesRegex(ValueError,"setup-first"):
                    j.probe_job(root,root,ENV)
                exclusions.assert_not_called()
                probe.assert_not_called()

    def test_step7_daily_release_pins_current_signed_day_and_keeps_holds(self):
        from copy import deepcopy
        from v2.step7_existing_health import SHA
        root=Path(__file__).resolve().parents[1]
        release=j.require_step7_daily_release(root,"2026-12-26")
        self.assertEqual(release["playlist_sha256"],SHA)
        self.assertFalse(release["automatic_move"])
        self.assertFalse(release["automatic_merge"])
        with self.assertRaises(ValueError):
            j.require_step7_daily_release(root,"2026-12-25")
        state=json.loads((root/"v2/tasks/state.json").read_bytes())
        for section,key,value in (
            (j.STEP7_DAILY_RELEASE,"physical_writes",True),
            ("owner_nine_step_plan_20261223","channel_search_enabled",True),
            ("owner_scope_20261222","channel_testing_on_hold",False),
            ("owner_step7_third_day_signed_health_20261225","signed_current_day",False)):
            with self.subTest(section=section,key=key), tempfile.TemporaryDirectory() as temp:
                target=Path(temp)
                (target/"v2/tasks").mkdir(parents=True)
                changed=deepcopy(state);changed[section][key]=value
                (target/"v2/tasks/state.json").write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    j.require_step7_daily_release(target,"2026-12-26")
        with tempfile.TemporaryDirectory() as temp:
            target=Path(temp)
            (target/"v2/tasks").mkdir(parents=True)
            (target/"v2/reports/stream-health-history").mkdir(parents=True)
            (target/"v2/tasks/state.json").write_text(json.dumps(state))
            (target/"v2/reports/stream-health-history/2026-12-25-step7-day3-signed.json").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                j.require_step7_daily_release(target,"2026-12-26")

    def test_daily_release_failure_stops_before_any_media_io(self):
        with patch.object(j,"source_from_env",return_value={}), \
             patch.object(j,"require_step7_daily_release",side_effect=ValueError("held")), \
             patch.object(j,"run_day") as probe:
            with self.assertRaises(ValueError):
                j.probe_step7_job(Path("."),Path("."),ENV)
            probe.assert_not_called()

    def test_known_music_only_addresses_remain_unmeasured(self):
        rows=[dict(url_sha256="a"*64,category="MUZIK",channel="Music example"),
              dict(url_sha256="b"*64,category="YEDEKLER",channel="Power Türk"),
              dict(url_sha256="c"*64,category="HABER",channel="News example")]
        self.assertEqual(j.daily_music_only_addresses(rows),{"a"*64,"b"*64})

    def test_current_daily_scope_rejects_unapproved_playlist_revision(self):
        from v2.playlist_parts_manager import PLAYLIST,ROOT
        from unittest.mock import patch
        with patch("v2.step7_existing_health.historical_snapshot") as historical:
            with self.assertRaises(ValueError):
                j.current_daily_scope(ROOT,PLAYLIST.read_bytes()+b"\n")
            historical.assert_not_called()

    def test_actual_step7_scope_music_only_does_not_call_transport(self):
        from v2.step7_existing_health import selection
        from v2.stream_health_runner import production_probe
        from v2.playlist_parts_manager import PLAYLIST
        from v2 import stream_health_monitor as policy
        from unittest.mock import Mock
        root=Path(__file__).resolve().parents[1]
        _,_,rows,skips=j.current_daily_scope(root,PLAYLIST.read_bytes())
        self.assertEqual(len(rows),1589)
        self.assertEqual(len({r["url_sha256"] for r in rows}),1226)
        music=j.daily_music_only_addresses(rows)
        self.assertTrue(music)
        music_row=next(r for r in rows if r["url_sha256"] in music)
        normal=next(r for r in rows if r["url_sha256"] not in music)
        # New live route's network boundary is tested with no actual IO.
        transport=Mock(return_value=policy.outcome(policy.OK,"decoded_av"))
        def fake_run(read,**kw):
            self.assertEqual(kw["probe"](music_row["_url"],set(),archive_complete=True),
                             policy.outcome(policy.UNCERTAIN,"unsupported"))
            transport.assert_not_called()
            kw["probe"](normal["_url"],set(),archive_complete=True)
            transport.assert_called_once()
            return {"scope_records":1589,"skipped":skips,"unique_urls":1226}
        with patch.object(j,"source_from_env",return_value={}), \
             patch.object(j,"require_step7_daily_release",return_value=j.require_step7_daily_release(root,"2026-12-26")), \
             patch("v2.step7_existing_health.existing_media_exclusions",return_value=set()), \
             patch("v2.stream_health_runner.production_probe",transport), \
             patch.object(j,"run_day",side_effect=fake_run), \
             patch("v2.stream_health_history_store.validate_report"), \
             patch.object(j,"private_report",side_effect=lambda report:report), \
             patch.object(j,"write_output"):
            j.probe_step7_job(root,root,ENV)

    def test_missing_storage_never_configuration_default(self):
        self.assertIsNone(j.configured_store({}))

    def test_signing_rebuilds_every_occurrence_and_rejects_relabelled_or_truncated_reports(self):
        import copy
        from v2.playlist_parts_manager import ROOT, PLAYLIST
        from v2.stream_health_history_store import private_report, validate_report
        from v2.stream_health_runner import run_day
        raw = PLAYLIST.read_bytes()
        _, eligible, rows, _ = j.current_daily_scope(ROOT, raw)
        music = j.daily_music_only_addresses(rows)
        def sample(address, *_args, **_kw):
            if j.policy.digest(address.encode()) in music:
                return j.policy.outcome(j.policy.UNCERTAIN, "unsupported")
            return j.policy.outcome(j.policy.OK, "decoded_av")
        report = private_report(run_day(lambda: raw, expected_sha256=j.policy.digest(raw),
            today="2026-12-26", blocked=set(), archive_complete=True, eligible=eligible, probe=sample))
        j.verify_daily_inventory(ROOT, report)
        duplicate = next(i for i, row in enumerate(rows)
                         if any(other["url_sha256"] == row["url_sha256"] for other in rows[i+1:]))
        for change in ("missing", "substituted", "exclusions", "music", "archive"):
            altered = copy.deepcopy(report)
            if change == "missing":
                altered["records"].pop(duplicate)
                altered["scope_records"] -= 1
            elif change == "substituted":
                altered["records"][0]["record_sha256"] = "0"*64
            elif change == "exclusions":
                altered["skipped"]["OUTSIDE_SCOPE"] += 1
            elif change == "music":
                excluded = altered["observations"][next(iter(music))]
                excluded["samples"][0] = j.policy.outcome(j.policy.UNCERTAIN, "timeout")
                excluded["day_result"] = excluded["samples"][0]
            else:
                altered["archive_complete"] = False
            with self.subTest(change=change):
                validate_report(altered)
                with self.assertRaises(ValueError):
                    j.verify_daily_inventory(ROOT, altered)
    def test_local_storage_preflight_read_only_and_held(self):
        from unittest.mock import Mock
        store=Mock()
        with patch.object(j,"configured_store",return_value=store) as configure:
            j.storage_preflight({})
            configure.assert_called_once_with({})
            store.read.assert_called_once()
            store.append.assert_not_called()
        for env in ({"GITHUB_ACTIONS":"true"},{"STREAM_HEALTH_DRY_RUN_ENABLED":"true"}):
            with patch.object(j,"configured_store") as configure:
                with self.assertRaises(ValueError):
                    j.storage_preflight(env)
                configure.assert_not_called()
        with patch.object(j,"configured_store",return_value=None):
            with self.assertRaises(ValueError):
                j.storage_preflight({})
        with patch.object(j,"configured_store",return_value=store):
            store.read.side_effect=ValueError("Not authorized")
            with self.assertRaises(ValueError):
                j.storage_preflight({})
    def test_output_exclusive_outside_checkout(self):
        with tempfile.TemporaryDirectory() as dir:
            base=Path(dir); root=base/"repo"; root.mkdir()
            temp=base/"temp"; temp.mkdir()
            path=temp/"daily"/"data.json"
            j.write_output(path,{"dry_run":True},root,temp)
            with self.assertRaises(FileExistsError):
                j.write_output(path,{},root,temp)
            with self.assertRaises(ValueError):
                j.write_output(root/"data.json",{},root,temp)
            link=temp/"link"; link.symlink_to(root,target_is_directory=True)
            with self.assertRaises(ValueError):
                j.write_output(link/"data.json",{},root,temp)

class ArtifactTransportTests(unittest.TestCase):
    day = "2026-12-21"
    yesterday = "2026-12-20"
    now = dt.datetime(2026, 12, 21, tzinfo=dt.timezone.utc)

    def run_doc(self, day, run_id):
        return {"id":run_id,"event":"schedule","head_branch":"main",
                "repository":{"full_name":j.REPO},"head_repository":{"full_name":j.REPO},
                "created_at":day+"T05:23:00Z","head_sha":SHA,"run_attempt":1,
                "status":"completed","conclusion":"success"}

    def inventory(self, items, kind):
        return json.dumps({"total_count":len(items),kind:items}).encode()

    def test_same_day_two_runs_fail_closed(self):
        source = j.scheduled_source(self.run_doc(self.day,1), self.day)
        for runs in ([], [self.run_doc(self.day,2)], [self.run_doc(self.day,1),self.run_doc(self.day,2)]):
            with self.assertRaises(ValueError):
                j.assert_unique_run(lambda *a,**kw:self.inventory(runs,"workflow_runs"), self.day, source)
        j.assert_unique_run(lambda *a,**kw:self.inventory([self.run_doc(self.day,1)],"workflow_runs"), self.day, source)

    def test_prior_artifact_exact_run_expiry_missing_and_bad_zip(self):
        zipped=io.BytesIO()
        with zipfile.ZipFile(zipped,"w") as z:
            z.writestr("history.json",b"authenticated bytes")
        raw=zipped.getvalue()
        run=self.run_doc(self.yesterday,2)
        artifact={"name":j.ARTIFACT_NAME,"id":7,"size_in_bytes":len(raw),
                  "expired":False,"expires_at":"2027-01-01T00:00:00Z",
                  "workflow_run":{"id":2,"head_sha":SHA}}
        def read(endpoint, **kw):
            if "/workflows/" in endpoint:
                return self.inventory([run],"workflow_runs")
            if "/runs/" in endpoint:
                return self.inventory(artifacts,"artifacts")
            return raw
        artifacts=[artifact]
        self.assertEqual(j.previous_history(read,self.day,now=self.now)[0],b"authenticated bytes")
        for artifacts in ([],[dict(artifact,expired=True)],
                          [dict(artifact,expires_at="2026-12-20T00:00:00Z")],
                          [dict(artifact,workflow_run={"id":999,"head_sha":SHA})],
                          [artifact,artifact]):
            with self.assertRaises(ValueError):
                j.previous_history(read,self.day,now=self.now)
        raw=b"x"*len(raw)
        artifacts=[artifact]
        with self.assertRaises(zipfile.BadZipFile):
            j.previous_history(read,self.day,now=self.now)

    def test_transport_never_exposes_history_secret(self):
        with patch.object(j.subprocess,"run") as run:
            run.side_effect=RuntimeError("fake-history-secret fake-token")
            with self.assertRaisesRegex(ValueError,"^GitHub history read failed$"):
                j.github_read({"GH_TOKEN":"fake-token","STREAM_HEALTH_HISTORY_KEY":"fake-history-secret"},"safe",limit=1024)
            self.assertNotIn("STREAM_HEALTH_HISTORY_KEY",run.call_args.kwargs["env"])
        with self.assertRaises(ValueError):
            j.github_read({},"safe",limit=1024)

    def test_readback_mismatch_does_not_generate_report(self):
        with patch.object(j,"read_daily",return_value=({},{})), \
                patch.object(j,"_read_snapshot",side_effect=[b"one",b"two"]), \
                patch.object(j,"write_output") as write:
            with self.assertRaisesRegex(ValueError,"readback mismatch"):
                j.verify_archive_job(Path("."),Path("."),{"STREAM_HEALTH_HISTORY_KEY":"x"*32})
            write.assert_not_called()

    def test_first_scheduled_day_preserves_signed_observation_even_when_chain_resets(self):
        from v2.stream_health_runner import run_day
        from v2.stream_health_history_store import unseal, private_report
        from v2 import stream_health_monitor as policy
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",Test\nhttps://example.com/a\n'
        report=private_report(run_day(lambda:raw,expected_sha256=policy.digest(raw),
            today="2026-12-26",blocked=set(),archive_complete=True,
            probe=lambda *a,**k:policy.outcome(policy.OK,"decoded_av"),eligible=lambda _:True))
        source=dict(repository=j.REPO,ref="refs/heads/main",event="schedule",
                    head_sha=SHA,run_id=1,run_attempt=1)
        env=dict(ENV,STREAM_HEALTH_HISTORY_KEY="x"*32)
        with tempfile.TemporaryDirectory() as dir:
            base=Path(dir);root=base/"repo";root.mkdir();temp=base/"temp";temp.mkdir()
            with patch.object(j,"read_daily",return_value=(report,source)), \
                 patch.object(j,"assert_unique_run"), \
                 patch.object(j,"previous_history",side_effect=ValueError("no predecessor")), \
                 patch.object(j,"source_from_env",return_value=source):
                j.archive_job(root,temp,env)
                signed=(temp/"stream-health-signed"/"daily-signed.json").read_bytes()
                self.assertEqual(unseal(signed,b"x"*32),dict(version=1,report=report,source=source))
                shutil.copytree(temp/"stream-health-history",temp/"stream-health-history-readback")
                shutil.copytree(temp/"stream-health-signed",temp/"stream-health-signed-readback")
                j.verify_archive_job(root,temp,env)
                result=json.loads((temp/"stream-health-result"/"storage-and-review.json").read_text())
                self.assertTrue(result["standalone_signed_day_verified"])
                self.assertFalse(result["completed_durable_dry_run_day"])

    def test_missing_history_key_stops_before_io(self):
        with patch.object(j,"read_daily") as read:
            with self.assertRaises(ValueError):
                j.archive_job(Path("."),Path("."),{})
            read.assert_not_called()


class PinnedExclusionArtifactTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]
    secret = "test-only-archive-passphrase"

    def prepare(self, temp):
        env = dict(ENV, V2_ARCHIVE_PASSPHRASE=self.secret)
        source = j.source_from_env(ENV, self.root, command=command)
        with patch.object(j, "source_from_env", return_value=source):
            j.prepare_exclusion_artifact(self.root, temp, env)
        shutil.copytree(temp / j.INPUT_ARTIFACT_DIR, temp / j.INPUT_READBACK_DIR)
        return env, source

    def test_verified_exact_pins_and_archive_artifact_readback(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            env, source = self.prepare(temp)
            resolved = j.verified_exclusion_inputs(self.root, temp, env, source)
            from v2.package7_manual_discovery import archive_inputs
            from v2.package_b_readonly_acceptance import archive_coverage
            coverage = archive_coverage(*archive_inputs(resolved), resolved)
            self.assertTrue(coverage["all_record_hashes_covered"])
            self.assertEqual(coverage["archived_record_counts"], [257, 23])
            self.assertFalse(coverage["legacy_hash_only_complete"])
            for file in (temp / j.INPUT_ARTIFACT_DIR).iterdir():
                raw = file.read_bytes()
                self.assertTrue(self.secret.encode() not in raw)
                self.assertTrue(b"#EXTINF:" not in raw)

    def test_missing_artifact_passphrase_and_same_run_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            env, source = self.prepare(temp)
            with self.assertRaises(ValueError):
                j.verified_exclusion_inputs(self.root, temp, {}, source)
            with self.assertRaises(ValueError):
                j.verified_exclusion_inputs(self.root, temp, env, dict(source, run_id=2))
            (temp / j.INPUT_READBACK_DIR / "DELETED_BROKEN_ARCHIVE.enc").unlink()
            with self.assertRaises(ValueError):
                j.verified_exclusion_inputs(self.root, temp, env, source)

    def test_corrupted_readback_and_wrong_key_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            env, source = self.prepare(temp)
            with self.assertRaisesRegex(ValueError, "authentication failed"):
                j.verified_exclusion_inputs(self.root, temp, dict(env,V2_ARCHIVE_PASSPHRASE="wrong-key-for-test"), source)
            file = temp / j.INPUT_READBACK_DIR / "DEDUP_ARCHIVE.enc"
            file.write_bytes(file.read_bytes() + b"x")
            with self.assertRaisesRegex(ValueError, "readback mismatch"):
                j.verified_exclusion_inputs(self.root, temp, env, source)

    def test_valid_encryption_of_incomplete_snapshot_still_rejected(self):
        from v2.secure_archive import encrypt
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            env, source = self.prepare(temp)
            doc, _, _ = j.snapshot_documents(self.root)["DEDUP_ARCHIVE"]
            doc["entries"].pop(next(iter(doc["entries"])))
            blob = encrypt(j.encode_report(doc), self.secret)
            for folder in (j.INPUT_ARTIFACT_DIR, j.INPUT_READBACK_DIR):
                path = temp / folder
                (path / "DEDUP_ARCHIVE.enc").write_bytes(blob)
                manifest = json.loads((path / "manifest.json").read_bytes())
                manifest["archives"]["DEDUP_ARCHIVE"]["sha256"] = j.policy.digest(blob)
                (path / "manifest.json").write_bytes(j.encode_report(manifest))
            with self.assertRaisesRegex(ValueError,"snapshot mismatch"):
                j.verified_exclusion_inputs(self.root, temp, env, source)

    def test_no_snapshot_reconstruction_when_source_modified(self):
        from v2.package8_repository_inputs import SNAPSHOTS
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            file = root / SNAPSHOTS[0][0]
            file.parent.mkdir(parents=True)
            file.write_bytes(b"#EXTM3U\n")
            with self.assertRaises(ValueError):
                j.snapshot_documents(root)

if __name__=="__main__":
    unittest.main()
