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
        "full_autonomous_pipeline", "discovery_34", "discover",
    )
}
RETIRED = {"v2/turkish_discovery.py", "v2/import_all_available_candidates.py"}
# These are source adapters, reports, or separate proposal helpers; not a claim
# that their callable APIs have been independently security-certified.
REVIEW_ONLY = {
    "v2/" + name + ".py" for name in (
        "discovery_34_integrate", "discovery_archive_readiness",
        "discovery_metadata_queue", "rediscover_historical_candidates",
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
            elif main and re.search(r"discover|autonomous|import_all_available",
                                    Path(path).stem) and path not in REVIEW_ONLY:
                unknown.append(path)
        self.assertEqual(seen, GUARDED | RETIRED)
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
            with patch.object(manual, "archive_inputs", side_effect=AssertionError("Unexpected archive access")), patch.object(proposal, "archive_inputs", side_effect=AssertionError("Unexpected archive access")), patch("socket.socket.connect", side_effect=AssertionError("Unexpected network access")):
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


if __name__ == "__main__":
    unittest.main()
