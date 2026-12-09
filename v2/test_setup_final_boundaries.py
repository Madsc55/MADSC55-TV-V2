import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from v2.source_setup_special import search_request,validate_search_response,directory_contract
from v2.package5_archive_ibo import restore_archive_pair,verify_archive
from v2.private_source_clients import KINDS
from v2.ibo_import_visibility_audit import compare_import_payload

class SetupFinalBoundaryTests(unittest.TestCase):
    def test_api_malformed_inputs(self):
        for value in (None,123,"https://example.invalid/\n","https://example.invalid\\"):
            with self.assertRaises(ValueError):
                search_request("searxng",approved_instance=value)
        for value in (None,123,"https://example.invalid/\n"):
            with self.assertRaises(ValueError):
                validate_search_response("brave-search",{"web":{"results":[{"url":value}]}})
        row=dict(id="fixture",scope="TR",kind="m3u",url=None)
        with self.assertRaises(ValueError):
            directory_contract(row,{"fixture":row})

    def test_archive_symlink_refused_before_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            sources,copies,expected={},{},{}
            for kind in KINDS:
                source=root/(kind+".source")
                source.write_bytes(b"fixture")
                copy=root/(kind+".copy")
                copy.symlink_to(source)
                sources[kind]=source
                copies[kind]=copy
                expected[kind]="a"*64
            with patch("v2.package5_archive_ibo._read_regular_bounded",side_effect=AssertionError("unexpected read")):
                with self.assertRaises(ValueError):
                    restore_archive_pair(sources,copies,expected,root/"out","fixture")
            self.assertFalse((root/"out").exists())
        with self.assertRaises(ValueError):
            verify_archive("DEDUP_ARCHIVE",b"x",None,"fixture")

    def test_ibo_malformed_observation(self):
        for canonical,imported,observation in ((None,b"x",{}),(b"x",b"x",None),(b"x",b"",{})):
            with self.assertRaises(ValueError):
                compare_import_payload(canonical,imported,observation)
