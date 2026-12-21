import datetime as dt
import io
import json
import zipfile
import tempfile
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
    def test_exact_main_schedule_hold(self):
        self.assertEqual(j.source_from_env(ENV,Path("."),command=command)["head_sha"],SHA)
        for key,value in (("GITHUB_REF","refs/heads/dev"),("GITHUB_EVENT_NAME","pull_request"),
                ("GITHUB_RUN_ATTEMPT","2"),("STREAM_HEALTH_DRY_RUN_ENABLED","false"),
                ("GITHUB_SHA","b"*40),("GITHUB_REPOSITORY","other/repo")):
            with self.assertRaises(ValueError):
                j.source_from_env(dict(ENV,**{key:value}),Path("."),command=command)
        with self.assertRaisesRegex(ValueError,"Tracked"):
            j.source_from_env(ENV,Path("."),command=lambda args,**kw:SHA if args[1]=="rev-parse" else " M file")
    def test_missing_storage_never_configuration_default(self):
        self.assertIsNone(j.configured_store({}))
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

    def test_missing_history_key_stops_before_io(self):
        with patch.object(j,"read_daily") as read:
            with self.assertRaises(ValueError):
                j.archive_job(Path("."),Path("."),{})
            read.assert_not_called()

if __name__=="__main__":
    unittest.main()
