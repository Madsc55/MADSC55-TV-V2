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
if __name__=="__main__":
    unittest.main()
