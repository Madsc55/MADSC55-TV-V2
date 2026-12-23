"""Offline repository-wide inventory of legacy discovery CLI candidates.

Static regression, not a proof of arbitrary Python control flow or live acceptance.
Unknown discovery-like CLI names fail closed for review; adapter functions remain
available for offline fixtures. No entrypoint is executed by the inventory.
"""
import ast
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARDED = {
    "v2/" + name + ".py" for name in (
        "owner_turkic_live", "github_source_discovery",
        "federated_m3u_source_discovery", "official_sites_discovery",
        "youtube_discovery", "discovery_34_live_contract",
        "full_autonomous_pipeline", "discovery_34", "discover", "rediscover_historical_candidates",
    )
}
RETIRED = {"v2/turkish_discovery.py", "v2/import_all_available_candidates.py"}
# These are source adapters, reports, or separate proposal helpers; not a claim
# that their callable APIs have been independently security-certified.
REVIEW_ONLY = {
    "v2/" + name + ".py" for name in (
        "discovery_34_integrate", "discovery_archive_readiness",
        "discovery_metadata_queue",
        "package7_manual_discovery", "source_setup_metadata_search",
        "restore_discovery_queue",  # Existing encrypted artifact retrieval, not discovery.
    )
}

def functions(tree):
    return {node.name: node for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}

def calls(node, name):
    return [n for n in ast.walk(node) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name) and n.func.id == name]

class LegacyEntrypointRegression(unittest.TestCase):
    def test_inventory_and_central_guard(self):
        paths = subprocess.check_output(
            ["git", "ls-files", "-z", "--", "*.py"], cwd=ROOT
        ).decode().split("\0")
        seen = set()
        unknown = []
        for path in filter(None, paths):
            if Path(path).name.startswith("test_"):
                continue
            tree = ast.parse((ROOT / path).read_text(encoding="utf-8-sig"))
            main = functions(tree).get("main")
            if path in GUARDED | RETIRED:
                seen.add(path)
                self.assertIsNotNone(main, path)
                if path in RETIRED:
                    body = main.body
                    self.assertEqual(len(body), 1, path)
                    self.assertIsInstance(body[0], ast.Raise, path)
                    self.assertEqual(body[0].exc.func.id, "SystemExit", path)
                    continue
                guard = calls(main, "require_owner_context")
                self.assertTrue(guard, path)
                imports = [n for n in ast.walk(main)
                           if isinstance(n, ast.ImportFrom)
                           and n.module == "v2.package7_manual_discovery"
                           and any(a.name == "require_owner_context" and a.asname is None
                                   for a in n.names)]
                self.assertTrue(imports, path)
                if path not in {"v2/discover.py", "v2/discovery_34.py"}:
                    first = next(n for n in main.body if not isinstance(
                        n, (ast.Import, ast.ImportFrom)))
                    self.assertIsInstance(first, ast.Expr, path)
                    self.assertIn(first.value, guard, path)
            elif path == "v2/package8_live_discovery.py":
                seen.add(path)
                self.assertIsNotNone(main)
                run = functions(tree)["run"]
                self.assertTrue(calls(main, "run"))
                self.assertEqual(run.body[0].value.func.id, "require_context")
            elif main and re.search(r"discover|autonomous|import_all_available",
                                    Path(path).stem) and path not in REVIEW_ONLY:
                unknown.append(path)
        self.assertEqual(seen, GUARDED | RETIRED | {"v2/package8_live_discovery.py"})
        self.assertFalse(unknown, "Unreviewed discovery entrypoints: " + repr(unknown))

    def test_current_owner_hold_rejects_even_valid_dispatch(self):
        import json
        from v2.package7_manual_discovery import require_owner_context
        state = json.loads((ROOT / "v2/tasks/state.json").read_text())
        env = dict(GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_REF="refs/heads/main",
                   GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",
                   GITHUB_ACTOR="Madsc55", GITHUB_TRIGGERING_ACTOR="Madsc55")
        with self.assertRaisesRegex(ValueError, "hold"):
            require_owner_context(env, state)


    def test_registered_legacy_cli_owner_hold_without_network(self):
        import importlib
        from unittest.mock import patch
        env = dict(GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_REF="refs/heads/main",
                   GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",
                   GITHUB_ACTOR="Madsc55", GITHUB_TRIGGERING_ACTOR="Madsc55")
        for path in sorted(GUARDED):
            # Two argument-parsing entrypoints have separate static ordering tests.
            if path in {"v2/discover.py", "v2/discovery_34.py"}:
                continue
            with self.subTest(path=path):
                module=importlib.import_module(path[:-3].replace("/","."))
                with patch.dict("os.environ",env,clear=True), patch("socket.socket.connect",side_effect=AssertionError("Network forbidden")), patch("socket.getaddrinfo",side_effect=AssertionError("Network forbidden")):
                    with self.assertRaises((ValueError,SystemExit)):
                        module.main()

class CallableProductionHoldIntegration(unittest.TestCase):
    def test_registered_production_routes_and_common_filter_contracts(self):
        import json
        import tempfile
        from unittest.mock import patch, Mock
        from v2 import package7_manual_discovery as manual
        from v2 import package7_production_proposal as proposal
        from v2 import package3_common_engine as common
        from v2.test_package3_common_engine import CommonEngineTests
        state = json.loads((ROOT / "v2/tasks/state.json").read_text())
        env = dict(GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_REF="refs/heads/main",
                   GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",
                   GITHUB_ACTOR="Madsc55", GITHUB_TRIGGERING_ACTOR="Madsc55")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "v2/tasks").mkdir(parents=True)
            (root / "v2/tasks/state.json").write_text(json.dumps(state))
            reader = Mock(side_effect=AssertionError("Unexpected network access"))
            with patch.object(manual, "archive_inputs", side_effect=AssertionError("Unexpected archive access")), patch("v2.package8_repository_inputs.sealed_runtime_inputs", side_effect=AssertionError("Unexpected archive access")), patch("socket.socket.connect", side_effect=AssertionError("Unexpected network access")):
                for route in (lambda: manual.run(root, env),
                              lambda: common.production_snapshot(root, env, deleted=None, dedup=None, reader=reader),
                              lambda: proposal.prepare(root, env),
                              lambda: proposal.publish(root, env)):
                    with self.assertRaisesRegex(ValueError, "hold"):
                        route()
            reader.assert_not_called()
        # Exercise the shared pool and missing-input guards using existing synthetic fixtures.
        # This is bounded coverage, not a proof of arbitrary Python call graphs.
        from v2.test_package6_setup_security import PackageSixTests
        suite = unittest.TestSuite()
        for cls, names in (
            (CommonEngineTests, ("test_all_fixed_catalogue_adapters_share_filtered_pool",
                                 "test_common_metadata_routes_all_held_before_io",
                                 "test_missing_archive_before_io", "test_missing_backup_before_io")),
            (PackageSixTests, ("test_candidate_archive_and_duplicate_guard",
                              "test_independent_inventory_guard")),
        ):
            for name in names:
                suite.addTest(cls(name))
        result = unittest.TestResult()
        suite.run(result)
        self.assertTrue(result.wasSuccessful(), repr(result.errors + result.failures))



class StaticProductionCallPaths(unittest.TestCase):
    """Check direct call ordering on the registered discovery/admission boundaries.

    Metadata-only and retired routes are covered by LegacyEntrypointRegression.
    This is deliberately not a general dynamic Python call-graph proof.
    """
    def node(self, module, name):
        return functions(ast.parse((ROOT / "v2" / (module + ".py")).read_text(encoding="utf-8-sig")))[name]

    def ordered(self, module, name, *names):
        node = self.node(module, name)
        previous = -1
        for target in names:
            found = calls(node, target)
            self.assertTrue(found, (module, name, target))
            line = min(n.lineno for n in found)
            self.assertGreater(line, previous, (module, name, target))
            previous = line

    def test_registered_source_and_publication_paths(self):
        self.ordered("package8_live_discovery", "run", "require_context", "archive_inputs", "verified_decision_blob", "configured_rights", "load_independent_source_evidence", "run_catalogues", "review_stream")
        self.ordered("package8_repository_inputs", "sealed_runtime_inputs", "repository_inputs", "archive_inputs", "archive_coverage", "verified_decision_blob")
        self.ordered("package7_manual_discovery", "run", "require_owner_context", "sealed_runtime_inputs", "production_snapshot")
        self.ordered("package3_common_engine", "production_snapshot", "require_owner_context", "sealed_runtime_inputs", "run_catalogues", "atomic_write")
        self.ordered("package3_common_engine", "run_catalogues", "authenticated_blocks", "parse_inventory", "candidate_pool")
        self.ordered("package7_production_proposal", "prepare", "require_owner_context", "sealed_runtime_inputs", "authenticated_blocks", "collect", "guarded_inventory_candidates", "append_verified")
        self.ordered("package7_production_proposal", "publish", "require_owner_context", "sealed_runtime_inputs", "verify_setup_inventory", "authenticated_blocks", "preflight_proposal")
        self.ordered("package8_workflow", "preflight", "require_owner_context", "sealed_runtime_inputs", "configured_rights")
        self.ordered("paket_c_global_dispatch", "run", "require_context", "sealed_runtime_inputs", "authenticated_blocks", "candidate_pool")
        self.ordered("package3_common_engine", "prepare_owner_publication", "require_owner", "guarded_inventory_candidates", "publish")
        self.ordered("package6_setup_security", "guarded_inventory_candidates", "parse_exclusion_inventory", "guarded_candidates")
        self.ordered("package6_setup_security", "guarded_candidates", "authenticated_blocks", "normalized_url", "verified")
        self.ordered("discover", "main", "require_owner_context", "authenticated_blocks", "parse_exclusion_inventory", "read_catalogue", "candidate_pool")
        self.ordered("owner_turkic_live", "main", "require_owner_context", "authenticated_blocks", "run")
        self.ordered("rediscover_historical_candidates", "main", "require_owner_context", "authenticated_blocks", "parse_exclusion_inventory", "fetch", "candidate_pool")

    def test_common_candidate_pool_inputs_are_explicit(self):
        for module, name in (("discover", "main"), ("package3_common_engine", "run_catalogues")):
            for call in calls(self.node(module, name), "candidate_pool"):
                keywords = {kw.arg for kw in call.keywords}
                self.assertTrue({"blocked", "backup_text"} <= keywords, (module, name))
        node = self.node("package3_common_engine", "run_catalogues")
        pool = calls(node, "candidate_pool")[0]
        blocked = next(kw.value for kw in pool.keywords if kw.arg == "blocked")
        self.assertIsInstance(blocked, ast.BinOp)
        self.assertIsInstance(blocked.op, ast.BitOr)
        self.assertEqual({blocked.left.id, blocked.right.id}, {"blocked", "rejected"})


if __name__ == "__main__":
    unittest.main()


class SetupHoldRegression(unittest.TestCase):
    def test_registered_legacy_media_cli_first_guard(self):
        names=("stream_probe","full_playlist_av_decode","full_playlist_url_audit",
               "turkish_stream_probe","turkish_stream_decode","turkish_tv_health",
               "turkish_stream_review","turkish_media_sample_capture","audit_yedekler_av",
               "all_source_playback","turkish_sample_review",
               "ibo_495_yedekler_av_audit",
               "turkish_stream_catalog","spoken_language_sample_review","paket_c_global_dispatch","stage2_unified_runner")
        for name in names:
            tree=ast.parse((ROOT/"v2"/(name+".py")).read_text())
            node=functions(tree)["run" if name in {"spoken_language_sample_review","paket_c_global_dispatch"} else "main"]
            first=next(n for n in node.body if not isinstance(n,(ast.Import,ast.ImportFrom)))
            self.assertIsInstance(first,ast.Expr,name)
            self.assertEqual(first.value.func.id,"require_setup_release",name)

    def test_retired_unpinned_legacy_decoder_never_spawns(self):
        from unittest.mock import patch
        from v2 import verify_legacy_7650_queue as legacy
        with patch("subprocess.run",side_effect=AssertionError("decoder forbidden")):
            with self.assertRaises(ValueError):
                legacy.probe("https://example.invalid/a",1)
            with self.assertRaises(SystemExit):
                legacy.main()

    def test_self_test_modes_preserved_before_live_hold(self):
        for name in ("yedekler_quality_review","yedekler_reason_audit","yedekler_targeted_recheck","yedekler_deep_review","yedekler_av_20261124"):
            node=functions(ast.parse((ROOT/"v2"/(name+".py")).read_text()))["main"]
            guard=calls(node,"require_setup_release")
            self.assertEqual(len(guard),1,name)
            self.assertGreater(guard[0].lineno,min(n.lineno for n in ast.walk(node) if isinstance(n,ast.Return)),name)

    def test_current_ledger_rejects_all_real_operations_before_network(self):
        import importlib
        from unittest.mock import patch
        from v2.setup_scope_guard import require_setup_release
        for op in ("media","discovery","physical"):
            with self.assertRaisesRegex(ValueError,"hold"):
                require_setup_release(op)
        with patch("socket.getaddrinfo",side_effect=AssertionError("network forbidden")),patch("socket.socket.connect",side_effect=AssertionError("network forbidden")):
            for name in ("stream_probe","turkish_stream_catalog","full_playlist_url_audit","audit_yedekler_av"):
                with self.subTest(name=name),self.assertRaisesRegex(ValueError,"hold"):
                    importlib.import_module("v2."+name).main()
        with patch("sys.argv",["engine","--request","does-not-exist.json","--apply"]):
            from v2.channel_command_engine import run_cli
            with self.assertRaisesRegex(ValueError,"hold"):
                run_cli()
