#!/usr/bin/env python3
"""Fail-closed checked-in main Actions audit. Does not verify server rulesets."""
from pathlib import Path
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
# Direct script invocation must resolve the repository package as well.
import sys
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
WORKFLOWS=ROOT/".github/workflows"
EXPECTED_BLOB="165c726cd9211f9f51c31f1c718e0911bab79e1b"
ORIGINAL_FILES=frozenset("""
alphabetize-yeni-turk.yml backups-logo-audit.yml full-turkish-backups-audit.yml
ibo-real-scan.yml import-backup-candidates.yml move-turkish-backups.yml
repair-playlist-grouping.yml sort-backups-enrich-logos.yml
turkish-backup-identity-audit.yml turkish-backups-fifth-audit.yml
turkish-backups-fourth-audit.yml turkish-backups-second-pass.yml
turkish-backups-third-pass.yml turkish-category-audit.yml
v2-batched-playback.yml v2-bruksel-logo-png.yml v2-epg.yml
v2-full-decoder.yml v2-github-source-discovery.yml v2-historical-recovery.yml
v2-ibo-parity.yml v2-logo-backup.yml v2-official-sites.yml
v2-offline-inventory.yml v2-one-shot-final-contract.yml
v2-ordered-preflight.yml v2-playlist-safety.yml v2-postscan-triage.yml
v2-promote-yedekler.yml v2-public-source-audit.yml
v2-real-iptv-scan.yml v2-spoken-language-existing-snapshot.yml
v2-turkish-stream-catalog.yml v2-turkish-stream-decode.yml
v2-turkish-stream-probe.yml v2-turkish-stream-review.yml
v2-turkish-tv-health.yml v2-world-discovery.yml
v2-yedekler-logos.yml v2-youtube-discovery.yml v2-yedekler-av-audit.yml v2-yedekler-result-reconcile.yml
""".split())
WRITER_SUSPENDED=frozenset("""
alphabetize-yeni-turk.yml backups-logo-audit.yml full-turkish-backups-audit.yml
ibo-real-scan.yml import-backup-candidates.yml move-turkish-backups.yml
repair-playlist-grouping.yml sort-backups-enrich-logos.yml
turkish-backup-identity-audit.yml turkish-backups-fifth-audit.yml
turkish-backups-fourth-audit.yml turkish-backups-second-pass.yml
turkish-backups-third-pass.yml turkish-category-audit.yml
v2-bruksel-logo-png.yml v2-epg.yml v2-logo-backup.yml
v2-promote-yedekler.yml v2-yedekler-logos.yml
""".split())
GATE="v2-main-production-safety-gate.yml"
OFFLINE="ibo-single-playlist-transfer-offline.yml"
HISTORICAL_AUDIT="issue-489-historical-audit.yml"
OFFLINE_CI="ci.yml"
PASS1="run_pass1_cleanup.yml"
HEALTH_REPORT="update_main_playlist.yml"
PARTS_BUILD="build_playlist_from_parts.yml"
SAFETY="v2-playlist-safety.yml"
STAGING="madsc/v2-production-actions-lock-20261103"
MUTATION=re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?(?:push|add|commit)\b", re.I)
PERSISTED=re.compile(r"persist-credentials\s*:\s*(?:true|yes)\b",re.I)

def mapping(v):
    return v if isinstance(v,dict) else {}

def legacy_owner_dispatch(doc,events,job,token):
    """Historical branch writers must not start on generic dispatch/rerun."""
    dispatch=mapping(events.get("workflow_dispatch"))
    inputs=mapping(dispatch.get("inputs"))
    confirmation=mapping(inputs.get("confirmation"))
    expected=(
        "github.event_name == 'workflow_dispatch' && github.repository == 'Madsc55/MADSC55-TV-V2' && "
        "github.actor == 'Madsc55' && github.triggering_actor == 'Madsc55' && "
        "github.ref_type == 'branch' && github.ref_name == 'main' && github.run_attempt == 1 && "
        f"inputs.confirmation == '{token}'")
    condition=mapping(mapping(doc.get("jobs")).get(job)).get("if")
    return (set(dispatch)=={"inputs"} and set(inputs)=={"confirmation"}
            and set(confirmation)=={"description","type","required"}
            and confirmation.get("type")=="string" and confirmation.get("required")=="true"
            and isinstance(condition,str) and " ".join(condition.split())==expected)


def audit_one(filename,source):
    if filename == "v2-step7-existing-health.yml":
        return [] if hashlib.sha256(source.encode("utf-8")).hexdigest() == "b0bc09641b904372e38f3bf063c9dc3281f68aeaf6b8a5e5a1ea7abf2c0087df" else ["STEP7_EXISTING_HEALTH_SCOPE_CHANGED"]
    if filename == "owner-chat-preview.yml":
        return [] if hashlib.sha256(source.encode("utf-8")).hexdigest() == "a5200cab4be0d48d35bcf2047966d140fde593a3ca448b075ce17f663d0b9161" else ["OWNER_CHAT_PREVIEW_SCOPE_CHANGED"]
    # Only the exact OWNER-released, read-only daily observation workflow
    # is admitted. No general cron exception and no move/publisher workflow.
    if filename == "stream-health-monitor.yml":
        return [] if hashlib.sha256(source.encode("utf-8")).hexdigest() == "5b4300bcee696ab01cd2009c25a8422d782d8a3badb84e003b9c0aacde83ab64" else ["STREAM_HEALTH_WORKFLOW_NOT_ACTIVATED"]
    if filename in {"stream-health-move-pr.yml", "stream-health-move.yml"}:
        return ["STREAM_HEALTH_WORKFLOW_NOT_ACTIVATED"]
    if filename == "paket-b-audit-bridge.yml":
        # Exact reviewed OWNER-only dispatch metadata export; no repository publication.
        expected = 'name: Paket B audit bridge (OWNER proposal)\non:\n  pull_request:\n    branches: [main]\n    paths: [\'scripts/apply_owner_manifest.py\', \'v2/owner_command_queue.json\', \'.github/workflows/paket-b-audit-bridge.yml\', \'scripts/run_paket_b_bridge.py\', \'tests/test_paket_b_bridge.py\', \'v2/owner_universal_engine.py\', \'tests/test_owner_universal_engine.py\', \'v2/tasks/PAKET_B_AUDIT.json\', \'v2/tasks/PAKET_B_AUTHORIZATION.json\']\n  push:\n    branches: [main, dev/paket-b-auto-trigger]\n    paths: [\'.github/workflows/paket-b-audit-bridge.yml\', \'scripts/run_paket_b_bridge.py\', \'tests/test_paket_b_bridge.py\', \'v2/owner_universal_engine.py\', \'tests/test_owner_universal_engine.py\', \'v2/tasks/PAKET_B_AUDIT.json\', \'v2/tasks/PAKET_B_AUTHORIZATION.json\']\n  workflow_dispatch:\n    inputs:\n      mode:\n        description: Operation\n        type: choice\n        options: [audit, apply_quarantine_139, owner_dry_run, apply_measured_metadata]\n        default: audit\n        required: true\n      artifact_id:\n        description: Approved audit artifact ID (fixed for this request)\n        type: string\n        default: \'16681418599\'\n        required: true\n      audit_run_id:\n        description: Measured metadata audit run ID\n        type: string\n        default: \'49224800637\'\n        required: true\n      owner_approved:\n        description: OWNER approval for measured metadata\n        type: boolean\n        default: true\n        required: true\npermissions:\n  contents: read\n  actions: read\nconcurrency:\n  group: paket-b-audit-bridge\n  cancel-in-progress: false\njobs:\n  offline-bridge-tests:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - name: Run isolated bridge tests\n        run: |\n          python -m pip install -r v2/requirements-production-runtime.txt\n          PYTHONPATH=v2:. python -m unittest discover -s tests -p test_paket_b_bridge.py\n          PYTHONPATH=v2:. python -m unittest discover -s tests -p test_owner_universal_engine.py\n          git diff --exit-code\n  current-turkish-audit:\n    if: false && github.repository == \'Madsc55/MADSC55-TV-V2\' && github.actor == \'Madsc55\' && github.triggering_actor == \'Madsc55\' && github.ref == \'refs/heads/main\' && (github.event_name == \'push\' || (github.event_name == \'workflow_dispatch\' && inputs.mode == \'audit\'))\n    needs: offline-bridge-tests\n    runs-on: ubuntu-24.04\n    timeout-minutes: 350\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - name: Install existing bounded AV decoder\n        run: |\n          set -euo pipefail\n          sudo apt-get update\n          sudo apt-get install -y ffmpeg\n          python -m pip install -r v2/requirements-production-runtime.txt\n      - uses: actions/download-artifact@v4\n        with:\n          name: v2-497-existing-audit-preview\n          run-id: 44842556117\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/package7-locked\n      - name: Audit current Turkish groups and prepare reversible quarantine proposals\n        env:\n          DELETED_BROKEN_ARCHIVE_B64: ${{ secrets.DELETED_BROKEN_ARCHIVE_B64 }}\n          DEDUP_ARCHIVE_B64: ${{ secrets.DEDUP_ARCHIVE_B64 }}\n          V2_ARCHIVE_PASSPHRASE: ${{ secrets.V2_ARCHIVE_PASSPHRASE }}\n          DELETED_BROKEN_ARCHIVE_SHA256: ${{ secrets.DELETED_BROKEN_ARCHIVE_SHA256 }}\n          DEDUP_ARCHIVE_SHA256: ${{ secrets.DEDUP_ARCHIVE_SHA256 }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python - <<\'PY\'\n          import json, os\n          from collections import Counter, defaultdict\n          from concurrent.futures import ThreadPoolExecutor\n          from pathlib import Path\n          from v2.active_target_tv_audit import (\n              require_manual, attempts, scoped_probe, get_local_ffmpeg,\n              quarantine_decision, current_audit_exclusions,\n              full_owner_inventory, owner_record_sample_status,\n              owner_diagnostic_probe, owner_diagnostic_decision\n          )\n          from v2.playlist_parts_manager import PLAYLIST, ROOT, split_records, category, checksum\n          from v2.channel_command_engine import record_url\n          from v2.discover import entries, excluded_claim, turkish_candidate\n          from v2.owner_metadata_filter import excluded_record\n          from v2.ibo_import_visibility_audit import record_fields\n          from v2.shared_url_identity import normalized_url, url_hashes\n          from v2.package_a_transaction import protected_group\n          from v2.final_ibo_identity_audit import reconcile_scope\n          from v2.package6_setup_security import playlist_integrity\n          # The live audit is OWNER-only on MAIN, including its existing holds.\n          env = dict(os.environ)\n          if env["GITHUB_EVENT_NAME"] == "push":\n              env["V2_PRIORITY79_MAIN"] = "1"\n          from v2.setup_scope_guard import require_setup_release\n          require_setup_release("media",root=ROOT)\n          require_manual(env, json.loads((ROOT/"v2/tasks/state.json").read_text()))\n          playlist_integrity(ROOT)\n          raw = PLAYLIST.read_bytes()\n          base = checksum(raw)\n          if not get_local_ffmpeg():\n              raise ValueError("FFmpeg required")\n          blocked, archive_complete = current_audit_exclusions(\n              ROOT, env, Path(os.environ["RUNNER_TEMP"]), allow_empty_archive=True)\n          if not archive_complete:\n              print("Encrypted archive unavailable: diagnostic-only audit; quarantine disabled")\n          selected, deferred = full_owner_inventory(raw, blocked)\n          skipped = Counter(r["status"] for r in deferred)\n          def inspect(pair):\n              identity, rows = pair\n              result = attempts(rows[0]["url"], blocked, owner_diagnostic_probe)\n              decisions = []\n              for row in rows:\n                  status = owner_record_sample_status(result, row["program_number"])\n                  decision = owner_diagnostic_decision(row, status, archive_complete)\n                  decisions.append(dict(position=row["position"],\n                      record_sha256=row["record_sha256"],\n                      original_category=row["original_category"],\n                      target_metadata_hint=row["target_metadata_hint"],\n                      archive_overlap=row["archive_overlap"],\n                      status=status, decision=decision))\n              return dict(url_sha256=checksum(identity.encode()),\n                          status=result["status"], records=decisions,\n                          attempts=result["attempts"])\n          with ThreadPoolExecutor(max_workers=4) as pool:\n              results = list(pool.map(inspect, sorted(selected.items())))\n          report = dict(playlist_sha256=base, results=results, skipped=dict(skipped),\n                        archive_complete=archive_complete,\n                        diagnostic_only=not archive_complete,\n                        status_counts=dict(Counter(r["status"] for g in results for r in g["records"])),\n                        deferred=deferred,\n                        owner_scope_records=sum(map(len, selected.values()))+len(deferred),\n                        selected_records=sum(map(len, selected.values())),\n                        proposed_quarantine=sum(r["decision"]["action"]=="QUARANTINE"\n                            for g in results for r in g["records"]),\n                        ibo693=reconcile_scope(raw, base), playlist_modified=False,\n                        device_verified=False, automatic_removal_allowed=False)\n          if PLAYLIST.read_bytes() != raw:\n              raise ValueError("Playlist changed during audit")\n          with (Path(os.environ["RUNNER_TEMP"])/"paket-b-current-audit.json").open("x", encoding="utf-8") as handle:\n              json.dump(report, handle, ensure_ascii=False, indent=2)\n          print("OWNER scope records:", report["owner_scope_records"])\n          print("Selected records:", report["selected_records"])\n          print("Status counts:", report["status_counts"])\n          print("Authenticated archive complete:", archive_complete)\n          print("Quarantine proposals:", report["proposed_quarantine"])\n          print("Skipped:", dict(skipped))\n          PY\n      - name: Verify repository unchanged\n        if: always()\n        run: git diff --exit-code && git diff --cached --exit-code && test -z "$(git status --porcelain --untracked-files=no)"\n      - uses: actions/upload-artifact@v4\n        if: success()\n        with:\n          name: paket-b-current-audit\n          path: ${{ runner.temp }}/paket-b-current-audit.json\n          if-no-files-found: error\n          retention-days: 7\n  quarantine-preview:\n    if: github.event_name == \'pull_request\' && github.repository == \'Madsc55/MADSC55-TV-V2\' && github.actor == \'Madsc55\' && github.event.pull_request.head.repo.full_name == \'Madsc55/MADSC55-TV-V2\' && github.head_ref == \'dev/paket-b-quarantine-139\'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - uses: actions/download-artifact@v4\n        with:\n          name: paket-b-current-audit\n          run-id: 49124334185\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/owner-quarantine-report\n      - name: Validate and prepare local OWNER quarantine preview\n        run: |\n          set -euo pipefail\n          umask 077\n          python -m pip install -r v2/requirements-production-runtime.txt\n          PYTHONPATH=v2:. python scripts/apply_owner_manifest.py --audit "$RUNNER_TEMP/owner-quarantine-report/paket-b-current-audit.json"\n          PYTHONPATH=v2:. python -c \'from v2.package6_setup_security import playlist_integrity; from pathlib import Path; print(playlist_integrity(Path.cwd()))\'\n          git diff --exit-code -- v2/playlists/parts/0015.m3u v2/playlists/parts/0016.m3u v2/playlists/parts/0017.m3u v2/playlists/parts/0018.m3u v2/playlists/parts/0019.m3u v2/playlists/parts/0020.m3u v2/playlists/parts/0021.m3u\n          git diff --name-only\n  quarantine-export:\n    if: github.event_name == \'workflow_dispatch\' && github.repository == \'Madsc55/MADSC55-TV-V2\' && github.actor == \'Madsc55\' && github.triggering_actor == \'Madsc55\' && github.ref == \'refs/heads/main\' && inputs.mode == \'apply_quarantine_139\'\n    needs: offline-bridge-tests\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - name: Require exact OWNER-approved artifact\n        env:\n          REQUESTED_ARTIFACT: ${{ inputs.artifact_id }}\n        run: test "$REQUESTED_ARTIFACT" = \'16681418599\'\n      - uses: actions/download-artifact@v4\n        with:\n          name: paket-b-current-audit\n          run-id: 49124334185\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/owner-quarantine-report\n      - name: Prepare and verify 139 reversible transfers\n        run: |\n          set -euo pipefail\n          umask 077\n          python -m pip install -r v2/requirements-production-runtime.txt\n          PYTHONPATH=v2:. python scripts/apply_owner_manifest.py --audit "$RUNNER_TEMP/owner-quarantine-report/paket-b-current-audit.json"\n          PYTHONPATH=v2:. python - <<\'PY\'\n          import json, os, shutil\n          from pathlib import Path\n          from scripts import apply_owner_manifest as owner\n          from v2.package6_setup_security import playlist_integrity\n          root = Path.cwd()\n          result = playlist_integrity(root)\n          raw = (root / owner.PLAY).read_bytes()\n          rows = owner.split(raw)[1]\n          moved = sum(owner.logical(r).decode()=="⚠️ ÇALIŞMAYANLAR" for r in rows)\n          receipt = json.loads((root / "v2/ibo_authorized_change.json").read_text())\n          if len(rows)!=18412 or result["parts"]!=22 or moved!=139:\n              raise ValueError("Unexpected output inventory")\n          if receipt["result_sha256"]!=owner.digest(raw) or len(receipt["command"]["commands"])!=139:\n              raise ValueError("Missing or inconsistent OWNER restoration receipt")\n          out = Path(os.environ["RUNNER_TEMP"]) / "paket-b-quarantined-output"\n          out.mkdir()\n          shutil.copy2(root / owner.PLAY, out / owner.PLAY)\n          for rel in ("v2/playlists/parts",):\n              shutil.copytree(root / rel, out / rel)\n          for rel in ("v2/ibo_authorized_change.json", "v2/owner_cleanup_protection.json", "v2/owner_command_queue.json"):\n              shutil.copy2(root / rel, out / rel)\n          print("Quarantined records:", moved)\n          print(result)\n          PY\n          git diff --exit-code -- v2/playlists/parts/0015.m3u v2/playlists/parts/0016.m3u v2/playlists/parts/0017.m3u v2/playlists/parts/0018.m3u v2/playlists/parts/0019.m3u v2/playlists/parts/0020.m3u v2/playlists/parts/0021.m3u\n          python - <<\'PY\'\n          import subprocess\n          allowed = {"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8", "v2/ibo_authorized_change.json", "v2/owner_cleanup_protection.json", "v2/owner_command_queue.json", "v2/playlists/parts/manifest.json"}\n          allowed.update("v2/playlists/parts/%04d.m3u" % n for n in range(15))\n          changed = set(subprocess.check_output(["git","diff","--name-only"],text=True).splitlines())\n          if not changed <= allowed:\n              raise ValueError("Unexpected tracked changes")\n          PY\n      - uses: actions/upload-artifact@v4\n        if: success()\n        with:\n          name: paket-b-quarantined-output\n          path: ${{ runner.temp }}/paket-b-quarantined-output/\n          if-no-files-found: error\n          retention-days: 7\n  owner-dry-run:\n    if: github.event_name == \'workflow_dispatch\' && github.repository == \'Madsc55/MADSC55-TV-V2\' && github.actor == \'Madsc55\' && github.triggering_actor == \'Madsc55\' && github.ref == \'refs/heads/main\' && inputs.mode == \'owner_dry_run\'\n    needs: offline-bridge-tests\n    runs-on: ubuntu-24.04\n    timeout-minutes: 10\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - name: Validate revision-bound OWNER plan without writing\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python scripts/apply_owner_manifest.py --dry-run > "$RUNNER_TEMP/owner-dry-run.json"\n          git diff --exit-code\n      - uses: actions/upload-artifact@v4\n        with:\n          name: owner-universal-dry-run\n          path: ${{ runner.temp }}/owner-dry-run.json\n          if-no-files-found: error\n          retention-days: 7\n\n  measured-metadata-export:\n    if: github.event_name == \'workflow_dispatch\' && github.repository == \'Madsc55/MADSC55-TV-V2\' && github.actor == \'Madsc55\' && github.triggering_actor == \'Madsc55\' && github.ref == \'refs/heads/main\' && inputs.mode == \'apply_measured_metadata\' && inputs.owner_approved == true\n    needs: offline-bridge-tests\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - name: Require pinned OWNER audit\n        env:\n          REQUESTED_RUN: ${{ inputs.audit_run_id }}\n        run: test "$REQUESTED_RUN" = \'49224800637\'\n      - uses: actions/download-artifact@v4\n        with:\n          name: paket-b-current-audit\n          run-id: 49224800637\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/measured-audit\n      - name: Prepare and verify metadata-only OWNER output\n        run: |\n          set -euo pipefail\n          umask 077\n          python -m pip install -r v2/requirements-production-runtime.txt\n          PYTHONPATH=v2:. python - <<\'PY\'\n          import json, os, re, shutil, subprocess\n          from collections import Counter\n          from pathlib import Path\n          from scripts import apply_owner_manifest as owner\n          from v2.active_target_tv_audit import measured_owner_label, full_owner_inventory\n          from v2.owner_name_review import turkish_upper\n          from v2.ibo_import_visibility_audit import record_fields\n          from v2.package6_setup_security import playlist_integrity\n          from v2.channel_command_engine import record_url\n          from v2.shared_url_identity import normalized_url\n\n          root = Path.cwd()\n          report = json.loads((Path(os.environ["RUNNER_TEMP"])/"measured-audit/paket-b-current-audit.json").read_text())\n          raw = (root/owner.PLAY).read_bytes()\n          base = owner.digest(raw)\n          owner.require(base == report["playlist_sha256"] == "361e816c21f7c301b33671f3655296ddd01a865ad69f3441c1153fed28ad8525", "Stale audit")\n          owner.require(report["playlist_modified"] is False and report["selected_records"] == 2399 and report["proposed_quarantine"] == 0, "Unexpected audit")\n          owner.require(playlist_integrity(root)["records"] == 18412, "Invalid base inventory")\n          header, rows = owner.split(raw)\n          queue_path = root/"v2/owner_command_queue.json"\n          owner.require(json.loads(queue_path.read_text()) == dict(version=1,owner_override=False,base_sha256=None,commands=[]), "Existing OWNER queue must remain untouched")\n          inventory, _ = full_owner_inventory(raw, set())\n          eligible = {r["position"]: r for members in inventory.values() for r in members}\n          labels, commands, expected, seen = Counter(), [], {}, set()\n          casing = 0\n          for batch in report["results"]:\n              samples = batch["attempts"]\n              label = measured_owner_label(samples)\n              owner.require(label == samples[-1].get("single_program_measured_label"), "Measured label mismatch")\n              for item in batch["records"]:\n                  pos = item["position"]\n                  owner.require(type(pos) is int and 1 <= pos <= len(rows) and pos not in seen, "Invalid audit position")\n                  seen.add(pos)\n                  row = rows[pos-1]\n                  candidate = eligible.get(pos)\n                  owner.require(candidate is not None and owner.digest(row) == item["record_sha256"] and candidate["original_category"] == item["original_category"], "Audit occurrence mismatch")\n                  address = record_url(row)\n                  owner.require(owner.digest(normalized_url(address).encode()) == batch["url_sha256"], "Audit URL mismatch")\n                  attrs, raw_name, findings = record_fields(row)\n                  name = raw_name.decode()\n                  review = item["decision"]["metadata_review"]\n                  upper = turkish_upper(name)\n                  needs_upper = review["uppercase_review_required"]\n                  owner.require(type(needs_upper) is bool and needs_upper == (name != upper), "Name review mismatch")\n                  if needs_upper:\n                      casing += 1\n                  measured = label if candidate["program_number"] is None and item["status"] == "WORKING_SAMPLE" else None\n                  if measured:\n                      labels[measured] += 1\n                  if not measured and not needs_upper:\n                      continue\n                  owner.require(not findings and "YABANCI" not in owner.logical(row).decode().upper() and owner.logical(row).decode() != "⚠️ ÇALIŞMAYANLAR", "Protected or ambiguous record")\n                  new_name = upper if needs_upper else name\n                  if measured:\n                      new_name = re.sub(r"(?:\\s+(?:FULL\\s+HD|FHD|4K|UHD|HD|SD|[0-9]{3,4}P))+$", "", new_name, flags=re.I).rstrip() + " " + measured\n                  if new_name == name:\n                      continue\n                  owner.require(new_name == new_name.strip() and not any(c in new_name for c in \',\\"<>\\r\\n\'), "Unsafe name")\n                  commands.append(dict(action="update_channel_meta",source=owner.logical(row).decode(),url=address,name=name,record_sha256=owner.digest(row),metadata={"name":new_name}))\n                  expected[pos] = new_name\n          owner.require(len(seen) == 2399 and labels == {"FULL HD":228,"HD":168,"SD":39} and casing == 7, "Unexpected report counts")\n          owner.require(commands, "No effective name changes")\n          queue_path.write_text(json.dumps(dict(version=1,owner_override=True,base_sha256=base,commands=commands),ensure_ascii=False),encoding="utf-8")\n          subprocess.run(["python","scripts/apply_owner_manifest.py","--queue"],check=True)\n          result = (root/owner.PLAY).read_bytes()\n          after_header, after = owner.split(result)\n          owner.require(header == after_header and len(rows) == len(after) == 18412, "Record conservation failure")\n          for pos,(before, current) in enumerate(zip(rows,after),1):\n              if pos not in expected:\n                  owner.require(before == current, "Unapproved record changed")\n                  continue\n              old_attrs, _, _ = record_fields(before)\n              new_attrs, new_display, _ = record_fields(current)\n              old_attrs.pop(b"tvg-name",None)\n              new_attrs.pop(b"tvg-name",None)\n              owner.require(old_attrs == new_attrs and before.partition(b"\\n")[2] == current.partition(b"\\n")[2] and new_display.decode() == expected[pos], "Non-name metadata changed")\n          owner.require(sum("YABANCI" in owner.logical(r).decode().upper() for r in after)==15872 and sum(owner.logical(r).decode()=="⚠️ ÇALIŞMAYANLAR" for r in after)==139, "Protected inventory changed")\n          integrity = playlist_integrity(root)\n          owner.require(integrity["parts"] == 22 and integrity["records"] == 18412, "Part inventory changed")\n          allowed = {owner.PLAY,"v2/ibo_authorized_change.json","v2/owner_cleanup_protection.json","v2/owner_command_queue.json","v2/playlists/parts/manifest.json"}\n          allowed.update("v2/playlists/parts/%04d.m3u"%n for n in range(15))\n          changed = set(subprocess.check_output(["git","diff","--name-only"],text=True).splitlines())\n          owner.require(changed <= allowed, "Unexpected tracked changes")\n          out = Path(os.environ["RUNNER_TEMP"])/"paket-b-measured-metadata-output"\n          out.mkdir()\n          for rel in sorted(changed):\n              dest = out/rel\n              dest.parent.mkdir(parents=True,exist_ok=True)\n              shutil.copy2(root/rel,dest)\n          (out/"measured-metadata-summary.json").write_text(json.dumps(dict(run_id=49224800637,base_sha256=base,result_sha256=owner.digest(result),resolution_counts=dict(labels),uppercase_reviews=casing,changed_records=len(expected),deleted=0,records=18412,parts=22,foreign_archive=15872,quarantine=139,published=False),indent=2),encoding="utf-8")\n          print("Measured metadata output prepared; publication requires separate protected PR.")\n          PY\n      - uses: actions/upload-artifact@v4\n        if: success()\n        with:\n          name: paket-b-measured-metadata-output\n          path: ${{ runner.temp }}/paket-b-measured-metadata-output/\n          if-no-files-found: error\n          retention-days: 7\n'
        return [] if source == expected else ["PAKET_B_MANUAL_PROPOSAL_SCOPE_CHANGED"]
    if filename == "package8-live-discovery.yml":
        # Exact reviewed one-shot, owner-only read-only workflow; private encrypted staging only.
        expected = 'name: Package 8 one-shot live discovery\non:\n  workflow_dispatch:\n    inputs:\n      batch_offset:\n        description: Reviewed next candidate offset (0 for first batch)\n        type: string\n        required: true\n        default: \'0\'\n      pool_sha256:\n        description: Previous report pool SHA256 (required for later batches)\n        type: string\n        required: false\n      owner_approved:\n        description: Explicit OWNER approval for read-only batch\n        type: boolean\n        required: true\n        default: false\nconcurrency:\n  group: owner-package8-review\n  cancel-in-progress: false\npermissions:\n  contents: read\n  actions: read\njobs:\n  discovery:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 90\n    if: github.event_name == \'workflow_dispatch\' && github.ref == \'refs/heads/main\' && inputs.owner_approved == true && github.run_attempt == 1 && github.repository == \'Madsc55/MADSC55-TV-V2\' && github.actor == \'Madsc55\' && github.triggering_actor == \'Madsc55\'\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - run: python -m pip install -r v2/requirements-production-runtime.txt \'faster-whisper==1.2.1\'\n      - run: sudo apt-get update && sudo apt-get install -y ffmpeg tesseract-ocr\n      - name: Restore verified historical exclusion manifest\n        run: |\n          set -euo pipefail\n          umask 077\n          mkdir -p "$RUNNER_TEMP/package7-locked"\n          echo "b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc  v2/reports/issue497-historical-exclusion-manifest.json" | sha256sum -c -\n          cp -- "v2/reports/issue497-historical-exclusion-manifest.json" "$RUNNER_TEMP/package7-locked/manifest.json"\n          echo "b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc  $RUNNER_TEMP/package7-locked/manifest.json" | sha256sum -c -\n      - name: Verify the canonical playlist against its authorized receipt and 22 parts\n        run: PYTHONPATH=v2:. python -c "from v2.package6_setup_security import playlist_integrity; print(playlist_integrity(\'.\'))"\n      - name: Authenticated bounded discovery\n        env:\n          V2_PACKAGE8_BATCH_OFFSET: ${{ inputs.batch_offset }}\n          V2_PACKAGE8_POOL_SHA256: ${{ inputs.pool_sha256 }}\n          V2_PACKAGE8_OWNER_APPROVED: ${{ inputs.owner_approved }}\n          DELETED_BROKEN_ARCHIVE_B64: ${{ secrets.DELETED_BROKEN_ARCHIVE_B64 }}\n          DEDUP_ARCHIVE_B64: ${{ secrets.DEDUP_ARCHIVE_B64 }}\n          DELETED_BROKEN_ARCHIVE_SHA256: ${{ secrets.DELETED_BROKEN_ARCHIVE_SHA256 }}\n          DEDUP_ARCHIVE_SHA256: ${{ secrets.DEDUP_ARCHIVE_SHA256 }}\n          V2_ARCHIVE_PASSPHRASE: ${{ secrets.V2_ARCHIVE_PASSPHRASE }}\n          V2_COMMON_DECISIONS_B64: ${{ secrets.V2_COMMON_DECISIONS_B64 }}\n          V2_COMMON_DECISIONS_SHA256: ${{ secrets.V2_COMMON_DECISIONS_SHA256 }}\n          OWNER_APPROVED_DISCOVERY_RIGHTS_JSON: ${{ secrets.OWNER_APPROVED_DISCOVERY_RIGHTS_JSON }}\n          V2_INDEPENDENT_SOURCE_EVIDENCE_B64: ${{ secrets.V2_INDEPENDENT_SOURCE_EVIDENCE_B64 }}\n          V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256: ${{ secrets.V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256 }}\n        run: umask 077; PYTHONPATH=v2:. python -m v2.package8_live_discovery\n      - name: Verify repository unchanged\n        if: always()\n        run: git diff --exit-code && git diff --cached --exit-code\n      - uses: actions/upload-artifact@v4\n        if: always()\n        with:\n          name: package8-discovery-report\n          path: |\n            ${{ runner.temp }}/package8-discovery-report.json\n            ${{ runner.temp }}/package8-personal-stage.enc\n          if-no-files-found: warn\n'
        return [] if source == expected else ["PACKAGE8_ONESHOT_SCOPE_CHANGED"]
    if filename == "v2-real-iptv-scan.yml":
        # Exact reviewed bounded encrypted proposal, no live publication.
        return [] if hashlib.sha256(source.encode("utf-8")).hexdigest() == "a987348f3f37d0961a54528fa262982501eb0c1c40d5a7f5a2f802581500b560" else ["PACKAGE8_QUALITY_SCOPE_CHANGED"]
    if filename == "v2-priority79-main-audit.yml":
        # Exact reviewed one-request, OWNER-only read-only workflow.
        expected = "name: Priority 7-9 Existing Target TV Read-only Audit\non:\n  push:\n    branches: [main]\n    paths: ['v2/tasks/PRIORITY79_AUDIT_REQUEST.json']\npermissions:\n  contents: read\nconcurrency:\n  group: active-target-tv-readonly-audit\n  cancel-in-progress: false\njobs:\n  audit:\n    if: github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && github.triggering_actor == 'Madsc55' && github.event_name == 'push' && github.ref == 'refs/heads/main'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 350\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - name: Validate exact MAIN request before network\n        env:\n          V2_PRIORITY79_MAIN: '1'\n        run: PYTHONPATH=v2:. python -m v2.active_target_tv_audit --validate-request\n      - name: Install local FFmpeg\n        timeout-minutes: 10\n        run: |\n          set -euo pipefail\n          sudo apt-get update\n          sudo apt-get install -y ffmpeg\n          /usr/bin/ffmpeg -version >/dev/null\n          /usr/bin/ffprobe -version >/dev/null\n      - name: Provision local language models before authorized audit\n        timeout-minutes: 20\n        run: |\n          set -euo pipefail\n          python -m pip install -r v2/requirements-production-runtime.txt 'numpy==1.26.4' 'fasttext==0.9.3' 'faster-whisper==1.2.1' 'av==18.1.0'\n          python -m pip check\n          PYTHONPATH=v2:. python -m unittest -v v2.test_active_target_tv_audit.Priority79FullScopeTests\n          PYTHONPATH=v2:. python -m v2.production_runtime_check active-audit\n          model_dir=\"$(mktemp -d \"$RUNNER_TEMP/v2-audit-models.XXXXXX\")\"\n          digest=8f3472cfe8738a7b6099e8e999c3cbfae0dcd15696aac7d7738a8039db603e83\n          curl --fail --location --silent --show-error --proto '=https' --proto-redir '=https' --connect-timeout 10 --max-time 60 --max-filesize 2000000 'https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.ftz' --output \"$model_dir/lid.176.ftz\"\n          echo \"$digest  $model_dir/lid.176.ftz\" | sha256sum -c -\n          chmod 0444 \"$model_dir/lid.176.ftz\"\n          python - \"$model_dir/whisper\" <<'PY'\n          import sys\n          from huggingface_hub import snapshot_download\n          snapshot_download(repo_id=\"Systran/faster-whisper-tiny\",local_dir=sys.argv[1])\n          PY\n          printf 'V2_SUBTITLE_MODEL_PATH=%s\\nV2_SUBTITLE_MODEL_SHA256=%s\\nV2_AUDIT_WHISPER_MODEL=%s\\n' \"$model_dir/lid.176.ftz\" \"$digest\" \"$model_dir/whisper\" >> \"$GITHUB_ENV\"\n      - name: Audit existing selected active records only\n        env:\n          V2_PRIORITY79_MAIN: '1'\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python -m v2.active_target_tv_audit\n      - name: Verify repository unchanged\n        if: always()\n        run: git diff --exit-code && git diff --cached --exit-code && test -z \"$(git status --porcelain --untracked-files=no)\"\n      - uses: actions/upload-artifact@v4\n        if: success()\n        with:\n          name: priority79-active-target-tv-audit\n          path: ${{ runner.temp }}/active-target-tv-audit.json\n          if-no-files-found: error\n          retention-days: 7\n"
        return [] if source == expected else ["PRIORITY79_MAIN_READONLY_SCOPE_CHANGED"]
    if filename == "package-a-source-receipts.yml":
        # Exact reviewed read-only workflow; no general exemption.
        expected = 'name: Package A source setup receipts\non:\n  push:\n    branches: [main]\n  pull_request:\npermissions:\n  contents: read\njobs:\n  offline-contract:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - run: python -m pip install -r v2/requirements-production-runtime.txt\n      - run: PYTHONPATH=v2:. python -m unittest -v v2.test_recover_1526 v2.test_package_e_final v2.test_package_a_credentials v2.test_package_a_receipt_acceptance v2.test_package_b_readonly_acceptance v2.test_legacy_entrypoint_regression v2.test_package3_common_engine v2.test_package_c_isolated_acceptance v2.test_package5_archive_ibo v2.test_authorized_vault_external_restore_acceptance v2.test_owner_physical_pr v2.test_package_d_ibo_acceptance v2.test_ibo_device_acceptance v2.test_ibo_package_acceptance v2.test_v2_setup_reconciliation\n  main-readonly:\n    if: github.event_name == \'push\' && github.ref == \'refs/heads/main\'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 30\n    permissions:\n      contents: read\n      actions: read\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - run: python -m pip install -r v2/requirements-production-runtime.txt\n      - name: Credential presence and access\n        env:\n          GIST_READ_API_TOKEN: ${{ secrets.GIST_TOKEN || secrets.GITHUB_READ_API_TOKEN || secrets.GH_TOKEN || github.token }}\n          GITHUB_READ_API_TOKEN: ${{ secrets.GITHUB_READ_API_TOKEN || secrets.GH_TOKEN || github.token }}\n          GITLAB_READ_API_TOKEN: ${{ secrets.GITLAB_READ_API_TOKEN || secrets.GITLAB_TOKEN }}\n          CODEBERG_READ_API_TOKEN: ${{ secrets.CODEBERG_READ_API_TOKEN || secrets.CODEBERG_TOKEN }}\n          BRAVE_SEARCH_API_KEY: ${{ secrets.BRAVE_SEARCH_API_KEY || secrets.BRAVE_API_KEY }}\n          YOUTUBE_DATA_API_KEY: ${{ secrets.YOUTUBE_DATA_API_KEY || secrets.YOUTUBE_API_KEY || secrets.YT_API_KEY }}\n        run: PYTHONPATH=v2:. python -m v2.package_a_credentials\n      - name: Restore prior MAIN pagination checkpoint\n        env:\n          GH_TOKEN: ${{ github.token }}\n        run: PYTHONPATH=v2:. python -m v2.package_e_prior_checkpoint\n      - name: Package E neutral pagination receipt\n        env:\n          GITHUB_READ_API_TOKEN: ${{ secrets.GITHUB_READ_API_TOKEN || secrets.GH_TOKEN || github.token }}\n          GITLAB_READ_API_TOKEN: ${{ secrets.GITLAB_READ_API_TOKEN || secrets.GITLAB_TOKEN }}\n          CODEBERG_READ_API_TOKEN: ${{ secrets.CODEBERG_READ_API_TOKEN || secrets.CODEBERG_TOKEN }}\n          BRAVE_SEARCH_API_KEY: ${{ secrets.BRAVE_SEARCH_API_KEY || secrets.BRAVE_API_KEY }}\n        run: PYTHONPATH=v2:. python -m v2.package_e_pagination\n      - name: Existing public source and catalogue receipts\n        env:\n          V2_FORGEJO_ORIGIN: ${{ vars.V2_FORGEJO_ORIGIN }}\n          V2_SEARXNG_ORIGIN: ${{ vars.V2_SEARXNG_ORIGIN }}\n        run: PYTHONPATH=v2:. python -m v2.source_live_readonly\n      - name: Authenticate existing archive indices and permanent decision memory\n        env:\n          DELETED_BROKEN_ARCHIVE_B64: ${{ secrets.DELETED_BROKEN_ARCHIVE_B64 }}\n          DEDUP_ARCHIVE_B64: ${{ secrets.DEDUP_ARCHIVE_B64 }}\n          DELETED_BROKEN_ARCHIVE_SHA256: ${{ secrets.DELETED_BROKEN_ARCHIVE_SHA256 }}\n          DEDUP_ARCHIVE_SHA256: ${{ secrets.DEDUP_ARCHIVE_SHA256 }}\n          V2_ARCHIVE_PASSPHRASE: ${{ secrets.V2_ARCHIVE_PASSPHRASE }}\n          V2_COMMON_DECISIONS_B64: ${{ secrets.V2_COMMON_DECISIONS_B64 }}\n          V2_COMMON_DECISIONS_SHA256: ${{ secrets.V2_COMMON_DECISIONS_SHA256 }}\n        run: PYTHONPATH=v2:. python -m v2.package_b_readonly_acceptance\n      - name: Package C isolated restore and publisher logo receipts\n        env:\n          DELETED_BROKEN_ARCHIVE_B64: ${{ secrets.DELETED_BROKEN_ARCHIVE_B64 }}\n          DEDUP_ARCHIVE_B64: ${{ secrets.DEDUP_ARCHIVE_B64 }}\n          DELETED_BROKEN_ARCHIVE_SHA256: ${{ secrets.DELETED_BROKEN_ARCHIVE_SHA256 }}\n          DEDUP_ARCHIVE_SHA256: ${{ secrets.DEDUP_ARCHIVE_SHA256 }}\n          V2_ARCHIVE_PASSPHRASE: ${{ secrets.V2_ARCHIVE_PASSPHRASE }}\n          V2_AUTHORIZED_VAULT_SOURCE_B64: ${{ secrets.V2_AUTHORIZED_VAULT_SOURCE_B64 }}\n          V2_AUTHORIZED_VAULT_SHA256: ${{ secrets.V2_AUTHORIZED_VAULT_SHA256 }}\n          V2_AUTHORIZED_VAULT_FERNET_KEY: ${{ secrets.V2_AUTHORIZED_VAULT_FERNET_KEY }}\n          V2_COMMON_DECISIONS_B64: ${{ secrets.V2_COMMON_DECISIONS_B64 }}\n          V2_COMMON_DECISIONS_SHA256: ${{ secrets.V2_COMMON_DECISIONS_SHA256 }}\n        run: PYTHONPATH=v2:. python -m v2.package_c_isolated_acceptance\n      - name: Package D revision-bound IBO readback\n        env:\n          V2_SETUP_IBO_CATEGORY_REPORT_JSON: ${{ secrets.V2_SETUP_IBO_CATEGORY_REPORT_JSON }}\n        run: PYTHONPATH=v2:. python -m v2.package_d_ibo_acceptance\n      - name: Verify repository unchanged\n        run: git diff --exit-code && git diff --cached --exit-code\n      - name: Evaluate read-only acceptance receipts\n        run: PYTHONPATH=v2:. python -m v2.package_a_receipt_acceptance\n      - uses: actions/upload-artifact@v4\n        if: always()\n        with:\n          name: package-a-source-receipts\n          path: |\n            ${{ runner.temp }}/package-e-pagination.json\n            ${{ runner.temp }}/package-a-credentials.json\n            ${{ runner.temp }}/source-live-receipt.json\n            ${{ runner.temp }}/package-a-acceptance.json\n            ${{ runner.temp }}/package-b-acceptance.json\n            ${{ runner.temp }}/package-c-acceptance.json\n            ${{ runner.temp }}/package-d-acceptance.json\n          retention-days: 7\n  owner-review-1526:\n    needs: offline-contract\n    if: github.event_name == \'push\' && github.event.before == \'86ae288905fb3b4d9bc367fe9097dd777669aa92\' && github.ref == \'refs/heads/main\' && github.repository == \'Madsc55/MADSC55-TV-V2\' && github.actor == \'Madsc55\' && github.triggering_actor == \'Madsc55\' && github.run_attempt == 1\n    runs-on: ubuntu-24.04\n    timeout-minutes: 30\n    permissions:\n      contents: read\n      actions: read\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: \'3.12\'\n      - run: python -m pip install -r v2/requirements-production-runtime.txt\n      - name: Restore pinned historical OWNER exclusion evidence from repository\n        run: |\n          set -euo pipefail\n          umask 077\n          mkdir -p "$RUNNER_TEMP/package7-locked"\n          echo "b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc  v2/reports/issue497-historical-exclusion-manifest.json" | sha256sum -c -\n          cp -- "v2/reports/issue497-historical-exclusion-manifest.json" "$RUNNER_TEMP/package7-locked/manifest.json"\n          echo "b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc  $RUNNER_TEMP/package7-locked/manifest.json" | sha256sum -c -\n      - name: Read back sealed inputs and review active catalogues\n        env:\n          V2_ARCHIVE_PASSPHRASE: ${{ secrets.V2_ARCHIVE_PASSPHRASE }}\n          V2_COMMON_DECISIONS_B64: ${{ secrets.V2_COMMON_DECISIONS_B64 }}\n          V2_COMMON_DECISIONS_SHA256: ${{ secrets.V2_COMMON_DECISIONS_SHA256 }}\n          DELETED_BROKEN_ARCHIVE_B64: ${{ secrets.DELETED_BROKEN_ARCHIVE_B64 }}\n          DELETED_BROKEN_ARCHIVE_SHA256: ${{ secrets.DELETED_BROKEN_ARCHIVE_SHA256 }}\n          DEDUP_ARCHIVE_B64: ${{ secrets.DEDUP_ARCHIVE_B64 }}\n          DEDUP_ARCHIVE_SHA256: ${{ secrets.DEDUP_ARCHIVE_SHA256 }}\n          OWNER_APPROVED_DISCOVERY_RIGHTS_JSON: ${{ secrets.OWNER_APPROVED_DISCOVERY_RIGHTS_JSON }}\n          V2_INDEPENDENT_SOURCE_EVIDENCE_B64: ${{ secrets.V2_INDEPENDENT_SOURCE_EVIDENCE_B64 }}\n          V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256: ${{ secrets.V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256 }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python -m v2.recover_1526 --review-sealed\n          git diff --exit-code && git diff --cached --exit-code\n      - uses: actions/upload-artifact@v4\n        if: success()\n        with:\n          name: owner-catalogue-review-1526\n          path: ${{ runner.temp }}/review-1526.json\n          if-no-files-found: error\n          retention-days: 90\n'
        return [] if source == expected else ["PACKAGE_A_READONLY_SCOPE_CHANGED"]
    if filename == "v2-controlled-turkish-repair.yml":
        expected = "name: Controlled Turkish Repair Staging\non:\n  push:\n    branches: ['owner/active-audit-request']\n    paths: ['v2/tasks/CONTROLLED_TURKISH_REPAIR_REQUEST.json']\npermissions:\n  contents: read\n  actions: read\nconcurrency:\n  group: controlled-turkish-repair\n  cancel-in-progress: false\njobs:\n  stage:\n    if: github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && github.triggering_actor == 'Madsc55' && github.event_name == 'push' && github.ref == 'refs/heads/owner/active-audit-request'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 90\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - name: Validate isolated request\n        run: |\n          set -euo pipefail\n          git fetch origin main\n          test \"$(git diff --name-only origin/main HEAD)\" = 'v2/tasks/CONTROLLED_TURKISH_REPAIR_REQUEST.json'\n          test \"$(git rev-parse HEAD^)\" = \"$(git rev-parse origin/main)\"\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: python -m pip install -r v2/requirements-production-runtime.txt Pillow\n      - run: sudo apt-get update && sudo apt-get install -y ffmpeg\n      - uses: actions/download-artifact@v4\n        with:\n          name: existing-turkish-repair-plan\n          run-id: 48378711733\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/audit2\n      - uses: actions/download-artifact@v4\n        with:\n          name: existing-turkish-repair-plan\n          run-id: 48386639090\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/audit3\n      - name: Stage authenticated repair\n        env:\n          V2_CONTROLLED_REPAIR_BUNDLE_B64: ${{ secrets.V2_CONTROLLED_REPAIR_BUNDLE_B64 }}\n          V2_CONTROLLED_REPAIR_SIGNING_KEY_B64: ${{ secrets.V2_CONTROLLED_REPAIR_SIGNING_KEY_B64 }}\n          V2_CONTROLLED_REPAIR_LOCKED_INVENTORY_B64: ${{ secrets.V2_CONTROLLED_REPAIR_LOCKED_INVENTORY_B64 }}\n          DELETED_BROKEN_ARCHIVE_B64: ${{ secrets.DELETED_BROKEN_ARCHIVE_B64 }}\n          DEDUP_ARCHIVE_B64: ${{ secrets.DEDUP_ARCHIVE_B64 }}\n          V2_ARCHIVE_PASSPHRASE: ${{ secrets.V2_ARCHIVE_PASSPHRASE }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=v2:. python -m v2.controlled_repair_request\n      - name: Verify repository unchanged\n        if: always()\n        run: git diff --exit-code && git diff --cached --exit-code\n      - uses: actions/upload-artifact@v4\n        if: success()\n        with:\n          name: controlled-repair-receipt\n          path: ${{ runner.temp }}/controlled-repair-receipt.json\n          if-no-files-found: error\n          retention-days: 7\n"
        return [] if source == expected else ["CONTROLLED_TURKISH_REPAIR_SCOPE_CHANGED"]
    if filename == "v2-existing-turkish-repair-plan.yml":
        # Exact owner-authorized read-only workflow; reject any changes.
        expected = "name: Existing Turkish TV Read-only Repair Plan\non:\n  push:\n    branches: ['owner/active-audit-request']\n    paths: ['v2/tasks/EXISTING_TURKISH_REPAIR_REQUEST.json']\npermissions:\n  contents: read\n  actions: read\nconcurrency:\n  group: existing-turkish-repair-plan\n  cancel-in-progress: false\njobs:\n  report:\n    if: github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && github.triggering_actor == 'Madsc55' && github.event_name == 'push' && github.ref == 'refs/heads/owner/active-audit-request'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 350\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - name: Validate isolated request\n        run: |\n          set -euo pipefail\n          git fetch origin main\n          test \"$(git diff --name-only origin/main HEAD)\" = 'v2/tasks/EXISTING_TURKISH_REPAIR_REQUEST.json'\n          test \"$(git rev-parse HEAD^)\" = \"$(git rev-parse origin/main)\"\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - name: Install existing runtime requirements\n        run: python -m pip install -r v2/requirements-production-runtime.txt\n      - name: Install local FFmpeg\n        timeout-minutes: 10\n        run: |\n          sudo apt-get update\n          sudo apt-get install -y ffmpeg\n          /usr/bin/ffmpeg -version >/dev/null\n      - name: Download exact prior audit evidence\n        uses: actions/download-artifact@v4\n        with:\n          name: existing-turkish-repair-plan\n          run-id: 48378711733\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/prior-repair\n      - name: Produce read-only decoded repair inventory\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=v2:. python -m v2.existing_turkish_repair_plan\n      - name: Verify repository unchanged\n        if: always()\n        run: git diff --exit-code && git diff --cached --exit-code && test -z \"$(git status --porcelain --untracked-files=no)\"\n      - uses: actions/upload-artifact@v4\n        if: success()\n        with:\n          name: existing-turkish-repair-plan\n          path: ${{ runner.temp }}/existing-turkish-repair-plan.json\n          if-no-files-found: error\n          retention-days: 7\n"
        return [] if source == expected else ["EXISTING_TURKISH_REPAIR_READONLY_SCOPE_CHANGED"]
    if filename == "v2-active-target-tv-audit.yml":
        # Exact owner/main manual read-only contract; no blanket exemption.
        expected = "name: Active Turkish TV Read-only AV Audit\non:\n  push:\n    branches: ['owner/active-audit-request']\n    paths: ['v2/tasks/ACTIVE_TV_AUDIT_REQUEST.json']\n  workflow_dispatch:\n    inputs:\n      confirmation:\n        description: 'Type READ_ONLY_ACTIVE_TV'\n        required: true\n        type: string\n      playlist_sha256:\n        description: 'Exact canonical playlist SHA-256 (leave default for current revision)'\n        required: true\n        default: 'd306fec4e7d9ea2740f61390c49ab7e62b4ce0501208981f7943de1f100346f4'\n        type: string\npermissions:\n  contents: read\nconcurrency:\n  group: active-target-tv-readonly-audit\n  cancel-in-progress: false\njobs:\n  audit:\n    if: github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && github.triggering_actor == 'Madsc55' && ((github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main') || (github.event_name == 'push' && github.ref == 'refs/heads/owner/active-audit-request'))\n    runs-on: ubuntu-24.04\n    timeout-minutes: 180\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - name: Validate isolated request before network\n        if: github.event_name == 'push'\n        run: |\n          set -euo pipefail\n          git fetch origin main\n          test \"$(git diff --name-only origin/main HEAD)\" = 'v2/tasks/ACTIVE_TV_AUDIT_REQUEST.json'\n          test \"$(git rev-parse HEAD^)\" = \"$(git rev-parse origin/main)\"\n          PYTHONPATH=v2:. python -m v2.active_target_tv_audit --validate-request\n      - name: Install local FFmpeg\n        timeout-minutes: 10\n        run: |\n          set -euo pipefail\n          sudo apt-get update\n          sudo apt-get install -y ffmpeg\n          /usr/bin/ffmpeg -version >/dev/null\n          /usr/bin/ffprobe -version >/dev/null\n      - name: Provision local language models before authorized audit\n        timeout-minutes: 20\n        run: |\n          set -euo pipefail\n          python -m pip install -r v2/requirements-production-runtime.txt 'numpy==1.26.4' 'fasttext==0.9.3' 'faster-whisper==1.2.1'\n          python -m pip check\n          PYTHONPATH=v2:. python -m v2.production_runtime_check active-audit\n          model_dir=\"$(mktemp -d \"$RUNNER_TEMP/v2-audit-models.XXXXXX\")\"\n          digest=8f3472cfe8738a7b6099e8e999c3cbfae0dcd15696aac7d7738a8039db603e83\n          curl --fail --location --silent --show-error --proto '=https' --proto-redir '=https' --connect-timeout 10 --max-time 60 --max-filesize 2000000 'https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.ftz' --output \"$model_dir/lid.176.ftz\"\n          echo \"$digest  $model_dir/lid.176.ftz\" | sha256sum -c -\n          chmod 0444 \"$model_dir/lid.176.ftz\"\n          python - \"$model_dir/whisper\" <<'PY'\n          import sys\n          from huggingface_hub import snapshot_download\n          snapshot_download(repo_id=\"Systran/faster-whisper-tiny\",local_dir=sys.argv[1])\n          PY\n          printf 'V2_SUBTITLE_MODEL_PATH=%s\\nV2_SUBTITLE_MODEL_SHA256=%s\\nV2_AUDIT_WHISPER_MODEL=%s\\n' \"$model_dir/lid.176.ftz\" \"$digest\" \"$model_dir/whisper\" >> \"$GITHUB_ENV\"\n      - name: Audit existing selected active records only\n        env:\n          V2_ACTIVE_AUDIT_CONFIRM: ${{ inputs.confirmation }}\n          V2_ACTIVE_AUDIT_SHA256: ${{ inputs.playlist_sha256 }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python -m v2.active_target_tv_audit\n      - name: Verify repository unchanged\n        if: always()\n        run: git diff --exit-code && git diff --cached --exit-code && test -z \"$(git status --porcelain --untracked-files=no)\"\n      - uses: actions/upload-artifact@v4\n        if: success()\n        with:\n          name: active-target-tv-audit\n          path: ${{ runner.temp }}/active-target-tv-audit.json\n          if-no-files-found: error\n          retention-days: 7\n"
        return [] if source == expected else ["ACTIVE_TARGET_MANUAL_READONLY_SCOPE_CHANGED"]
    if filename == "v2-setup-22-live-acceptance.yml":
        # Exact owner/main manual read-only workflow lock; no general exemption.
        expected = "name: V2 Setup 22 Live Acceptance Check\non:\n  workflow_dispatch:\npermissions:\n  contents: read\nconcurrency:\n  group: setup-22-readonly\n  cancel-in-progress: false\njobs:\n  acceptance:\n    if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && github.triggering_actor == 'Madsc55'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: |\n          python -m pip install -r v2/requirements-production-runtime.txt 'boto3>=1.35,<2'\n          python -m pip check\n          PYTHONPATH=v2:. python -m v2.production_runtime_check setup\n      - name: Read-only fixed identity and isolated acceptance\n        env:\n          V2_SETUP_GITHUB_METADATA_TOKEN: ${{ github.token }}\n          AWS_REGION: ${{ secrets.AWS_REGION }}\n          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}\n          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}\n          AWS_SESSION_TOKEN: ${{ secrets.AWS_SESSION_TOKEN }}\n          V2_ARCHIVE_S3_BUCKET: ${{ secrets.V2_ARCHIVE_S3_BUCKET }}\n          V2_ARCHIVE_S3_PREFIX: ${{ secrets.V2_ARCHIVE_S3_PREFIX }}\n          V2_ARCHIVE_PASSPHRASE: ${{ secrets.V2_ARCHIVE_PASSPHRASE }}\n          DELETED_BROKEN_ARCHIVE_B64: ${{ secrets.DELETED_BROKEN_ARCHIVE_B64 }}\n          DEDUP_ARCHIVE_B64: ${{ secrets.DEDUP_ARCHIVE_B64 }}\n          DELETED_BROKEN_ARCHIVE_SHA256: ${{ secrets.DELETED_BROKEN_ARCHIVE_SHA256 }}\n          DEDUP_ARCHIVE_SHA256: ${{ secrets.DEDUP_ARCHIVE_SHA256 }}\n          DELETED_BROKEN_ARCHIVE_S3_VERSION_ID: ${{ secrets.DELETED_BROKEN_ARCHIVE_S3_VERSION_ID }}\n          DEDUP_ARCHIVE_S3_VERSION_ID: ${{ secrets.DEDUP_ARCHIVE_S3_VERSION_ID }}\n          V2_AUTHORIZED_VAULT_SHA256: ${{ secrets.V2_AUTHORIZED_VAULT_SHA256 }}\n          V2_AUTHORIZED_VAULT_S3_VERSION_ID: ${{ secrets.V2_AUTHORIZED_VAULT_S3_VERSION_ID }}\n          V2_AUTHORIZED_VAULT_SOURCE_B64: ${{ secrets.V2_AUTHORIZED_VAULT_SOURCE_B64 }}\n          V2_AUTHORIZED_VAULT_FERNET_KEY: ${{ secrets.V2_AUTHORIZED_VAULT_FERNET_KEY }}\n          V2_SETUP_IBO_CATEGORY_REPORT_JSON: ${{ secrets.V2_SETUP_IBO_CATEGORY_REPORT_JSON }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python -m v2.setup22_live_acceptance\n      - name: Verify repository unchanged\n        if: always()\n        run: git diff --exit-code && git diff --cached --exit-code\n      - uses: actions/upload-artifact@v4\n        if: always()\n        with:\n          name: setup22-redacted-summary\n          path: ${{ runner.temp }}/setup22-summary.json\n          if-no-files-found: warn\n          retention-days: 7\n"
        return [] if source == expected else ["SETUP22_MANUAL_READONLY_SCOPE_CHANGED"]
    if filename == "v2-world-discovery.yml" and "v2.package7_production_proposal" in source:
        expected = "name: V2 Worldwide Channel Discovery\non:\n  workflow_dispatch:\npermissions:\n  contents: read\n  actions: read\nconcurrency:\n  group: owner-package7-discovery\n  cancel-in-progress: false\njobs:\n  discover:\n    if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && github.triggering_actor == 'Madsc55'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 90\n    permissions:\n      contents: write\n      pull-requests: write\n      actions: read\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: |\n          python -m pip install -r v2/requirements-production-runtime.txt\n          python -m pip check\n          PYTHONPATH=v2:. python -m v2.production_runtime_check discovery\n      - name: Install verified local decoder\n        timeout-minutes: 10\n        run: |\n          set -euo pipefail\n          if [ ! -x /usr/bin/ffmpeg ] || [ ! -x /usr/bin/ffprobe ]; then\n            archive=\"$RUNNER_TEMP/package8-ffmpeg.tar.xz\"\n            curl --fail --location --silent --show-error --connect-timeout 10 --max-time 180 --retry 2 --retry-delay 2 'https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/download/autobuild-2026-12-08-12-40/ffmpeg-n8.1.4-6-gb017be31ff-linux64-gpl-8.1.tar.xz' --output \"$archive\"\n            echo \"b979d3dc0e574da03186e30704e220a12118ea631adb5cdaf5f26704c9c3a019  $archive\" | sha256sum -c -\n            mkdir \"$RUNNER_TEMP/package8-ffmpeg\"\n            tar -xJf \"$archive\" -C \"$RUNNER_TEMP/package8-ffmpeg\" --no-same-owner\n            for binary in ffmpeg ffprobe; do\n              source_path=\"$(find \"$RUNNER_TEMP/package8-ffmpeg\" -type f -name \"$binary\" -print -quit)\"\n              test -n \"$source_path\"\n              sudo install -m 0755 \"$source_path\" \"/usr/bin/$binary\"\n            done\n          fi\n          /usr/bin/ffmpeg -version >/dev/null\n          /usr/bin/ffprobe -version >/dev/null\n      - name: Restore pinned historical exclusion manifest\n        uses: actions/download-artifact@v4\n        with:\n          name: v2-497-existing-audit-preview\n          run-id: 44842556117\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/package7-locked\n      - name: Verify private archive inputs and run protected discovery\n        env:\n          DELETED_BROKEN_ARCHIVE_B64: ${{ secrets.DELETED_BROKEN_ARCHIVE_B64 }}\n          DEDUP_ARCHIVE_B64: ${{ secrets.DEDUP_ARCHIVE_B64 }}\n          DELETED_BROKEN_ARCHIVE_SHA256: ${{ secrets.DELETED_BROKEN_ARCHIVE_SHA256 }}\n          DEDUP_ARCHIVE_SHA256: ${{ secrets.DEDUP_ARCHIVE_SHA256 }}\n          V2_ARCHIVE_PASSPHRASE: ${{ secrets.V2_ARCHIVE_PASSPHRASE }}\n          OWNER_APPROVED_DISCOVERY_RIGHTS_JSON: ${{ secrets.OWNER_APPROVED_DISCOVERY_RIGHTS_JSON }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python -m v2.package7_manual_discovery\n          git diff --exit-code\n          PYTHONPATH=v2:. python -m v2.package7_production_proposal\n          git diff --exit-code\n      - name: Open isolated proposal only after unchanged production gate\n        env:\n          GH_TOKEN: ${{ github.token }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python -m v2.package7_production_proposal --publish\n"
        old_decoder = """          if [ ! -x /usr/bin/ffmpeg ] || [ ! -x /usr/bin/ffprobe ]; then
            archive="$RUNNER_TEMP/package8-ffmpeg.tar.xz"
            curl --fail --location --silent --show-error --connect-timeout 10 --max-time 180 --retry 2 --retry-delay 2 'https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/download/autobuild-2026-12-08-12-40/ffmpeg-n8.1.4-6-gb017be31ff-linux64-gpl-8.1.tar.xz' --output "$archive"
            echo "b979d3dc0e574da03186e30704e220a12118ea631adb5cdaf5f26704c9c3a019  $archive" | sha256sum -c -
            mkdir "$RUNNER_TEMP/package8-ffmpeg"
            tar -xJf "$archive" -C "$RUNNER_TEMP/package8-ffmpeg" --no-same-owner
            for binary in ffmpeg ffprobe; do
              source_path="$(find "$RUNNER_TEMP/package8-ffmpeg" -type f -name "$binary" -print -quit)"
              test -n "$source_path"
              sudo install -m 0755 "$source_path" "/usr/bin/$binary"
            done
          fi
          /usr/bin/ffmpeg -version >/dev/null
          /usr/bin/ffprobe -version >/dev/null"""
        new_decoder = """          if [ ! -x /usr/bin/ffmpeg ] || [ ! -x /usr/bin/ffprobe ]; then
            timeout --kill-after=15s 90s sudo apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 -o APT::Update::Error-Mode=any update
            timeout --kill-after=15s 420s sudo env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 -o DPkg::Lock::Timeout=30 install -y --no-install-recommends ffmpeg
          fi
          /usr/bin/ffmpeg -hide_banner -version >/dev/null
          /usr/bin/ffprobe -hide_banner -version >/dev/null"""
        if old_decoder not in expected:
            return ["OWNER_DISCOVERY_EXPECTED_DECODER_MISSING"]
        expected = expected.replace(old_decoder, new_decoder, 1)
        return [] if source == expected else ["OWNER_DISCOVERY_PROPOSAL_SCOPE_CHANGED"]
    if filename == "gitlab-manual-source-acceptance.yml":
        # Owner-authorized read-only manual diagnostic: exact content lock.
        expected = "name: GitLab manual source acceptance\non:\n  workflow_dispatch:\n    inputs:\n      public_fixture_id:\n        description: OWNER-approved neutral public snippet ID\n        type: string\n        required: true\n      fixture_sha256:\n        description: Independently verified expected SHA-256\n        type: string\n        required: true\npermissions:\n  contents: read\njobs:\n  verify:\n    if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && github.triggering_actor == 'Madsc55'\n    runs-on: ubuntu-latest\n    timeout-minutes: 3\n    steps:\n      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683\n        with:\n          ref: a037103e115b4f0d4eaddf7a72874d02046dcfb3\n          persist-credentials: false\n      - name: Verify authorized public listing\n        env:\n          GITLAB_READ_API_TOKEN: ${{ secrets.GITLAB_READ_API_TOKEN }}\n          PUBLIC_FIXTURE_ID: ${{ inputs.public_fixture_id }}\n          FIXTURE_SHA256: ${{ inputs.fixture_sha256 }}\n        run: |\n          python3 -m v2.gitlab_snippets_acceptance --public-fixture-id=\"$PUBLIC_FIXTURE_ID\" --fixture-sha256=\"$FIXTURE_SHA256\"\n"
        return [] if source == expected else ["GITLAB_MANUAL_DIAGNOSTIC_SCOPE_CHANGED"]
    if filename == OFFLINE_CI and "\n  package-b-physical-proposal:" in source:
        prefix, _, suffix = source.partition("\n  package-b-physical-proposal:")
        expected = "  package-b-physical-proposal:\n    name: Package B exact physical proposal\n    needs: offline-tests\n    if: github.event_name == 'push' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && contains(github.event.head_commit.message, '[package-b-physical-proposal]')\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    permissions:\n      contents: write\n      actions: read\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: python -m pip install PyYAML==6.0.2 'cryptography>=42,<47' Pillow\n      - name: Apply exact pinned metadata receipt\n        env:\n          GH_TOKEN: ${{ github.token }}\n        run: |\n          set -euo pipefail\n          umask 077\n          git fetch origin main\n          test \"$(git rev-parse HEAD)\" = \"$(git rev-parse origin/main)\"\n          PYTHONPATH=v2:. python -m v2.package_b_physical_publish\n          python v2/test_playlist_invariants.py\n          PYTHONPATH=v2:. python v2/main_actions_security_gate.py\n          git add -- MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 v2/playlists/parts/ v2/ibo_authorized_change.json madsc-epg.xml\n          git diff --cached --quiet && exit 1\n          git config user.name \"github-actions[bot]\"\n          git config user.email \"41898282+github-actions[bot]@users.noreply.github.com\"\n          git commit -m \"build: exact Package B metadata proposal\"\n          gh auth setup-git\n          git push origin HEAD:refs/heads/bot/package-b-physical-47286982855"
        if ("  package-b-physical-proposal:"+suffix).rstrip()!=expected:
            return ["PACKAGE_B_PHYSICAL_SCOPE_CHANGED"]
        source=prefix.rstrip()+"\n"
    if filename == OFFLINE_CI and "\n  package-b-active-metadata:" in source:
        prefix, _, suffix = source.partition("\n  package-b-active-metadata:")
        expected = "  package-b-active-metadata:\n    name: Package B active target metadata receipt\n    if: github.event_name == 'push' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && contains(github.event.head_commit.message, '[package-b-active-metadata]')\n    needs: offline-tests\n    runs-on: ubuntu-24.04\n    timeout-minutes: 45\n    permissions:\n      contents: read\n      actions: read\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: python -m pip install 'cryptography>=42,<47' PyYAML==6.0.2 Pillow\n      - uses: actions/download-artifact@v4\n        with:\n          name: v2-497-existing-audit-preview\n          run-id: 44842556117\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/locked\n      - run: PYTHONPATH=v2:. python -m v2.package_b_active_metadata --locked \"$RUNNER_TEMP/locked/manifest.json\" --output \"$RUNNER_TEMP/package-b\"\n      - uses: actions/upload-artifact@v4\n        with:\n          name: package-b-active-metadata-receipt\n          path: ${{ runner.temp }}/package-b/\n          if-no-files-found: error\n          retention-days: 7"
        if ("  package-b-active-metadata:"+suffix).rstrip()!=expected:
            return ["PACKAGE_B_METADATA_SCOPE_CHANGED"]
        source=prefix.rstrip()+"\n"
    if filename == OFFLINE_CI and "\n  owner-copy-pinned-187:" in source:
        prefix, _, publisher = source.partition("\n  owner-copy-pinned-187:")
        expected = "  owner-copy-pinned-187:\n    name: Owner copy pinned 187 prefix\n    needs: offline-tests\n    if: github.event_name == 'push' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && contains(github.event.head_commit.message, '[owner-copy-pinned-187]')\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    permissions:\n      contents: write\n      actions: read\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: python -m pip install PyYAML==6.0.2\n      - name: Copy pinned prefix to YEDEKLER on isolated proposal\n        env:\n          GH_TOKEN: ${{ github.token }}\n        run: |\n          set -euo pipefail\n          umask 077\n          git fetch origin main\n          test \"$(git rev-parse HEAD)\" = \"$(git rev-parse origin/main)\"\n          gh run download 44842556117 --repo \"$GITHUB_REPOSITORY\" --name v2-497-existing-audit-preview --dir \"$RUNNER_TEMP/locked\"\n          PYTHONPATH=v2:. python v2/owner_copy_pinned_187.py \"$RUNNER_TEMP/locked/manifest.json\"\n          python v2/test_playlist_invariants.py\n          PYTHONPATH=v2:. python v2/main_actions_security_gate.py\n          git add -- MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 v2/playlists/parts/ v2/ibo_authorized_change.json\n          if git diff --cached --quiet; then exit 0; fi\n          git config user.name \"github-actions[bot]\"\n          git config user.email \"41898282+github-actions[bot]@users.noreply.github.com\"\n          git commit -m \"build: exact owner pinned prefix copy\"\n          gh auth setup-git\n          git push origin HEAD:refs/heads/bot/owner-copy-pinned-187"
        if ("  owner-copy-pinned-187:" + publisher).rstrip() != expected:
            return ["OWNER_COPY_PREFIX_SCOPE_CHANGED"]
        source = prefix.rstrip() + "\n"
    if filename == OFFLINE_CI and "\n  package-a-physical-proposal:" in source:
        prefix, _, publisher = source.partition("\n  package-a-physical-proposal:")
        expected = "  package-a-physical-proposal:\n    name: Package A exact physical proposal\n    needs: offline-tests\n    if: github.event_name == 'push' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && contains(github.event.head_commit.message, '[package-a-physical-proposal]')\n    runs-on: ubuntu-24.04\n    timeout-minutes: 15\n    permissions:\n      contents: write\n      actions: read\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: python -m pip install PyYAML==6.0.2\n      - name: Apply pinned main receipt to isolated proposal\n        env:\n          GH_TOKEN: ${{ github.token }}\n        run: |\n          set -euo pipefail\n          umask 077\n          git fetch origin main\n          test \"$(git rev-parse HEAD)\" = \"$(git rev-parse origin/main)\"\n          gh run download 47163255077 --repo \"$GITHUB_REPOSITORY\" --name package-a-metadata-receipt --dir \"$RUNNER_TEMP/package-a-delta\"\n          PYTHONPATH=v2:. python v2/package_a_physical_publish.py \"$RUNNER_TEMP/package-a-delta/delta.json\"\n          python v2/test_playlist_invariants.py\n          PYTHONPATH=v2:. python v2/main_actions_security_gate.py\n          git add -- MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 v2/playlists/parts/ v2/ibo_authorized_change.json\n          git diff --cached --quiet && exit 1\n          git config user.name \"github-actions[bot]\"\n          git config user.email \"41898282+github-actions[bot]@users.noreply.github.com\"\n          git commit -m \"build: exact Package A provisional physical append\"\n          gh auth setup-git\n          git push origin HEAD:refs/heads/bot/package-a-physical-47163255077"
        if ("  package-a-physical-proposal:" + publisher).rstrip() != expected:
            return ["PACKAGE_A_PUBLISHER_SCOPE_CHANGED"]
        source = prefix.rstrip() + "\n"
    # Only the exact owner-approved isolated Stage 2 publisher is exempt.
    if filename == OFFLINE_CI and "\n  stage2-owner-publication:" in source:
        prefix, sep, publisher = source.partition("\n  stage2-owner-publication:")
        expected = "  stage2-owner-publication:\n    name: Owner Stage 2 validated proposal branch\n    needs: offline-tests\n    if: github.event_name == 'push' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && contains(github.event.head_commit.message, '[stage2-owner-publication]')\n    runs-on: ubuntu-24.04\n    timeout-minutes: 30\n    permissions:\n      contents: write\n      actions: read\n    concurrency:\n      group: stage2-owner-publication\n      cancel-in-progress: false\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: python -m pip install 'cryptography>=42,<47' PyYAML==6.0.2\n      - name: Materialize pinned evidence\n        env:\n          GH_TOKEN: ${{ github.token }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python v2/stage2_pinned_wave_materialize.py --output \"$RUNNER_TEMP/stage2-publish\"\n          git diff --exit-code\n      - uses: actions/upload-artifact@v4\n        with:\n          name: stage2-owner-publication-receipt\n          path: ${{ runner.temp }}/stage2-publish/stage2-receipt.json\n          if-no-files-found: error\n      - name: Validate physical proposal and publish isolated branch\n        env:\n          GH_TOKEN: ${{ github.token }}\n        run: |\n          set -euo pipefail\n          git fetch origin main\n          test \"$(git rev-parse HEAD)\" = \"$(git rev-parse origin/main)\"\n          python - <<'PY'\n          import json, shutil\n          from pathlib import Path\n          import os\n          root = Path(os.environ[\"RUNNER_TEMP\"]) / \"stage2-publish\"\n          parts = Path(\"v2/playlists/parts\")\n          proposal = root / parts\n          for p in parts.glob(\"*.m3u\"):\n              if not (proposal / p.name).is_file():\n                  p.unlink()\n          shutil.copytree(proposal, parts, dirs_exist_ok=True)\n          for f in (\"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8\", \"v2/ibo_authorized_change.json\"):\n              shutil.copyfile(root / f, f)\n          PY\n          python v2/test_playlist_invariants.py\n          PYTHONPATH=v2 python v2/main_actions_security_gate.py\n          git add -- MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 v2/playlists/parts/ v2/ibo_authorized_change.json\n          git diff --cached --quiet && exit 1\n          git config user.name \"github-actions[bot]\"\n          git config user.email \"41898282+github-actions[bot]@users.noreply.github.com\"\n          git commit -m \"build: verified owner Stage 2 physical proposal\"\n          gh auth setup-git\n          git push origin HEAD:refs/heads/bot/stage2-pinned-wave\n          echo \"Validated proposal branch: bot/stage2-pinned-wave\" >> \"$GITHUB_STEP_SUMMARY\""
        if ("  stage2-owner-publication:" + publisher).rstrip() != expected:
            return ["STAGE2_PUBLISHER_SCOPE_CHANGED"]
        source = prefix + "\n"
    problems=[]
    if not isinstance(source,str) or len(source)>200000:
        return ["NON_TEXT_OR_OVERSIZED"]
    import yaml

    try:
        doc=yaml.load(source,Loader=yaml.BaseLoader)
    except yaml.YAMLError:
        return ["UNPARSEABLE_YAML"]
    if not isinstance(doc,dict):
        return ["INVALID_WORKFLOW"]
    events=mapping(doc.get("on"))
    if filename==PARTS_BUILD:
        if set(events)!={"push","workflow_dispatch"} or mapping(events["push"]).get("branches")!=["main","command/ibo-*"]:
            return ["PARTS_BUILD_UNAPPROVED_TRIGGER"]
        paths=set(mapping(events["push"]).get("paths",[]))
        if paths!={"v2/playlist_parts_manager.py","v2/playlists/parts/**",".github/workflows/build_playlist_from_parts.yml"}:
            return ["PARTS_BUILD_UNAPPROVED_PATHS"]
        if mapping(doc.get("permissions"))!={"contents":"read"}:
            return ["PARTS_BUILD_EXCESSIVE_DEFAULT_PERMISSIONS"]
        jobs=mapping(doc.get("jobs"))
        if set(jobs)!={"build","command-branch"} or mapping(jobs["build"].get("permissions"))!={"contents":"write"}:
            return ["PARTS_BUILD_JOB_PERMISSIONS_CHANGED"]
        if jobs["build"].get("if")!="false && github.ref == 'refs/heads/main' && !contains(github.event.head_commit.message, '[skip ci]')":
            return ["PARTS_BUILD_MAIN_ONLY_REQUIRED"]
        command_job = mapping(jobs.get("command-branch"))
        if (command_job.get("if") !=
                "false && startsWith(github.ref, 'refs/heads/command/ibo-') && github.actor == 'Madsc55'"
                or mapping(command_job.get("permissions")) != {"contents":"write"}):
            return ["PARTS_BUILD_COMMAND_BRANCH_GUARD_CHANGED"]
        command_required = (
            "git diff --name-status origin/main...HEAD",
            "git merge-base origin/main HEAD",
            "A\\tv2/playlists/parts/pending_command.json",
            "expected_git_blob_sha",
            "assert request.get(\"action\") in {\"move\", \"copy\", \"reorder\", \"archive\", \"remove\", \"mark\", \"recount\", \"add\", \"restore\"}",
            "python v2/channel_command_engine.py --request v2/playlists/parts/pending_command.json --apply",
            "rm -- v2/playlists/parts/pending_command.json",
            "python v2/playlist_parts_manager.py auto",
            "python v2/test_playlist_invariants.py",
            'git push origin "HEAD:refs/heads/${GITHUB_REF_NAME}"',
            "git diff --cached --name-only",
        )
        if not all(fragment in source for fragment in command_required):
            return ["PARTS_BUILD_COMMAND_BRANCH_VALIDATION_CHANGED"]
        required=("python v2/channel_command_engine.py --request v2/playlists/parts/pending_command.json --apply",
                  "rm -- v2/playlists/parts/pending_command.json",
                  "python v2/playlist_parts_manager.py auto",
                  "python v2/test_playlist_invariants.py",
                  "git add -- MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 v2/playlists/parts/",
                  'branch="automation/ibo-parts-',
                  'git switch -c "$branch"',
                  "gh auth setup-git",
                  'git push origin "HEAD:refs/heads/$branch"',
                  'echo "Validated proposal branch: $branch" >> "$GITHUB_STEP_SUMMARY"')
        if not all(fragment in source for fragment in required):
            return ["PARTS_BUILD_VALIDATION_OR_WRITE_SCOPE_CHANGED"]
        if "push origin HEAD:main" in source or "push origin main" in source:
            return ["PARTS_BUILD_DIRECT_MAIN_PUSH_FORBIDDEN"]
        if "gh pr create" in source or "gh workflow run" in source:
            return ["PARTS_BUILD_BOT_PR_OR_DISPATCH_FORBIDDEN"]
        if "pull_request_target" in source or "schedule:" in source:
            return ["PARTS_BUILD_UNTRUSTED_TRIGGER"]
        return []
    if filename==PASS1:
        if set(mapping(doc.get("on")))!={"workflow_dispatch"}:
            return ["PASS1_MANUAL_ONLY_REQUIRED"]
        if mapping(doc.get("permissions"))!={"contents":"read"}:
            return ["PASS1_READ_ONLY_REQUIRED"]
        if set(mapping(doc.get("jobs")))!={"cleanup"}:
            return ["PASS1_JOB_CHANGED"]
        if ("v2/cleanup_epg_logo_pass1.py" not in source or "pass1-cleanup-results" not in source or "actions/upload-artifact@v4" not in source):
            return ["PASS1_ARTIFACT_INVARIANTS_CHANGED"]
        if MUTATION.search(source) or PERSISTED.search(source):
            return ["PASS1_WRITE_FORBIDDEN"]
        return []
    if filename=="ibo-authorized-500.yml":
        if set(events)!={"workflow_dispatch"}:
            return ["ONE_TIME_TRIGGER_CHANGED"]
        if mapping(doc.get("permissions"))!={"contents":"write","pull-requests":"write"}:
            return ["ONE_TIME_PERMISSIONS_CHANGED"]
        if set(mapping(doc.get("jobs")))!={"import"}:
            return ["ONE_TIME_JOB_CHANGED"]
        if not legacy_owner_dispatch(doc,events,"import","OWNER_REVIEW_LEGACY_IBO_IMPORT"):
            return ["ONE_TIME_OWNER_CONFIRMATION_REQUIRED"]
        if ("14136864383" not in source or "python3 v2/import_every_archive_both_systems.py --old-repo /tmp/old-madsc-tv --scan-dir /tmp/all-scan" not in source or "python3 v2/test_playlist_invariants.py" not in source or "v2/ibo_authorized_change.json" not in source):
            return ["ONE_TIME_IMPORT_INVARIANTS_CHANGED"]
        return [] if hashlib.sha256(source.encode("utf-8")).hexdigest()=="443991e6acc7ee0534e7367225c79315852690c92de714c942ab9748cb495c1f" else ["ONE_TIME_PUBLISHER_SCOPE_CHANGED"]
    if filename=="run_move_685.yml":
        # One explicitly authorized manual-only writer. Never run on push/PR.
        if set(events)!={"workflow_dispatch"}:
            return ["685_UNAPPROVED_TRIGGER"]
        if mapping(doc.get("permissions"))!={"contents":"write","pull-requests":"write","actions":"read"}:
            return ["685_WRONG_PERMISSIONS"]
        if set(mapping(doc.get("jobs")))!={"preview-685"}:
            return ["685_UNEXPECTED_JOB"]
        if not legacy_owner_dispatch(doc,events,"preview-685","OWNER_REVIEW_LEGACY_685_MOVE"):
            return ["685_OWNER_CONFIRMATION_REQUIRED"]
        required=("v2/unlock_and_move_685.py", "44842556117",
                  "git switch -c", "gh pr create --base main",
                  "git push origin", "git diff --exit-code",
                  "actions/upload-artifact@v4")
        if not all(fragment in source for fragment in required):
            return ["685_PUBLISHER_INVARIANTS_CHANGED"]
        if "refs/heads/main" in source or "git push origin main" in source:
            return ["685_DIRECT_MAIN_WRITE_FORBIDDEN"]
        return [] if hashlib.sha256(source.encode("utf-8")).hexdigest()=="5ceafcecd49cf78b874cec54d2e606001163dfcb2e373ad82fcce27686f8dab1" else ["685_PUBLISHER_SCOPE_CHANGED"]
    if filename=="sort-turkic-top.yml":
        # Exact owner-authorized offline proposal; never write protected main.
        return [] if source == "name: Offline Turkic archive prefix\non:\n  push:\n    branches: [main]\n    paths:\n      - v2/sort_turkic_top.py\n      - .github/workflows/sort-turkic-top.yml\npermissions:\n  contents: write\n  actions: read\njobs:\n  sort:\n    if: github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55' && github.ref == 'refs/heads/main'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 10\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n          fetch-depth: 0\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: python -m pip install 'cryptography>=42,<47' PyYAML==6.0.2\n      - uses: actions/download-artifact@v4\n        with:\n          name: v2-497-existing-audit-preview\n          run-id: 44842556117\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/locked\n      - name: Prepare offline physical reorder\n        run: |\n          set -euo pipefail\n          PYTHONPATH=v2:. python -m v2.sort_turkic_top --locked \"$RUNNER_TEMP/locked/manifest.json\" --output \"$RUNNER_TEMP/sorted\"\n          python - <<'PY'\n          import os, shutil\n          from pathlib import Path\n          root = Path(os.environ[\"RUNNER_TEMP\"]) / \"sorted\"\n          parts = Path(\"v2/playlists/parts\")\n          for p in parts.glob(\"*.m3u\"):\n              if not (root / parts / p.name).is_file():\n                  p.unlink()\n          shutil.copytree(root / parts, parts, dirs_exist_ok=True)\n          for f in (\"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8\", \"v2/ibo_authorized_change.json\"):\n              shutil.copyfile(root / f, f)\n          PY\n          python v2/test_playlist_invariants.py\n          PYTHONPATH=v2 python v2/main_actions_security_gate.py\n      - name: Publish isolated physical proposal for required PR checks\n        env:\n          GH_TOKEN: ${{ github.token }}\n        run: |\n          set -euo pipefail\n          git fetch origin main\n          test \"$(git rev-parse HEAD)\" = \"$(git rev-parse origin/main)\"\n          git add -- MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 v2/playlists/parts/ v2/ibo_authorized_change.json\n          if git diff --cached --quiet; then exit 0; fi\n          git config user.name \"github-actions[bot]\"\n          git config user.email \"41898282+github-actions[bot]@users.noreply.github.com\"\n          git commit -m \"build: offline Turkish Turkic archive prefix\"\n          gh auth setup-git\n          git push origin \"HEAD:refs/heads/automation/turkic-prefix-${GITHUB_RUN_ID}\"\n" else ["OFFLINE_SORT_SCOPE_CHANGED"]
    allowed=({"push","pull_request","workflow_dispatch"} if filename==GATE else
             {"push","pull_request","workflow_dispatch"} if filename==OFFLINE_CI else
             {"push","workflow_dispatch"} if filename==SAFETY else
             {"pull_request"} if filename==OFFLINE else
             {"pull_request","workflow_dispatch"} if filename==HISTORICAL_AUDIT else
             {"workflow_dispatch"})
    # Only the owner-approved hourly, read-only foreign archive schedule.
    # No scheduled writer, PR publisher, or other workflow receives an exception.
    scheduled_archive = filename == OFFLINE_CI and events.get("schedule") == [{"cron":"17 * * * *"}]
    if scheduled_archive:
        allowed = allowed | {"schedule"}
        scheduled_jobs = mapping(doc.get("jobs"))
        approved_conditions = {"foreign-archive-plan":"github.ref == 'refs/heads/main' && (github.event_name == 'schedule' || (github.event_name == 'push' && (contains(github.event.head_commit.message, '[foreign-archive-deep]') || contains(github.event.head_commit.message, '[foreign-live-20261127]') || contains(github.event.head_commit.message, '[foreign-archive-live]'))))","foreign-archive-audit":"(github.event_name == 'push' || github.event_name == 'schedule') && github.ref == 'refs/heads/main' && needs.foreign-archive-plan.result == 'success' && needs.foreign-archive-plan.outputs.matrix != '' && needs.foreign-archive-plan.outputs.matrix != '[]'","foreign-archive-wave-review":"(github.event_name == 'push' || github.event_name == 'schedule') && github.ref == 'refs/heads/main' && needs.foreign-archive-audit.result == 'success'"}
        for name, condition in approved_conditions.items():
            job = mapping(scheduled_jobs.get(name))
            if job.get("if") != condition or any(v == "write" for v in mapping(job.get("permissions")).values()):
                problems.append("ARCHIVE_SCHEDULE_SCOPE_CHANGED")
        for name, job in scheduled_jobs.items():
            if name in approved_conditions or name == "offline-tests":
                continue
            condition = str(mapping(job).get("if", ""))
            # Dependent jobs cannot run unless their guarded prerequisites run.
            if "github.event_name == 'push'" not in condition and not mapping(job).get("needs"):
                problems.append("ARCHIVE_SCHEDULE_UNGUARDED_JOB")
    if set(events)!=allowed:
        problems.append("UNAPPROVED_TRIGGER")
    if any(e in events for e in ("pull_request_target","workflow_run","repository_dispatch")) or ("schedule" in events and not scheduled_archive):
        problems.append("UNTRUSTED_AUTOMATIC_EVENT")
    if "push" in events:
        cfg=mapping(events["push"])
        if filename==GATE:
            if set(cfg.get("branches",[]))!={"main",STAGING}:
                problems.append("MAIN_GATE_WRONG_PUSH_BRANCHES")
        elif filename==OFFLINE_CI:
            pass  # Offline test-only CI is allowed on pushes.
        elif filename=="owner-turkic-prefix-live.yml":
            if cfg != {"branches":["main"]}:
                problems.append("OWNER_PREFIX_WRONG_PUSH_SCOPE")
        elif filename==SAFETY:
            if "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8" not in set(cfg.get("paths",[])):
                problems.append("PLAYLIST_SAFETY_MISSING_PATH")
        else:
            problems.append("UNAPPROVED_PUSH")
    if "pull_request" in events:
        if filename==OFFLINE:
            if set(mapping(events["pull_request"]).get("paths",[]))!={
                "v2/ibo_single_playlist_transfer.py",
                "v2/ibo_archive_operation_ledger.py",
                "v2/test_ibo_archive_operation_ledger.py",
                "v2/test_ibo_single_playlist_transfer.py",
                "v2/test_ibo_single_playlist_real_data.py",
                ".github/workflows/ibo-single-playlist-transfer-offline.yml",
            }:
                problems.append("OFFLINE_TEST_PATHS_CHANGED")
        elif filename==HISTORICAL_AUDIT:
            if set(mapping(events["pull_request"]).get("paths",[]))!={
                "v2/audit_489_historical_inventory.py",
                ".github/workflows/issue-489-historical-audit.yml",
            }:
                problems.append("HISTORICAL_AUDIT_PATHS_CHANGED")
        elif filename==OFFLINE_CI:
            pass  # Offline CI tests every pull request.
        elif filename!=GATE or set(mapping(events["pull_request"]).get("branches",[]))!={"main"}:
            problems.append("UNAPPROVED_PR_TRIGGER")
    perms=mapping(doc.get("permissions"))
    if perms.get("contents")!="read":
        problems.append("DEFAULT_CONTENTS_NOT_READ_ONLY")
    if any(value=="write" for value in perms.values()):
        problems.append("WORKFLOW_HAS_WRITE_PERMISSION")
    jobs=mapping(doc.get("jobs"))
    if not jobs:
        problems.append("NO_JOBS")
    # #497: the historical 685-entry retry accepts untrusted remote URLs.
    # Do not let any workflow run ffprobe/FFmpeg until DNS/IP/redirect/HLS
    # egress restrictions have passed explicit offline security acceptance.
    # Fail closed on newly added jobs as well as removal of the hold.
    if filename=="owner-turkic-prefix-live.yml":
        if source != "name: OWNER_DIRECT_COMMAND - Live Turkish Turkic Foreign Archive Prefix\non:\n  workflow_dispatch:\npermissions:\n  contents: read\n  actions: read\nconcurrency:\n  group: owner-turkic-prefix-live\n  cancel-in-progress: false\njobs:\n  prefix:\n    # Owner scope 2026-12-03: foreign archive is excluded; preserve existing runs.\n    # Future reactivation requires separate explicit owner authorization.\n    if: ${{ false }}\n    runs-on: ubuntu-24.04\n    timeout-minutes: 350\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: python -m pip install 'cryptography>=42,<47' PyYAML==6.0.2\n      - run: PYTHONPATH=v2:. python -m unittest -v v2.test_owner_prefix_live v2.test_paket3_scoped_checkpoint v2.test_shared_url_safe_probe\n      - run: sudo apt-get update && sudo apt-get install -y --no-install-recommends ffmpeg\n      - uses: actions/download-artifact@v4\n        with:\n          name: v2-497-existing-audit-preview\n          run-id: 44842556117\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/locked\n      - name: Execute owner authorized scoped live reorder\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python -m v2.owner_prefix_live --locked \"$RUNNER_TEMP/locked/manifest.json\" --output \"$RUNNER_TEMP/owner-prefix\"\n          git diff --exit-code\n      - uses: actions/upload-artifact@v4\n        with:\n          name: owner-turkic-prefix-physical-proposal\n          path: ${{ runner.temp }}/owner-prefix/\n          if-no-files-found: error\n          retention-days: 7\n":
            problems.append("OWNER_PREFIX_EXACT_WORKFLOW_REQUIRED")
    if filename=="full_autonomous_pipeline.yml":
        # Exact reviewed owner-only proposal workflow, not a production writer.
        approved_source="name: Full Autonomous Discovery and Acceptance\non:\n  workflow_dispatch:\n    inputs:\n      max_candidates:\n        description: 'Maximum new candidates per run (1–3)'\n        default: '1'\n        type: string\npermissions:\n  contents: read\n  actions: read\nconcurrency:\n  group: autonomous-playlist\n  cancel-in-progress: false\njobs:\n  acceptance:\n    if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && github.repository == 'Madsc55/MADSC55-TV-V2' && github.actor == 'Madsc55'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 90\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          persist-credentials: false\n      - uses: actions/setup-python@v5\n        with:\n          python-version: '3.12'\n      - run: |\n          python -m pip install -r v2/requirements-production-runtime.txt\n          python -m pip check\n          PYTHONPATH=v2:. python -m v2.production_runtime_check owner\n      - name: Validate admission and policy before any network sampling\n        run: PYTHONPATH=v2:. python -m unittest -v v2.test_block3_turkic_admission v2.test_package_b_acceptance v2.test_shared_url_safe_probe\n      - name: Install local-only decoder\n        run: sudo apt-get update && sudo apt-get install -y --no-install-recommends ffmpeg\n      - uses: actions/download-artifact@v4\n        with:\n          name: v2-497-existing-audit-preview\n          run-id: 44842556117\n          github-token: ${{ github.token }}\n          path: ${{ runner.temp }}/locked\n      - name: Discover and prepare verified additions to canonical YEDEKLER\n        env:\n          MAX_CANDIDATES: ${{ inputs.max_candidates }}\n        run: |\n          set -euo pipefail\n          umask 077\n          PYTHONPATH=v2:. python -m v2.owner_turkic_live --locked \"$RUNNER_TEMP/locked/manifest.json\" --output \"$RUNNER_TEMP/proposal\" --limit \"$MAX_CANDIDATES\"\n          git diff --exit-code\n      - uses: actions/upload-artifact@v4\n        with:\n          name: verified-turkic-canonical-proposal\n          path: ${{ runner.temp }}/proposal/\n          if-no-files-found: error\n          retention-days: 7\n"
        held=set(jobs)=={"acceptance"} and mapping(jobs.get("acceptance")).get("if")=="${{ false }}"
        if not held and source!=approved_source:
            problems.append("AUTONOMOUS_PIPELINE_SECURITY_HOLD_REQUIRED")
    if filename=="v2-yedekler-av-audit.yml":
        retry=jobs.get("retry")
        if (set(jobs)!={"retry"} or not isinstance(retry,dict)
                or retry.get("if")!="${{ false }}"):
            problems.append("UNSAFE_685_LIVE_RETRY_NOT_SUSPENDED")
    for job in jobs.values():
        if not isinstance(job,dict):
            problems.append("INVALID_JOB")
            continue
        if any(v=="write" for v in mapping(job.get("permissions")).values()):
            problems.append("JOB_HAS_WRITE_PERMISSION")
    # Connector-only publication: CI never receives the former publisher secret
    # or an exception to the git mutation prohibition.
    if filename == OFFLINE_CI and ("V2_PLAYLIST_PUBLISH_TOKEN" in source
            or re.search(r"\bgh\s+(?:pr\s+(?:create|merge)|auth\s+setup-git)\b", source)):
        problems.append("CI_PUBLISHER_FORBIDDEN")
    if MUTATION.search(source):
        problems.append("GIT_MUTATION_COMMAND")
    if PERSISTED.search(source):
        problems.append("PERSISTED_CHECKOUT_WRITE_CREDENTIALS")
    if filename in WRITER_SUSPENDED:
        if set(jobs)!={"protected-read-only-check"}:
            problems.append("ORIGINAL_PRODUCTION_WRITER_REENABLED")
        if "production writer suspended" not in str(doc.get("name","")).lower():
            problems.append("PRODUCTION_WRITER_NOT_MARKED_SUSPENDED")
    return problems

def preserves_record_multiplicity(original, candidate):
    """Ensure an authorized non-removal edit cannot silently lose repeated records."""
    from collections import Counter
    before, after = Counter(original), Counter(candidate)
    return all(after[record] >= count for record, count in before.items())

def category_count_normalized(record):
    """Normalize only the visible numeric suffix; preserve every other byte."""
    head, sep, rest = record.partition(b"\n")
    pattern = re.compile(rb'(group-title\s*=\s*")([^"]*)(")', re.I)
    match = pattern.search(head)
    if match is None:
        raise ValueError("Missing group title")
    label = re.sub(rb'\s*\(\d+\)\s*\Z', b'', match.group(2))
    return head[:match.start(2)] + label + head[match.end(2):] + sep + rest


def safe_national_copy(original, candidate, spec):
    """Only exact missing active records may be appended to ULUSAL-HEPSİ."""
    from channel_command_engine import key, record_url, record_name, set_label, archive_sort_key
    from playlist_parts_manager import category
    from collections import Counter
    try:
        if not spec["request"].startswith("OWNER_DIRECT_COMMAND:"):
            return False
        target = key("ULUSAL-HEPSİ")
        allowed = {key(n) for n in ("FAVORİLER", "FAVORİLER 1", "FAVORİLER 2",
                   "SİNEMA", "HABER", "SPOR", "BELGESEL", "ÇOCUK", "MÜZİK", "YEREL", "DİNİ")}
        positions = [i for i, r in enumerate(original) if key(category(r)) == target]
        n = len(candidate) - len(original)
        if not positions or not 1 <= n <= 2000 or positions != list(range(positions[0], positions[-1]+1)):
            return False
        end = positions[-1]+1
        existing = {record_url(original[i]) for i in positions}
        eligible = {set_label(r, "") for r in original if key(category(r)) in allowed}
        national = candidate[positions[0]:end+n]
        old_counts = Counter(set_label(original[i], "") for i in positions)
        new_counts = Counter(set_label(r, "") for r in national)
        if old_counts - new_counts:
            return False
        remaining = new_counts - old_counts
        if sum(remaining.values()) != n:
            return False
        additions = []
        for r in national:
            token = set_label(r, "")
            if remaining[token]:
                additions.append(r)
                remaining[token] -= 1
        urls = [record_url(r) for r in additions]
        if len(set(urls)) != n or existing.intersection(urls):
            return False
        if any(set_label(r, "") not in eligible for r in additions):
            return False
        if Counter(spec["channels"]) != Counter(record_name(r) for r in additions):
            return False
        label = re.sub(r"\s*\(\d+\)\s*$", "", category(original[positions[0]])).strip() + f" ({len(positions)+n})"
        if any(category(r) != label for r in additions):
            return False
        expected = [set_label(r,label) if key(category(r)) == target else r for r in original]
        if candidate == expected[:end] + additions + expected[end:]:
            return True
        return (candidate[:positions[0]] == expected[:positions[0]]
                and candidate[end+n:] == expected[end:]
                and Counter(national) == Counter(expected[positions[0]:end] + additions)
                and national == sorted(national, key=archive_sort_key))
    except (ValueError, KeyError, TypeError, UnicodeError, IndexError):
        return False


def safe_favorite_copy(original, candidate):
    """No missing channels; additions may only copy existing streams to FAVORİLER."""
    from collections import Counter
    try:
        old = Counter(map(category_count_normalized, original))
        new = Counter(map(category_count_normalized, candidate))
        if any(new[record] < n for record, n in old.items()):
            return False
        extras = new - old
        if sum(extras.values()) > 2000:
            return False

        def without_group(rec):
            return re.sub(rb'group-title\s*=\s*"[^"]*"', b'group-title="<EXISTING>"',
                          rec, count=1, flags=re.I)

        known = {without_group(rec) for rec in old}
        for rec in extras:
            head = rec.splitlines()[0].decode("utf-8")
            matched = re.search(r'group-title\s*=\s*"([^"]+)"', head, re.I)
            if matched is None or "FAVORİLER" not in matched.group(1).upper():
                return False
            if without_group(rec) not in known:
                return False
        return True
    except (ValueError, UnicodeError, TypeError):
        return False


def safe_channel_move(original, candidate):
    """Owner-approved category moves/recounts must preserve every underlying record."""
    from collections import Counter
    try:
        def without_group(record):
            return re.sub(rb'group-title\s*=\s*"[^"]*"',
                          b'group-title="<PRESERVED>"', record, count=1, flags=re.I)
        return Counter(map(without_group, original)) == Counter(
            map(without_group, candidate))
    except (ValueError, UnicodeError, TypeError):
        return False



def safe_exact_cgtn_archive_copy_removal(original, candidate):
    """Only TÜRK ARŞİVİ #30 and #31, with the exact foreign copy preserved."""
    from channel_command_engine import COUNT_SUFFIX, key, record_name, set_label
    from playlist_parts_manager import category
    if len(candidate) != len(original) - 2:
        return False
    try:
        labels = [category(row) for row in original]
        groups = [key(label) for label in labels]
        archive = [i for i, group in enumerate(groups) if group == key("TÜRK ARŞİVİ")]
        if len(archive) < 31:
            return False
        selected = archive[29:31]
        first, second = (original[i] for i in selected)
        if first != second or record_name(first) != "CGTN DOCUMENTARY 576P SD":
            return False
        exact = set_label(first, "")
        twins = [i for i, row in enumerate(original) if set_label(row, "") == exact]
        if len(twins) != 3 or sum(groups[i] == key("YABANCI ARŞİVİ") for i in twins) != 1:
            return False
        label = f"{COUNT_SUFFIX.sub('', labels[archive[0]]).strip()} ({len(archive)-2})"
        expected = [set_label(row, label) if groups[i] == key("TÜRK ARŞİVİ") else row
                    for i, row in enumerate(original) if i not in selected]
        return candidate == expected
    except (ValueError, UnicodeError, TypeError):
        return False


def safe_exact_bein_iz_archive_copy_removal(original, candidate):
    """Retain the archive record and remove its two exact active copies only."""
    from channel_command_engine import COUNT_SUFFIX, key, record_name, set_label
    from playlist_parts_manager import category
    if len(candidate) != len(original) - 2:
        return False
    try:
        labels = [category(row) for row in original]
        groups = [key(label) for label in labels]
        sources = {key("BELGESEL"), key("YEDEKLER")}
        archive = key("TÜRK ARŞİVİ")
        matching = [i for i, row in enumerate(original)
                    if groups[i] == archive and record_name(row) == "BEIN IZ HD TR"]
        if len(matching) != 1:
            return False
        exact = set_label(original[matching[0]], "")
        twins = [i for i, row in enumerate(original) if set_label(row, "") == exact]
        if len(twins) != 3 or {groups[i] for i in twins} != sources | {archive}:
            return False
        selected = {i for i in twins if groups[i] in sources}
        counts = {group: groups.count(group) - 1 for group in sources}
        expected = [
            set_label(row, f"{COUNT_SUFFIX.sub('', labels[i]).strip()} ({counts[groups[i]]})")
            if groups[i] in sources else row
            for i, row in enumerate(original) if i not in selected
        ]
        return candidate == expected
    except (ValueError, UnicodeError, TypeError):
        return False


def safe_exact_flash_haber_removal(original, candidate):
    """Owner-authorized removal of only the broken ULUSAL #43 URL and its copies."""
    try:
        from playlist_parts_manager import category
        groups = [category(r) for r in original]
        ulusal = [i for i, g in enumerate(groups) if g == "🇹🇷 ULUSAL-HEPSİ (409)"]
        if len(original) != 18334 or len(candidate) != 18330 or len(ulusal) != 409:
            return False
        target = original[ulusal[42]]
        if hashlib.sha256(target).hexdigest() != "604cdcda81ec3b82f25b8cde8f9ab04976fe56bbd9b090c752389de65a3f9274":
            return False
        def stream(r):
            return next((line for line in r.splitlines()[1:] if line.startswith((b"http://", b"https://"))), None)
        url = stream(target)
        if not url:
            return False
        selected = [i for i, r in enumerate(original) if stream(r) == url]
        expected_groups = ["⭐ FAVORİLER (66)","🇹🇷 ULUSAL-HEPSİ (409)","📺 HABER (74)","🗂️ YEDEKLER (1563)"]
        if len(selected) != 4 or sorted(groups[i] for i in selected) != sorted(expected_groups):
            return False
        labels = {"⭐ FAVORİLER (66)":"⭐ FAVORİLER (65)","🇹🇷 ULUSAL-HEPSİ (409)":"🇹🇷 ULUSAL-HEPSİ (408)","📺 HABER (74)":"📺 HABER (73)","🗂️ YEDEKLER (1563)":"🗂️ YEDEKLER (1562)"}
        expected = []
        for i, r in enumerate(original):
            if i in selected:
                continue
            if groups[i] in labels:
                r = re.sub(rb'group-title="[^"]*"', b'group-title="' + labels[groups[i]].encode("utf-8") + b'"', r, count=1)
            expected.append(r)
        return candidate == expected
    except (ValueError, TypeError, IndexError, UnicodeError, KeyError):
        return False


def safe_single_ana_removal(original, candidate, record_sha256):
    """Verify exactly one named record removal; preserve all other records and order."""
    if len(original) != len(candidate) + 1:
        return False
    try:
        matching = [i for i, rec in enumerate(original)
                    if hashlib.sha256(rec).hexdigest() == record_sha256
                    and b'group-title="ANA AR' in rec.splitlines()[0]
                    and rec.splitlines()[0].endswith(b",GEM Sport")]
        if len(matching) != 1:
            return False
        i = matching[0]
        expected = original[:i] + original[i+1:]
        return [category_count_normalized(r) for r in expected] == [
            category_count_normalized(r) for r in candidate]
    except (ValueError, TypeError, IndexError):
        return False


def safe_exact_mc_tv_pair_removal(original, candidate, record_hashes):
    """Only the two explicitly identified MC TV records may be removed."""
    if len(original) != len(candidate) + 2 or len(record_hashes) != 2 or len(set(record_hashes)) != 2:
        return False
    try:
        matches = []
        for name, digest in zip((b"MC TV", b"MC TV (720P)"), record_hashes):
            found = [i for i, rec in enumerate(original)
                     if hashlib.sha256(rec).hexdigest() == digest
                     and b'group-title="ANA AR' in rec.splitlines()[0]
                     and rec.splitlines()[0].endswith(b"," + name)]
            if len(found) != 1:
                return False
            matches.extend(found)
        if len(set(matches)) != 2:
            return False
        expected = [r for i, r in enumerate(original) if i not in matches]
        return [category_count_normalized(r) for r in expected] == [
            category_count_normalized(r) for r in candidate]
    except (ValueError, TypeError, IndexError):
        return False

def safe_exact_yedekler_failed_prefix(original, candidate):
    """Exact read-only scan run 45441455673, verified summary job 138617413589."""
    try:
        if len(original) != 18330 or len(candidate) != len(original):
            return False
        positions = set([46,93,191,208,209,213,241,251,263,307,335,374,377,383,384,503,507,524,550,551,556,563,564,565,566,568,636,683,716,727,734,737,739,742,754,806,819,829,835,845,848,869,888,889,977,1327,1332,1362,1370,1419,1479,1490,1524,1525,1554])
        index = 0
        expected = []
        for r in original:
            head, sep, tail = r.partition(b"\n")
            if re.search(rb'group-title="[^"]*YEDEKLER', head):
                index += 1
                if index in positions:
                    meta, comma, name = head.rpartition(b",")
                    if not comma or name.startswith("❌".encode("utf-8")):
                        return False
                    r = meta + comma + "❌ ".encode("utf-8") + name + sep + tail
            expected.append(r)
        return index == 1562 and len(positions) == 55 and candidate == expected
    except (ValueError, TypeError, IndexError, UnicodeError):
        return False


def safe_exact_yedekler_quality_prefix(original, candidate):
    """Exact 14 quality-review marks from completed run 45457537617."""
    try:
        if len(original) != 18330 or len(candidate) != len(original):
            return False
        import hashlib
        hashes = {272:"eea57e02e30e2952ed66c0185d6de3ba38322fb2c2f3b2e0a80f6310107d0269",362:"43fd439f853e18507370356d84f7bd400743db844744f8d3500c4d3b54c251c8",435:"65f0546c528b79f8282cee75d211379699fc332df855977d32dc1733e0ccc6b6",436:"47ca37d7499c6ab489a93713d93a1bce0c91eea9ca67b616a2a73096f346eddc",582:"1e59a55abffc2d39a076b4e1d0f7c365f02a98473b7b832a7b8a7acf4828de16",583:"40bb083c6d49726c600d5dfe692b452014d48c0c5a4eee576a8404e87a6b64ac",587:"4c4e8da940975ec8825d81b613083d04a9848ab104eca9c6d7f24b3ebdb2b62f",854:"a1ebf2ceaa1335f6bb28c8b5d90be5f1c9a8b0c37a26a38019f7e5030c4b2e2e",971:"05cd824a41b71c078e07f69af0b539f2f761e3096104c5f6697d996056b4a961",1334:"9741c9b035517ceb4974ac2c0af5c6ad1a3d3ff0830a4dcc5a71bd2266b7badd",1448:"e004948fddc7becd84e3017d228fe8d9744b852301f61fc102fe763032fee576",1449:"214c5183758c65ccb52822450dfea8f573ec57a244899b15a8bd435a8903c5a5",1507:"493a4b54758dc85a0b4fb5bdb918162bf8268a62e80d398f590de2e0b394ff41",1508:"50465a6083b227fd5f1963bf8d6023d7b4042c56a9d290e1b4be23cb1cf44614"}
        expected = []
        position = 0
        for record in original:
            head, sep, tail = record.partition(b"\n")
            if re.search(rb'group-title="[^"]*YEDEKLER', head):
                position += 1
                if position in hashes:
                    if hashlib.sha256(record).hexdigest() != hashes[position]:
                        return False
                    meta, comma, name = head.rpartition(b",")
                    if not comma:
                        return False
                    mark = "🔵 " if position == 362 else "🟠 "
                    record = meta + comma + mark.encode("utf-8") + name + sep + tail
            expected.append(record)
        return position == 1562 and candidate == expected
    except (ValueError, TypeError, UnicodeError):
        return False


def safe_exact_yedekler_red_run(original, candidate):
    """Single exact snapshot rename, authorized by owner after AV run 45506727312."""
    if len(original) != 18330 or len(candidate) != len(original):
        return False
    count = changed = 0
    for before, after in zip(original, candidate):
        bh, bs, bt = before.partition(b"\n")
        ah, ass, at = after.partition(b"\n")
        if re.search(rb'group-title="[^"]*YEDEKLER', bh):
            count += 1
        if before == after:
            continue
        if not re.search(rb'group-title="[^"]*YEDEKLER', bh) or bs != ass or bt != at:
            return False
        bm, bc, bn = bh.rpartition(b",")
        am, ac, an = ah.rpartition(b",")
        if not bc or not ac or bm != am:
            return False
        clean = re.sub(r"^(?:(?:❌|🟠|🔵)\s*)+", "", bn.decode("utf-8"))
        if an != ("❌ " + clean).encode("utf-8"):
            return False
        changed += 1
    return count == 1562 and changed == 1048


def safe_exact_active_uppercase(original, candidate):
    """Only six explicitly reviewed display-name changes; all other bytes fixed."""
    if len(original) != len(candidate):
        return False
    names = {b"Aras TV (576p) [Not 24/7]", b"Haber61 TV (720p) [Not 24/7]", b"TV Den (576p) [Not 24/7]"}
    ids = {b"ArasTV.tr@SD", b"Haber61TV.tr@SD", b"TVDen.tr@SD"}
    groups = ('🇹🇷 ULUSAL-HEPSİ (427)'.encode(), '📍 YEREL (72)'.encode())
    seen = set()
    for before, after in zip(original, candidate):
        if before == after:
            continue
        head, sep, tail = before.partition(b"\n")
        meta, comma, name = head.rpartition(b",")
        matches = [(i, g) for i in ids for g in groups if b'tvg-id="'+i+b'"' in meta and b'group-title="'+g+b'"' in meta]
        if len(matches) != 1 or matches[0] in seen or name not in names or not comma:
            return False
        if after != meta + comma + name.upper() + sep + tail:
            return False
        seen.add(matches[0])
    return len(seen) == 6


def safe_exact_kanal7_turknet_logo(original, candidate):
    """Allow one reviewed logo insertion while preserving every other byte."""
    if len(original) != len(candidate):
        return False
    changes = [(old, new) for old, new in zip(original, candidate) if old != new]
    if len(changes) != 1:
        return False
    old, new = changes[0]
    old_head, newline, old_tail = old.partition(b"\n")
    new_head, _, _ = new.partition(b"\n")
    name = ",09.KANAL 7 TÜRKNET".encode()
    logo = b' tvg-logo="https://raw.githubusercontent.com/tv-logo/tv-logos/main/countries/turkey/kanal-7-tr.png"'
    return (
        old_head.endswith(name)
        and b"tvg-logo=" not in old_head
        and logo in new_head
        and new_head.replace(logo, b"", 1) == old_head
        and new == new_head + newline + old_tail
    )


def safe_exact_kanal7_turknet_name(original, candidate):
    """Only the existing YEDEKLER display suffix can change; all else is byte-stable."""
    from playlist_parts_manager import category, logical
    if len(original) != len(candidate):
        return False
    changes = [(old, new) for old, new in zip(original, candidate) if old != new]
    if len(changes) != 1:
        return False
    old, new = changes[0]
    try:
        if logical(category(old)) != "YEDEKLER":
            return False
        head, sep, body = old.partition(b"\n")
        meta, comma, display = head.rpartition(b",")
        suffix = b"\r" if head.endswith(b"\r") else b""
        if not comma or display != "09.KANAL 7 TÜRKNET".encode() + suffix:
            return False
        return new == meta + comma + b"KANAL 7" + suffix + sep + body
    except (ValueError, UnicodeError):
        return False


def safe_exact_four_backup_duplicates(original, candidate, spec):
    try:
        from channel_command_engine import (remove_four_exact_backup_duplicates,
            OWNER_FOUR_DUPLICATES_REQUEST, OWNER_FOUR_DUPLICATES_NAMES)
        return (spec["request"] == OWNER_FOUR_DUPLICATES_REQUEST
                and spec["channels"] == OWNER_FOUR_DUPLICATES_NAMES
                and candidate == remove_four_exact_backup_duplicates(original))
    except (ValueError, TypeError, KeyError, UnicodeError):
        return False


def safe_archive_status_cleanup(original, candidate, spec):
    """Allow only the owner's exact deterministic prefix cleanup and archive sort."""
    try:
        from channel_command_engine import clean_and_sort_archive_records
        return (spec["request"].startswith("OWNER_DIRECT_COMMAND:")
                and spec["channels"] == ["All four archive categories: remove status prefixes and sort"]
                and len(original) == len(candidate)
                and original != candidate
                and clean_and_sort_archive_records(original) == candidate)
    except (ValueError, UnicodeError, TypeError, KeyError):
        return False


def safe_backup_display_rename(original, candidate):
    """Only deterministic YEDEKLER display-name edits; every other byte stable."""
    try:
        from channel_command_engine import format_backup_display
        from playlist_parts_manager import category, logical
        if len(original) != len(candidate) or not original:
            return False
        changed = 0
        for before, after in zip(original, candidate):
            bhead, bsep, btail = before.partition(b"\n")
            ahead, asep, atail = after.partition(b"\n")
            if bsep != asep or btail != atail:
                return False
            if b"," not in bhead or b"," not in ahead:
                return False
            bmeta, _, bname = bhead.rpartition(b",")
            ameta, _, aname = ahead.rpartition(b",")
            if bmeta != ameta or category(before) != category(after):
                return False
            if logical(category(before)) == "YEDEKLER":
                wanted = format_backup_display(bname.decode("utf-8").strip()).encode("utf-8")
                if aname != wanted:
                    return False
            elif before != after:
                return False
            if before != after:
                changed += 1
        return changed > 0
    except (ValueError, UnicodeError, TypeError, KeyError):
        return False




def safe_exact_ana_566_move_uppercase(original, candidate):
    """One explicitly requested ANA #566 move and remaining ANA display-name uppercase."""
    try:
        if len(original) != 18333 or len(candidate) != len(original):
            return False
        ana = [i for i, r in enumerate(original) if b'group-title="ANA AR\xc5\x9e\xc4\xb0V (566)"' in r.splitlines()[0]]
        foreign = [i for i, r in enumerate(original) if b'group-title="YABANCI AR\xc5\x9e\xc4\xb0V\xc4\xb0 (15939)"' in r.splitlines()[0]]
        if len(ana) != 566 or len(foreign) != 15939:
            return False
        selected = ana[-1]
        if not original[selected].splitlines()[0].endswith(",".encode() + "ערוץ 13".encode()):
            return False
        def tag(rec, group):
            return re.sub(rb'group-title="[^"]*"', b'group-title="' + group.encode("utf-8") + b'"', rec, count=1)
        ana_set, foreign_set = set(ana), set(foreign)
        expected = []
        for i, rec in enumerate(original):
            if i == selected:
                continue
            if i in ana_set:
                head, sep, tail = rec.partition(b"\n")
                meta, comma, display = head.rpartition(b",")
                if not comma:
                    return False
                expected.append(tag(meta + comma + display.decode("utf-8").upper().encode("utf-8") + sep + tail, "ANA ARŞİV (565)"))
            elif i in foreign_set:
                expected.append(tag(rec, "YABANCI ARŞİVİ (15940)"))
                if i == foreign[-1]:
                    expected.append(tag(original[selected], "YABANCI ARŞİVİ (15940)"))
            else:
                expected.append(rec)
        return expected == candidate
    except (ValueError, TypeError, UnicodeError, IndexError):
        return False


def safe_exact_turk_archive_uppercase(original, candidate):
    """Explicit owner request: uppercase only TURK archive display names."""
    try:
        if len(original) != 18333 or len(candidate) != len(original):
            return False
        expected = []
        count = 0
        for rec in original:
            head, sep, tail = rec.partition(b"\n")
            if 'group-title="TÜRK ARŞİVİ (421)"'.encode("utf-8") in head:
                meta, comma, display = head.rpartition(b",")
                if not comma:
                    return False
                expected.append(meta + comma + display.decode("utf-8").upper().encode("utf-8") + sep + tail)
                count += 1
            else:
                expected.append(rec)
        return count == 421 and expected == candidate
    except (ValueError, TypeError, UnicodeError):
        return False


def safe_exact_owner_quarantine_139(base, candidate, spec):
    """Exact OWNER-authorized quarantine; no generic write exception."""
    from collections import Counter
    from playlist_parts_manager import split_records, category
    try:
        if (hashlib.sha256(base).hexdigest() != "9a545080cc0df3d6ad05292c741915d1ac58d7e9b742dd9d2faf61d77ae14f95"
                or hashlib.sha256(candidate).hexdigest() != "361e816c21f7c301b33671f3655296ddd01a865ad69f3441c1153fed28ad8525"
                or spec["base_sha256"] != hashlib.sha256(base).hexdigest()
                or spec["result_sha256"] != hashlib.sha256(candidate).hexdigest()
                or spec["operation"] != "owner_commands" or spec["owner_override"] is not True
                or spec["request"] != "OWNER_DIRECT_COMMAND: apply explicit command queue"):
            return False
        command = spec["command"]
        if (command["action"] != "owner_commands" or command["owner_override"] is not True
                or command["base_count"] != 18412 or command["result_count"] != 18412):
            return False
        h0, old = split_records(base)
        h1, new = split_records(candidate)
        target = "⚠️ ÇALIŞMAYANLAR"
        logical = lambda r: re.sub(r" \([0-9]+\)$", "", category(r))
        strip = lambda r: re.sub(rb'group-title="[^"\r\n]+"', b'group-title=""', r, count=1)
        if h0 != h1 or len(old) != len(new) or len(old) != 18412:
            return False
        approved = [[155,0],[721,0],[847,0],[873,0],[1515,0],[1627,0],[1397,0],[1653,0],[1891,0],[1327,0],[1523,0],[1683,0],[1861,0],[1900,0],[1982,0],[1983,0],[1143,0],[61,1],[117,1],[408,1],[1795,1],[405,1],[1783,1],[1790,1],[1695,0],[1667,0],[1520,0],[1547,0],[1554,0],[1812,0],[468,0],[624,0],[1798,0],[966,0],[1652,0],[1971,1],[948,0],[1030,0],[1970,1],[1192,0],[1193,0],[1446,1],[1699,1],[18,1],[81,1],[196,1],[509,1],[991,1],[992,1],[995,1],[989,0],[1259,0],[1577,0],[1584,0],[1591,0],[1596,0],[392,1],[634,1],[1716,1],[1717,1],[1377,0],[922,0],[986,0],[1021,0],[1090,0],[1183,0],[1564,0],[1263,0],[270,0],[738,0],[1261,0],[1262,0],[1316,0],[1365,0],[1374,0],[1760,0],[1761,0],[1857,0],[2042,0],[964,0],[1355,0],[1619,0],[1589,0],[1186,0],[1681,0],[1116,0],[1735,0],[990,0],[238,0],[613,0],[614,0],[854,0],[1463,0],[1709,0],[1944,0],[128,0],[566,0],[773,0],[774,0],[778,0],[41,0],[92,0],[130,0],[567,0],[781,0],[769,0],[782,0],[64,0],[120,0],[132,0],[783,0],[784,0],[787,0],[133,0],[788,0],[131,0],[786,0],[24,0],[494,0],[1985,0],[23,0],[84,0],[497,0],[1988,0],[496,0],[1987,0],[1911,0],[1912,0],[1881,0],[1990,0],[2047,0],[2048,0],[2079,0],[218,0],[730,0],[1094,0],[1703,0],[1040,0],[1708,0]]
        rows = command["commands"]
        if len(rows) != 139 or len({c["audit_position"] for c in rows}) != 139:
            return False
        moved = []
        for c, (p, failed) in zip(rows, approved):
            r = old[p-1]
            name = r.splitlines()[0].rsplit(b",",1)[-1].decode()
            urls = [x.strip().decode() for x in r.splitlines()[1:] if x.strip() and not x.startswith(b"#")]
            if (c["audit_position"] != p or c["action"] != "move_channel"
                    or c["category"] != target or c["source"] != logical(r)
                    or c["original_category"] != category(r)
                    or c["record_sha256"] != hashlib.sha256(r).hexdigest()
                    or c["name"] != name or urls != [c["url"]]
                    or c["audit_status"] != ("NOT_WORKING_IN_SAMPLES" if failed else "DEAD_ENDPOINT_SAMPLE")
                    or "YABANCI" in logical(r) or "ANA ARŞİV" in logical(r)):
                return False
            moved.append(r)
        if set(spec["channels"]) != {c["name"] for c in rows}:
            return False
        if [r for r in new if "YABANCI" in logical(r)] != [r for r in old if "YABANCI" in logical(r)]:
            return False
        if Counter(map(strip, old)) != Counter(map(strip, new)):
            return False
        if [strip(r) for r in new if logical(r) == target] != list(map(strip, moved)):
            return False
        selected = {p for p, _ in approved}
        return Counter((logical(r), strip(r)) for p,r in enumerate(old,1) if p not in selected) == Counter((logical(r), strip(r)) for r in new if logical(r) != target)
    except (ValueError, TypeError, KeyError, IndexError, UnicodeError, AttributeError):
        return False


def safe_exact_active_ibo_ids(root, candidate, spec):
    """Bind the reviewed 16-record identity correction and its 22 parts."""
    if spec != {
        "operation": "metadata",
        "base_sha256": "37edb81b9804dec0fa7db975a11d6c6d46ebf6c50616b82ab282fbecddc40a7a",
        "result_sha256": "54e8f02063df7e057087cedffc68faf38b339b637b4b1ee89d95d4fe1c3b036a",
        "request": (
            "OWNER: Aktif İBO kapsamındaki kimlik çakışmalarında doğrulanmış ana adresi koru, "
            "güvenli alternatifleri ayır ve riskli grupları atla."
        ),
        "channels": [
            "NUMBER1 TV", "A SPOR", "SEMERKAND TV", "POWER TÜRK TV",
            "DREAM TÜRK", "DİYANET TV", "TRT MÜZİK", "HT SPOR",
        ],
    }:
        return False
    try:
        from playlist_parts_manager import verified_parts

        rebuilt, manifest = verified_parts(root / "v2/playlists/parts")
        return (
            rebuilt == candidate
            and hashlib.sha256(candidate).hexdigest() == spec["result_sha256"]
            and manifest["source_sha256"] == spec["base_sha256"]
            and manifest["total_records"] == 18058
            and len(manifest["entries"]) == 22
        )
    except (OSError, ValueError, TypeError, KeyError):
        return False


def safe_owner_command_replay(base, candidate, spec):
    """Common OWNER authorization: exact revision and deterministic scoped replay."""
    if spec.get("operation") == "owner_commands":
        return safe_exact_owner_quarantine_139(base, candidate, spec)
    try:
        from channel_command_engine import bind_git_blob_revision, operate
        command = spec["command"]
        if (not isinstance(command, dict) or command.get("owner_override") is not True
                or command.get("request") != spec["request"]
                or not spec["request"].startswith("OWNER_DIRECT_COMMAND:")
                or not command.get("expected_git_blob_sha")):
            return False
        command = bind_git_blob_revision(base, command)
        output, _, report = operate(base, command)
        return (output == candidate and output != base
                and spec["channels"] == (report["selected"][:2000] or ["All category count labels"]))
    except (ValueError, TypeError, KeyError, IndexError, UnicodeError):
        return False


def safe_exact_itasli_backup_removal(original, candidate):
    backups = [i for i, row in enumerate(original) if b'YEDEKLER (1375)' in row.splitlines()[0]]
    if len(backups) != 1375:
        return False
    index = backups[519]
    target = original[index]
    if (hashlib.sha256(target).hexdigest() != "29c1c50f4606133b26164381263145c7834698d6d0d719407f456caa0e4172bf"):
        return False
    return candidate == [row.replace(b'group-title="\xf0\x9f\x97\x82\xef\xb8\x8f YEDEKLER (1375)"', b'group-title="\xf0\x9f\x97\x82\xef\xb8\x8f YEDEKLER (1374)"', 1) if i in backups else row for i, row in enumerate(original) if i != index]

def safe_exact_backup_move_remove(original, candidate):
    """One explicitly authorized move of ten backup records and removal of FLASH TV."""
    try:
        from playlist_parts_manager import category, logical
        groups = [logical(category(r)) for r in original]
        backups = [i for i,g in enumerate(groups) if g == "YEDEKLER"]
        foreign = [i for i,g in enumerate(groups) if g.startswith("YABANCI ARŞİVİ")]
        if len(backups) != 592 or len(foreign) != 15929 or len(original) != len(candidate)+1:
            return False
        moved = [backups[n-1] for n in (277,297,428,460,461,558,567,580,584,592)]
        deleted = backups[308]
        if not original[deleted].splitlines()[0].endswith(b",FLASH TV"):
            return False
        def tag(record, label):
            return re.sub(rb'group-title="[^"]*"', b'group-title="' + label.encode() + b'"', record, count=1)
        expected = []
        for i, record in enumerate(original):
            if i == deleted or i in moved:
                continue
            if groups[i] == "YEDEKLER":
                expected.append(tag(record, "🗂️ YEDEKLER (581)"))
            elif groups[i].startswith("YABANCI ARŞİVİ"):
                expected.append(tag(record, "YABANCI ARŞİVİ (15939)"))
                if i == foreign[-1]:
                    expected.extend(tag(original[j], "YABANCI ARŞİVİ (15939)") for j in moved)
            else:
                expected.append(record)
        return expected == candidate
    except (ValueError, TypeError, IndexError, UnicodeError):
        return False

def safe_exact_sozcu_dual_move(original, candidate):
    """Only owner-authorized backup #8 to the ends of ULUSAL and HABER."""
    try:
        from playlist_parts_manager import category
        y, u, h = "🗂️ YEDEKLER (1564)", "🇹🇷 ULUSAL-HEPSİ (408)", "📺 HABER (73)"
        y2, u2, h2 = "🗂️ YEDEKLER (1563)", "🇹🇷 ULUSAL-HEPSİ (409)", "📺 HABER (74)"
        groups = [category(r) for r in original]
        if len(original) != 18333 or len(candidate) != 18334:
            return False
        if (groups.count(y), groups.count(u), groups.count(h)) != (1564, 408, 73):
            return False
        selected = [i for i, g in enumerate(groups) if g == y][7]
        if not original[selected].splitlines()[0].endswith(b",SOZCU TV 1080P FHD"):
            return False
        def tag(record, label):
            return re.sub(rb'group-title="[^"]*"', b'group-title="' + label.encode("utf-8") + b'"', record, count=1)
        expected = []
        for i, (record, group) in enumerate(zip(original, groups)):
            if i == selected:
                continue
            if group in (y, u, h):
                label = {y:y2, u:u2, h:h2}[group]
                expected.append(tag(record, label))
                if group in (u, h) and i == max(j for j, g in enumerate(groups) if g == group):
                    expected.append(tag(original[selected], label))
            else:
                expected.append(record)
        return expected == candidate
    except (ValueError, TypeError, IndexError, UnicodeError):
        return False


def safe_category_reorder(original, candidate):
    """Reorder and counter changes cannot mutate or delete existing records."""
    from collections import Counter
    try:
        return Counter(map(category_count_normalized, original)) == Counter(
            map(category_count_normalized, candidate))
    except (ValueError, UnicodeError, TypeError):
        return False


def safe_provisional_metadata_append(original, candidate, proof, locked_inventory, quarantine, spec):
    """Only trusted metadata-derived exact YEDEKLER suffix additions, no media claims."""
    from channel_command_engine import key, record_url, record_name, set_label
    from playlist_parts_manager import category
    from urllib.parse import urlsplit
    try:
        if hashlib.sha256(locked_inventory).hexdigest() != "b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc":
            return False
        locked = json.loads(locked_inventory)["retry_queue"]
        banned = json.loads(quarantine)["entries"]
        if len(locked) != 685 or len(banned) != 48:
            return False
        blocked = {r["url_sha256"] for r in locked} | {hashlib.sha256(r["url"].encode()).hexdigest() for r in banned}
        if any(not re.fullmatch(r"[a-f0-9]{64}", v) for v in blocked):
            return False
        n = len(candidate) - len(original)
        if not 0 < n <= 2500 or proof["added"] != n or proof["deleted"] != 0 or proof["live_tests"] != 0 or proof["live_accepted"] is not False or proof["published"] is not False:
            return False
        if proof["base_sha256"] != spec["base_sha256"] or proof["result_sha256"] != spec["result_sha256"]:
            return False
        rows = proof["candidate_evidence"]
        if len(rows) != n or spec["channels"] != [row["name"] for row in rows]:
            return False
        target = key("YEDEKLER")
        pos = [i for i,r in enumerate(original) if key(category(r)) == target]
        if not pos or pos != list(range(pos[0],pos[-1]+1)):
            return False
        last = pos[-1]+1
        additions = candidate[last:last+n]
        label = re.sub(r"\s*\(\d+\)\s*$","",category(original[pos[0]])).strip() + " (" + str(len(pos)+n) + ")"
        expected = [set_label(r,label) if key(category(r)) == target else r for r in original]
        if candidate != expected[:last] + additions + expected[last:]:
            return False
        seen = {record_url(r) for r in original}
        origins = {"TR","AZ","CY-NORTH","TM","KZ","UZ","KG"}
        providers = {"github","gist","gitlab","codeberg","youtube","official_tv"}
        for row, record in zip(rows,additions):
            url = record_url(record)
            p = urlsplit(url)
            digest = hashlib.sha256(url.encode()).hexdigest()
            if (url in seen or digest in blocked or p.scheme not in ("http","https") or not p.hostname or p.username or p.password
                    or any(ord(ch)<32 for ch in url) or row["origin"] not in origins or row["provider"] not in providers
                    or row["url_sha256"] != digest or row["record_sha256"] != hashlib.sha256(record).hexdigest()
                    or row["name"] != record_name(record)
                    or category(record) != label or len(record.splitlines()) != 2
                    or record.splitlines()[0] != ('#EXTINF:-1 group-title="'+label+'" x-av-status="UNVERIFIED",'+row["name"]).encode()):
                return False
            seen.add(url)
        return True
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError):
        return False


def trusted_package_a_append(root, original, candidate, spec):
    """Read the exact receipt from a completed main-only CI run, never PR data."""
    import subprocess
    import tempfile
    match = re.fullmatch(r"OWNER_DIRECT_COMMAND: provisional metadata-only Turkish/Turkic YEDEKLER admission run ([1-9][0-9]{0,19})",spec["request"])
    if not match:
        return False
    run_id = match.group(1)
    repo = "Madsc55/MADSC55-TV-V2"
    try:
        run = json.loads(subprocess.check_output(["gh","api","repos/"+repo+"/actions/runs/"+run_id],cwd=root,timeout=30))
        if (run["event"] != "push" or run["head_branch"] != "main" or run["conclusion"] != "success"
                or run["path"].split("@")[0] != ".github/workflows/ci.yml" or run["repository"]["full_name"] != repo):
            return False
        if subprocess.run(["git","merge-base","--is-ancestor",run["head_sha"],"origin/main"],cwd=root,timeout=30).returncode:
            return False
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            subprocess.check_call(["gh","run","download",run_id,"--repo",repo,"--name","package-a-metadata-receipt","--dir",str(path/"proof")],cwd=root,timeout=60)
            subprocess.check_call(["gh","run","download","44842556117","--repo",repo,"--name","v2-497-existing-audit-preview","--dir",str(path/"locked")],cwd=root,timeout=60)
            proof = json.loads((path/"proof/receipt.json").read_text())
            if proof["run_id"] != run_id:
                return False
            quarantine = subprocess.check_output(["git","show","origin/main:v2/archives/test001_quarantined_48.json"],cwd=root,timeout=30)
            return safe_provisional_metadata_append(original,candidate,proof,(path/"locked/manifest.json").read_bytes(),quarantine,spec)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError):
        return False


def pinned_prefix_copy(root, original, candidate, spec):
    """Exact owner-authorized copy of the #924 prefix, preserving all originals."""
    import subprocess
    import tempfile
    from channel_command_engine import key, record_url, record_name, set_label
    from playlist_parts_manager import split_records, category, checksum
    if spec["request"] != "OWNER_DIRECT_COMMAND: copy pinned PR 924 prefix to YEDEKLER without deletion":
        return False
    try:
        historic = subprocess.check_output(["git","show","f7ef2edccccee0a120e1e04ce7421ad69f05cde9:MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"],cwd=root,timeout=30)
        foreign = key("YABANCI ARŞİVİ")
        target = key("YEDEKLER")
        prefix = [r for r in split_records(historic)[1] if key(category(r)) == foreign][:187]
        if len(prefix) != 187:
            return False
        with tempfile.TemporaryDirectory() as temp:
            subprocess.check_call(["gh","run","download","44842556117","--repo","Madsc55/MADSC55-TV-V2","--name","v2-497-existing-audit-preview","--dir",temp],cwd=root,timeout=60)
            locked = (Path(temp)/"manifest.json").read_bytes()
        if checksum(locked) != "b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc":
            return False
        holds = json.loads(locked)["retry_queue"]
        banned = json.loads(subprocess.check_output(["git","show","origin/main:v2/archives/test001_quarantined_48.json"],cwd=root,timeout=30))["entries"]
        if len(holds)!=685 or len(banned)!=48:
            return False
        blocked = {r["url_sha256"] for r in holds} | {checksum(r["url"].encode()) for r in banned}
        expected, names = build_pinned_prefix_copy(original,prefix,blocked)
        return bool(names) and candidate == expected and spec["channels"] == names
    except (OSError,ValueError,TypeError,KeyError,IndexError,subprocess.SubprocessError):
        return False


def build_pinned_prefix_copy(original, prefix, blocked):
    from owner_metadata_filter import excluded_record
    from channel_command_engine import key, record_url, record_name, set_label
    from playlist_parts_manager import category, checksum
    target, foreign = key("YEDEKLER"), key("YABANCI ARŞİVİ")
    positions = [i for i,r in enumerate(original) if key(category(r)) == target]
    if not positions or positions != list(range(positions[0],positions[-1]+1)):
        raise ValueError("Missing or noncontiguous backup category")
    existing = {category_count_normalized(r) for r in original if key(category(r)) == foreign}
    seen = {record_url(original[i]) for i in positions}
    selected = []
    for r in prefix:
        if key(category(r)) != foreign or category_count_normalized(r) not in existing or excluded_record(r):
            continue
        url = record_url(r)
        if url in seen or checksum(url.encode()) in blocked:
            continue
        selected.append(r)
        seen.add(url)
    label = re.sub(r"\s*\(\d+\)\s*$","",category(original[positions[0]])).strip() + " (" + str(len(positions)+len(selected)) + ")"
    last = positions[-1]+1
    updated = [set_label(r,label) if key(category(r)) == target else r for r in original]
    return updated[:last]+[set_label(r,label) for r in selected]+updated[last:], [record_name(r) for r in selected]


def setup_protected_diff(base_state, changed):
    """The trusted base hold forbids protected data edits even on an OWNER PR."""
    scope=base_state.get("owner_scope_20261222",{})
    plan=base_state.get("owner_nine_step_plan_20261223",{})
    held=(scope.get("setup_only") is not False or scope.get("release_requires_new_owner_order") is not False
          or plan.get("physical_channel_writes_enabled") is not True)
    fixed={"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8","YEDEKLER_PLAYLISTESI.m3u8",
           "v2/ibo_authorized_change.json","v2/owner_cleanup_protection.json",
           "v2/playlists/channel_status.json"}
    prefixes=("v2/playlists/parts/","v2/archives/","archive/","yedekler/")
    return held and any(p in fixed or p.startswith(prefixes) for p in changed)


def audit(root=ROOT):
    root=Path(root)
    folder=root/".github/workflows"
    found={p.name for p in folder.iterdir() if p.is_file() and p.suffix in (".yml",".yaml")}
    expected=ORIGINAL_FILES|{"v2-step7-existing-health.yml",PASS1,GATE,OFFLINE,HISTORICAL_AUDIT,HEALTH_REPORT,OFFLINE_CI,PARTS_BUILD,"full_autonomous_pipeline.yml","autonomous_discovery_readonly.yml","v2-stage6-grouped-acceptance.yml","ibo-authorized-500.yml","v2-offline-import-15.yml","run_move_685.yml","owner-turkic-prefix-live.yml","sort-turkic-top.yml","gitlab-manual-source-acceptance.yml","v2-setup-22-live-acceptance.yml","v2-active-target-tv-audit.yml","v2-existing-turkish-repair-plan.yml","v2-controlled-turkish-repair.yml","package-a-source-receipts.yml","v2-priority79-main-audit.yml","package8-live-discovery.yml","paket-b-audit-bridge.yml","stream-health-monitor.yml","owner-chat-preview.yml"}
    errors={}
    import os
    if os.environ.get("GITHUB_EVENT_NAME")=="pull_request":
        from v2.setup_scope_guard import _unique
        import subprocess
        try:
            base=json.loads(subprocess.check_output(["git","show","origin/main:v2/tasks/state.json"],cwd=root),object_pairs_hook=_unique)
            changed=subprocess.check_output(["git","diff","--name-only","-z","origin/main","--"],cwd=root).decode().split("\0")
            if setup_protected_diff(base,changed):
                from v2.owner_exact_quarantine_release import is_owner_chat_pr, verify_release_files
                # Only exact trusted-base OWNER release bytes on an authenticated
                # chat proposal may pass this hold. Every other gate below runs.
                event_path=os.environ.get("GITHUB_EVENT_PATH")
                event=json.loads(Path(event_path).read_text(),object_pairs_hook=_unique) if event_path else {}
                from v2.owner_chat_move import policy_enabled,verify_candidate
                paths=[p for p in changed if p]
                if not (is_owner_chat_pr(event,os.environ) and
                        (verify_release_files(root,paths,base) or
                         (policy_enabled(base) and verify_candidate(root,paths,event)))):
                    errors["OWNER_SETUP_HOLD"]=["PROTECTED_DATA_CHANGE_FORBIDDEN_DURING_SETUP"]
        except (OSError,ValueError,TypeError,AttributeError,subprocess.CalledProcessError):
            errors["OWNER_SETUP_HOLD"]=["TRUSTED_BASE_HOLD_UNVERIFIED"]
    if found!=expected:
        errors["WORKFLOW_INVENTORY"]={"missing":sorted(expected-found),
                                      "unexpected":sorted(found-expected)}
    for name in sorted(found&expected):
        workflow_path = folder/name
        if workflow_path.is_symlink():
            errors[name]=["SYMLINK_WORKFLOW_FORBIDDEN"]
            continue
        issues=audit_one(name,workflow_path.read_text(encoding="utf-8"))
        if issues:
            errors[name]=issues
    path=root/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
    if not path.is_file():
        errors["PLAYLIST"]=["MISSING"]
    else:
        b=path.read_bytes()
        blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
        if blob!=EXPECTED_BLOB:
            # Compare with approved main; only YEDEKLER order may change.
            import subprocess
            from collections import Counter
            try:
                base=subprocess.check_output(
                    ["git","show","origin/main:MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"],cwd=root)
            except (OSError,subprocess.CalledProcessError):
                errors["PLAYLIST"]=["APPROVED_BASELINE_UNAVAILABLE"]
            else:
                def parse(data):
                    chunks=data.splitlines(keepends=True)
                    header=[]
                    records=[]
                    for line in chunks:
                        if line.startswith(b"#EXTINF:"):
                            records.append([line])
                        elif records:
                            records[-1].append(line)
                        else:
                            header.append(line)
                    return b"".join(header),[b"".join(r) for r in records]
                h0,r0=parse(base)
                h1,r1=parse(b)
                # An unchanged playlist is always safe relative to the reviewed
                # main branch, even when the historical fixed blob and the
                # former 1087-entry YEDEKLER layout are no longer current.
                # This does NOT authorize any playlist modifications.
                if b == base:
                    continue_playlist_audit = False
                else:
                    continue_playlist_audit = True
                def backup(record):
                    return "YEDEKLER (1087)" in record.splitlines()[0].decode("utf-8")
                old=[r for r in r0 if backup(r)]
                new=[r for r in r1 if backup(r)]
                reorder_ok=(h0==h1 and len(old)==1087 and len(new)==1087 and
                    Counter(r0)==Counter(r1) and
                    [r for r in r0 if not backup(r)]==[r for r in r1 if not backup(r)] and
                    old[:2]==new[:2] and
                    [backup(r) for r in r0]==[backup(r) for r in r1])
                # Exact, user-authorized 2500/15574 batch migration. This is not
                # a general exemption: verify the immutable source, preserved
                # non-backup records, ordered first batch and queued remainder.
                def batch_migration_ok():
                    try:
                        source=(root/"v2/yedekler_batch/YEDEKLER_ARCHIVE.m3u8").read_bytes()
                        archive=(root/"v2/yedekler_batch/ANA_ARSIV.m3u8").read_bytes()
                        state=json.loads((root/"v2/yedekler_batch/state.json").read_text(encoding="utf-8"))
                        hs,rs=parse(source)
                        ha,ra=parse(archive)
                        def is_backup(rec):
                            return b'group-title="\\xf0\\x9f\\x97\\x82\\xef\\xb8\\x8f YEDEKLER (18074)"' in rec.splitlines()[0]
                        def relabel(rec, old_label, new_label):
                            return rec.replace(old_label, new_label, 1)
                        old_label='🗂️ YEDEKLER (18074)'.encode()
                        new_label='🗂️ YEDEKLER (2500)'.encode()
                        archive_label='🗄️ ANA ARŞİV (15574)'.encode()
                        originals=[rec for rec in r0 if old_label in rec.splitlines()[0]]
                        expected_first=[relabel(rec,old_label,new_label) for rec in rs[:2500]]
                        expected_archive=[relabel(rec,old_label,archive_label) for rec in rs[2500:]]
                        return (hashlib.sha1(b"blob "+str(len(base)).encode()+b"\0"+base).hexdigest()=="710070b4bc93c74eb9a753849449c03a0b40d9d0"
                            and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()=="7e2b996e2c7eb286d196750f28e0e6ec155f89fc"
                            and hashlib.sha256(source).hexdigest()=="d72ac1e6bf27982862e23e06957222a9abaf7b03f0fab01edc2147144b50be5c"
                            and state.get("source_sha256")==hashlib.sha256(source).hexdigest()
                            and state.get("total")==18074
                            and len(rs)==18074 and len(originals)==18074 and originals==rs
                            and len(ra)==15574 and ra==expected_archive
                            and h0==h1 and hs==ha==h0
                            and len(r1)==3338
                            and [rec for rec in r1 if new_label in rec.splitlines()[0]]==expected_first
                            and [rec for rec in r1 if new_label not in rec.splitlines()[0]]==[rec for rec in r0 if old_label not in rec.splitlines()[0]]
                            and len(state.get("status",{}))==2500
                            and all(state["status"].get(str(i))=="TEST" for i in range(1,2501)))
                    except (OSError,ValueError,TypeError,KeyError):
                        return False
                # One-time, exact-baseline confirmed-404 removal. Never permit
                # arbitrary additions, reordering, or changes to YEDEKLER.
                def confirmed_404_cleanup_ok():
                    from ibo_single_playlist_transfer import inventory, category
                    # Bind to the reviewed main inventory rather than a stale
                    # blob SHA from an earlier version of main.
                    from ibo_single_playlist_transfer import inventory
                    if inventory(base) != {
                        "YEDEKLER": 1792, "ANA": 15574, "TURK": 424,
                        "YABANCI": 284, "OTHER": 838, "TOTAL": 18912,
                    }:
                        return False
                    if h0 != h1 or len(r0) - len(r1) != 575:
                        return False
                    old_yedekler = [r for r in r0 if category(r.splitlines()[0].decode("utf-8")) == "YEDEKLER"]
                    new_yedekler = [r for r in r1 if category(r.splitlines()[0].decode("utf-8")) == "YEDEKLER"]
                    if old_yedekler != new_yedekler or len(old_yedekler) != 1792:
                        return False
                    ordered = iter(r0)
                    if not all(any(old == record for old in ordered) for record in r1):
                        return False
                    return inventory(b) == {
                        "YEDEKLER": 1792, "ANA": 15018, "TURK": 422,
                        "YABANCI": 279, "OTHER": 826, "TOTAL": 18337,
                    }
                # Exact previously generated 685-entry migration, with immutable
                # input/output digests and record-count preservation.
                def authorized_685_migration_ok():
                    if hashlib.sha256(base).hexdigest()!="6c4c06e4c5188f0868552a15fe0e2a78beee30bd6eb86b7b7d666338e29f29fc":
                        return False
                    if hashlib.sha256(b).hexdigest()!="203274453ef09bf5a87c25374275127367eb79e75c351ce738fa788be6c52da4":
                        return False
                    if h0!=h1 or len(r0)!=18337 or len(r1)!=18337:
                        return False
                    from ibo_single_playlist_transfer import inventory
                    before=inventory(base)
                    after=inventory(b)
                    return (before.get("YEDEKLER")==1792 and
                            before.get("TOTAL")==18337 and
                            after.get("YEDEKLER")==1107 and
                            after.get("ANA")==before.get("ANA")+685 and
                            after.get("TOTAL")==18337 and
                            all(after.get(k)==before.get(k) for k in ("TURK","YABANCI","OTHER")))
                # Owner-requested category-counter correction only. Require the
                # entire playlist to match byte-for-byte after exactly these
                # three label substitutions; no URL, ordering or record edits.
                def category_counter_correction_ok():
                    if h0 != h1 or len(r0) != 18337 or len(r1) != 18337:
                        return False
                    replacements = (
                        ('group-title="🗂️ YEDEKLER (1792)"', 'group-title="🗂️ YEDEKLER (1107)"'),
                        ('group-title="ANA ARŞİV (15574)"', 'group-title="ANA ARŞİV (15703)"'),
                        ('group-title="ANA ARŞİV"', 'group-title="ANA ARŞİV (15703)"'),
                    )
                    normalized = base
                    for old_label, new_label in replacements:
                        normalized = normalized.replace(old_label.encode("utf-8"), new_label.encode("utf-8"))
                    return (normalized != base and b == normalized
                            and base.count('group-title="🗂️ YEDEKLER (1792)"'.encode()) == 1107
                            and b.count('group-title="🗂️ YEDEKLER (1107)"'.encode()) == 1107
                            and b.count('group-title="ANA ARŞİV (15703)"'.encode()) == 15703)
                # Owner-authorized alphabetical reorder of ANA ARŞİV only.
                # Every record must be byte-identical and non-archive slots unchanged.
                def ana_archive_alphabetical_sort_ok():
                    from collections import Counter
                    import unicodedata
                    from ibo_single_playlist_transfer import category
                    if h0 != h1 or len(r0) != 18337 or len(r1) != 18337:
                        return False
                    def archive_indices(records):
                        return [i for i, record in enumerate(records)
                                if category(record.splitlines()[0].decode("utf-8")) == "ANA"]
                    indices = archive_indices(r0)
                    if len(indices) != 15703 or archive_indices(r1) != indices:
                        return False
                    if Counter(r0) != Counter(r1):
                        return False
                    slots = set(indices)
                    if any(r0[i] != r1[i] for i in range(len(r0)) if i not in slots):
                        return False
                    def key(record):
                        name = record.splitlines()[0].decode("utf-8").rsplit(",", 1)[-1].strip()
                        lower = name.casefold()
                        normalized = unicodedata.normalize("NFKD", lower)
                        normalized = "".join(c for c in normalized if not unicodedata.combining(c))
                        normalized = normalized.translate(str.maketrans({"ı": "i", "æ": "ae", "œ": "oe"}))
                        return normalized, lower
                    # Exact reviewed sorted artifact, in addition to the
                    # byte-preservation and category-slot checks above.
                    git_blob = hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
                    return git_blob == "aaeb2bc9d7bc1a109068e76df513416e609d9e3f"
                # Authorized lossless parts migration: one reviewed PR reorders
                # the whole ANA ARŞİV block after YEDEKLER, retaining all bytes,
                # multiplicities and internal order. The manifest binds the exact
                # original main SHA and hashes of every generated part.
                def canonical_parts_move_ok():
                    try:
                        from playlist_parts_manager import category as part_category, logical
                        import re
                        if h0 != h1 or len(r0) != len(r1) or len(r0) != 18337:
                            return False
                        def group(record):
                            return logical(part_category(record))
                        from collections import Counter
                        if Counter(r0) != Counter(r1):
                            return False
                        if Counter(map(group, r0)) != Counter(map(group, r1)):
                            return False
                        if Counter(map(group, r1))["YEDEKLER"] != 1107 or Counter(map(group, r1))["ANA ARŞİV"] != 15703:
                            return False
                        archive = [x for x in r0 if group(x) == "ANA ARŞİV"]
                        remaining = [x for x in r0 if group(x) != "ANA ARŞİV"]
                        insertion = max(i for i, x in enumerate(remaining) if group(x) == "YEDEKLER") + 1
                        if r1 != remaining[:insertion] + archive + remaining[insertion:]:
                            return False
                        parts_dir = root / "v2/playlists/parts"
                        manifest = json.loads((parts_dir / "manifest.json").read_text(encoding="utf-8"))
                        if (manifest.get("version") != 1
                                or manifest.get("total_records") != 18337
                                or manifest.get("source_sha256") != hashlib.sha256(base).hexdigest()
                                or manifest.get("header_hex") != h0.hex()):
                            return False
                        parts = []
                        names = []
                        for entry in manifest["entries"]:
                            name = entry["file"]
                            # Strict four-digit basename only; reject separators and traversal.
                            if not re.fullmatch(r"[0-9]{4}\.m3u", name):
                                return False
                            payload = (parts_dir / name).read_bytes()
                            if hashlib.sha256(payload).hexdigest() != entry["sha256"]:
                                return False
                            if len([line for line in payload.splitlines() if line.startswith(b"#EXTINF:")]) != entry["records"]:
                                return False
                            if any(group(x) != entry["group"] for x in parse(payload)[1]):
                                return False
                            names.append(name)
                            parts.append(payload)
                        if len(names) != len(set(names)) or set(names) != {p.name for p in parts_dir.glob("*.m3u")}:
                            return False
                        return b == h1 + b"".join(parts)
                    except (OSError,ValueError,TypeError,KeyError,UnicodeError,IndexError,AttributeError):
                        return False
                parts_move_ok = continue_playlist_audit and canonical_parts_move_ok()
                archive_sort_ok = continue_playlist_audit and ana_archive_alphabetical_sort_ok()
                counter_correction_ok = continue_playlist_audit and category_counter_correction_ok()
                move_685_ok = continue_playlist_audit and authorized_685_migration_ok()
                def exact_owner_cleanup_20261212_ok():
                    try:
                        spec=json.loads((root/"v2/ibo_authorized_change.json").read_text(encoding="utf-8"))
                        if spec != {"operation":"remove","request":"OWNER_DIRECT_COMMAND: archive 257 failed active originals, repair BEYAZ TV 2 FHD and TV8.5 2 FHD from existing backups, remove remaining 255 only.","base_sha256":"d306fec4e7d9ea2740f61390c49ab7e62b4ce0501208981f7943de1f100346f4","result_sha256":"765261f97376de97bc86c0adb9944e85dc84599138ce859342099bb986a79b82","channels":["BEYAZ TV 2 FHD","TV8.5 2 FHD"]}:
                            return False
                        if hashlib.sha256(base).hexdigest()!=spec["base_sha256"] or hashlib.sha256(b).hexdigest()!=spec["result_sha256"] or h0!=h1:
                            return False
                        positions=[1,3,7,10,14,19,20,22,23,24,27,28,31,40,41,44,45,48,53,54,56,59,60,62,63,64,66,68,73,75,78,82,84,86,92,95,96,101,102,105,107,109,110,111,113,118,120,121,127,128,130,131,132,133,136,137,141,142,143,145,147,148,149,153,162,163,166,173,181,182,183,186,187,193,198,200,201,203,210,211,217,220,221,225,227,230,231,236,239,241,242,243,244,251,257,258,270,273,274,275,286,287,288,292,298,304,306,308,311,312,313,317,318,319,323,326,333,338,341,342,345,348,349,350,360,376,391,392,395,397,403,404,407,408,411,416,420,421,423,428,431,433,434,439,441,445,446,447,448,449,450,454,458,459,460,462,471,472,477,483,484,485,486,487,488,489,492,493,494,496,497,501,503,506,507,509,510,515,520,521,522,523,525,527,528,529,531,541,542,550,556,557,564,568,569,570,572,574,578,582,584,585,586,587,590,592,593,616,620,622,623,624,625,626,627,629,631,634,636,637,641,647,652,656,663,664,666,667,699,700,701,706,708,710,711,715,716,718,719,720,722,723,731,732,733,737,739,742,743,747,750,751,759,761,768,777,779]
                        repairs={181:933,496:2030}
                        if len(r0)!=18435 or len(r1)!=18180 or len(positions)!=257 or len(set(positions))!=257:
                            return False
                        snapshot=root/"archive/snapshots/cleanup_20261212"
                        archived=parse((snapshot/"deleted_and_replaced.m3u").read_bytes())[1]
                        if archived != [r0[p-1] for p in positions]:
                            return False
                        source=json.loads((snapshot/"source_receipts.json").read_text(encoding="utf-8"))
                        if source != {"schema":1,"baseline_sha256":"d306fec4e7d9ea2740f61390c49ab7e62b4ce0501208981f7943de1f100346f4","result_sha256":"765261f97376de97bc86c0adb9944e85dc84599138ce859342099bb986a79b82","source_runs":[48886744473,48895172838],"scope":"existing backup provenance only; no new source or independent identity certification","repairs":[{"name":"BEYAZ TV 2 FHD","original_position":181,"backup_position":933},{"name":"TV8.5 2 FHD","original_position":496,"backup_position":2030}]}:
                            return False
                        def url(record):
                            urls=[line for line in record.splitlines(keepends=True) if line.startswith((b"http://",b"https://"))]
                            if len(urls)!=1:
                                raise ValueError("ambiguous URL")
                            return urls[0]
                        expected=[]
                        for p,record in enumerate(r0,1):
                            if p in repairs:
                                replacement=r0[repairs[p]-1]
                                if b"YEDEKLER" not in replacement.splitlines()[0]:
                                    return False
                                name={181:b"BEYAZ TV 2 1080P FHD",496:b"TV8.5 2 1080P FHD"}[p]
                                if not record.splitlines()[0].endswith(b","+name) or not replacement.splitlines()[0].endswith(b","+name):
                                    return False
                                expected.append(record.replace(url(record),url(replacement),1))
                            elif p not in positions:
                                expected.append(record)
                        if expected!=r1:
                            return False
                        from playlist_parts_manager import verified_parts
                        rebuilt,parts_manifest=verified_parts(root/"v2/playlists/parts")
                        return rebuilt==b and parts_manifest["total_records"]==18180
                    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError):
                        return False
                def exact_owner_dedup_23_ok():
                    try:
                        spec = json.loads((root/"v2/ibo_authorized_change.json").read_text(encoding="utf-8"))
                        if spec != {"operation":"remove","request":"OWNER_DIRECT_COMMAND: remove exactly 23 byte-identical same-category duplicates with AV evidence in runs 48886744473 and 48895172838; preserve all other records.","base_sha256":"765261f97376de97bc86c0adb9944e85dc84599138ce859342099bb986a79b82","result_sha256":"f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf","channels":["ATV 4 480P SD","ATV 6 360P SD","ATV 7 360P SD","SHOW TV 1080P FHD","STAR TV 2 720P HD","STAR TV 4 720P HD","TRT TÜRK 2 720P HD","TRT TÜRK 1440P QHD","HABERTÜRK 2 1080P FHD","HABERTÜRK 3 1080P FHD","HABERTÜRK 4 1080P FHD","TRT HABER 4 720P HD","TRT HABER 1440P QHD","TRT ÇOCUK 2 1080P FHD","DREAM TÜRK 1 720P HD","DREAM TÜRK 2 720P HD","DREAM TÜRK 720P HD","TRT MÜZİK 1440P QHD","DİYANET TV 2 1080P FHD","DİYANET TV 1080P FHD","SAT 7 TÜRK 360P SD","SEMERKAND TV 1 1080P FHD","SEMERKAND TV 2 1080P FHD"]}:
                            return False
                        if h0 != h1 or len(r0) != 18180 or len(r1) != 18157 or hashlib.sha256(base).hexdigest() != spec["base_sha256"] or hashlib.sha256(b).hexdigest() != spec["result_sha256"]:
                            return False
                        pairs = [[98,99],[100,101],[102,103],[266,267],[269,270],[272,273],[318,319],[320,321],[365,392],[366,393],[367,394],[383,398],[384,399],[431,437],[438,468],[439,469],[440,470],[465,471],[519,532],[520,533],[526,534],[528,535],[529,536]]
                        positions = {q for p,q in pairs}
                        if len(positions) != 23 or any(p in positions or r0[p-1] != r0[q-1] for p,q in pairs):
                            return False
                        if r1 != [record for i,record in enumerate(r0,1) if i not in positions]:
                            return False
                        folder = root/"archive/snapshots/dedup_20261212_23"
                        backup = (folder/"duplicates.m3u").read_bytes()
                        if hashlib.sha256(backup).hexdigest() != "be9024949c7700a365a03767a0c3a8194e97c4bb02fb409a31e2fd6772a78d4e" or backup != h0 + b"".join(r0[q-1] for p,q in pairs):
                            return False
                        receipt = json.loads((folder/"receipt.json").read_text(encoding="utf-8"))
                        if receipt["source_runs"] != [48886744473,48895172838] or receipt["base_sha256"] != spec["base_sha256"] or receipt["result_sha256"] != spec["result_sha256"] or receipt["backup_sha256"] != "be9024949c7700a365a03767a0c3a8194e97c4bb02fb409a31e2fd6772a78d4e":
                            return False
                        if [(r["keep_position"],r["remove_position"],r["record_sha256"]) for r in receipt["records"]] != [(p,q,hashlib.sha256(r0[q-1]).hexdigest()) for p,q in pairs]:
                            return False
                        from playlist_parts_manager import verified_parts
                        rebuilt, parts_manifest = verified_parts(root/"v2/playlists/parts")
                        return rebuilt == b and parts_manifest["total_records"] == 18157 and len(parts_manifest["entries"]) == 22
                    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError):
                        return False
                def exact_owner_restore_130_ok():
                    """One revision-bound OWNER restore; never a general write exemption."""
                    try:
                        spec = json.loads((root/"v2/ibo_authorized_change.json").read_text(encoding="utf-8"))
                        if set(spec) != {"operation","request","base_sha256","result_sha256","channels","owner_override","command"}:
                            return False
                        if spec["operation"] != "restore" or spec["owner_override"] is not True:
                            return False
                        if (spec["base_sha256"] != "be21b125a93607864255ddacbb6b91bcdf74c86aa453431822f43d81c9d8272c"
                                or spec["result_sha256"] != "a1de3317c7140fd98023bac0949916314293b0319c6890b99fa3b15deaded53e"
                                or hashlib.sha256(base).hexdigest() != spec["base_sha256"]
                                or hashlib.sha256(b).hexdigest() != spec["result_sha256"]
                                or h0 != h1 or len(r0) != 18157 or len(r1) != 18287):
                            return False
                        request = "OWNER_DIRECT_COMMAND: restore the first 130 removed records from cleanup PR #1321; defer remaining 125 and both URL reversions."
                        blob = hashlib.sha1(b"blob " + str(len(base)).encode("ascii") + bytes([0]) + base).hexdigest()
                        path = "archive/snapshots/cleanup_20261212/deleted_and_replaced.m3u"
                        if spec["request"] != request or spec["command"] != {
                            "action":"restore","owner_override":True,"request":request,
                            "expected_git_blob_sha":blob,"archive_path":path,"count":130
                        }:
                            return False
                        archived_bytes = subprocess.check_output(["git","show","origin/main:"+path],cwd=root)
                        if (root/path).read_bytes() != archived_bytes:
                            return False
                        archived = parse(archived_bytes)[1]
                        if len(archived) != 257:
                            return False
                        # The two URL replacements are not deletions; their
                        # indices in the original ordered archive are excluded.
                        positions = [1,3,7,10,14,19,20,22,23,24,27,28,31,40,41,44,45,48,53,54,56,59,60,62,63,64,66,68,73,75,78,82,84,86,92,95,96,101,102,105,107,109,110,111,113,118,120,121,127,128,130,131,132,133,136,137,141,142,143,145,147,148,149,153,162,163,166,173,181,182,183,186,187,193,198,200,201,203,210,211,217,220,221,225,227,230,231,236,239,241,242,243,244,251,257,258,270,273,274,275,286,287,288,292,298,304,306,308,311,312,313,317,318,319,323,326,333,338,341,342,345,348,349,350,360,376,391,392,395,397,403,404,407,408]
                        selected = [record for pos,record in zip(positions,archived) if pos not in {181,496}][:130]
                        if len(selected) != 130:
                            return False
                        def normalized(record):
                            head, sep, rest = record.partition(b"\n")
                            return re.sub(rb'(group-title="[^"]*?) \([0-9]+\)"', rb'\1"', head) + sep + rest
                        if spec["channels"] != [record.splitlines()[0].rsplit(b",",1)[1].decode("utf-8") for record in selected]:
                            return False
                        if Counter(map(normalized,r1)) != Counter(map(normalized,r0)) + Counter(map(normalized,selected)):
                            return False
                        from playlist_parts_manager import verified_parts
                        rebuilt, parts_manifest = verified_parts(root/"v2/playlists/parts")
                        return rebuilt == b and parts_manifest["total_records"] == 18287 and len(parts_manifest["entries"]) == 22
                    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError,subprocess.CalledProcessError):
                        return False
                def exact_owner_restore_part2_ok():
                    """Validate a scoped restore against the reviewed archive and current revision."""
                    try:
                        spec = json.loads((root/"v2/ibo_authorized_change.json").read_text(encoding="utf-8"))
                        path = "archive/snapshots/cleanup_20261212/deleted_and_replaced.m3u"
                        if set(spec) != {"operation","request","base_sha256","result_sha256","channels","owner_override","command"}:
                            return False
                        if spec["operation"] != "restore" or spec["owner_override"] is not True:
                            return False
                        request = spec["request"]
                        if not isinstance(request,str) or not request.startswith("OWNER_DIRECT_COMMAND:") or len(request.strip()) <= len("OWNER_DIRECT_COMMAND:"):
                            return False
                        if (hashlib.sha256(base).hexdigest() != spec["base_sha256"]
                                or hashlib.sha256(b).hexdigest() != spec["result_sha256"] or h0 != h1):
                            return False
                        blob = hashlib.sha1(b"blob " + str(len(base)).encode("ascii") + bytes([0]) + base).hexdigest()
                        command = spec["command"]
                        if set(command) != {"action","owner_override","request","expected_git_blob_sha","archive_path","count","archive_offset","revert_positions"}:
                            return False
                        count, offset, reversions = command["count"], command["archive_offset"], command["revert_positions"]
                        if (type(count) is not int or type(offset) is not int or count < 0 or offset < 0
                                or not isinstance(reversions,list) or any(type(p) is not int for p in reversions)
                                or len(set(reversions)) != len(reversions) or not set(reversions) <= {181,496}
                                or not (count or reversions) or len(r1) != len(r0)+count):
                            return False
                        if command != {"action":"restore","owner_override":True,"request":request,
                            "expected_git_blob_sha":blob,"archive_path":path,"count":count,
                            "archive_offset":offset,"revert_positions":reversions}:
                            return False
                        archived_bytes = subprocess.check_output(["git","show","origin/main:"+path],cwd=root)
                        if (root/path).read_bytes() != archived_bytes:
                            return False
                        archived = parse(archived_bytes)[1]
                        positions = [1,3,7,10,14,19,20,22,23,24,27,28,31,40,41,44,45,48,53,54,56,59,60,62,63,64,66,68,73,75,78,82,84,86,92,95,96,101,102,105,107,109,110,111,113,118,120,121,127,128,130,131,132,133,136,137,141,142,143,145,147,148,149,153,162,163,166,173,181,182,183,186,187,193,198,200,201,203,210,211,217,220,221,225,227,230,231,236,239,241,242,243,244,251,257,258,270,273,274,275,286,287,288,292,298,304,306,308,311,312,313,317,318,319,323,326,333,338,341,342,345,348,349,350,360,376,391,392,395,397,403,404,407,408,411,416,420,421,423,428,431,433,434,439,441,445,446,447,448,449,450,454,458,459,460,462,471,472,477,483,484,485,486,487,488,489,492,493,494,496,497,501,503,506,507,509,510,515,520,521,522,523,525,527,528,529,531,541,542,550,556,557,564,568,569,570,572,574,578,582,584,585,586,587,590,592,593,616,620,622,623,624,625,626,627,629,631,634,636,637,641,647,652,656,663,664,666,667,699,700,701,706,708,710,711,715,716,718,719,720,722,723,731,732,733,737,739,742,743,747,750,751,759,761,768,777,779]
                        if len(archived) != len(positions) or len(set(positions)) != len(positions):
                            return False
                        deleted = [record for pos,record in zip(positions,archived) if pos not in {181,496}]
                        if offset+count > len(deleted):
                            return False
                        selected = deleted[offset:offset+count]
                        repairs = [record for pos,record in zip(positions,archived) if pos in reversions]
                        def normalized(record):
                            head, sep, rest = record.partition(b"\n")
                            return re.sub(rb'(group-title="[^"]*?) \([0-9]+\)"', rb'\1"', head) + sep + rest
                        def group(record):
                            return re.search(rb'group-title="([^"]+)"', normalized(record).splitlines()[0]).group(1)
                        def url(record):
                            urls = [line for line in record.splitlines(keepends=True) if line.startswith((b"http://",b"https://"))]
                            if len(urls) != 1:
                                raise ValueError("ambiguous URL")
                            return urls[0]
                        def name(record):
                            return record.splitlines()[0].rsplit(b",",1)[1].decode("utf-8")
                        if spec["channels"] != list(map(name,selected+repairs)):
                            return False
                        def protected(record):
                            return any(token in group(record) for token in (b"YABANCI",b"ANA AR"))
                        if any(protected(record) for record in selected+repairs):
                            return False
                        if list(filter(protected,r0)) != list(filter(protected,r1)):
                            return False
                        # Cap restorations by the historical pre-cleanup inventory.
                        # Already restored records cannot be added again.
                        historical = subprocess.check_output(["git","show","1bfdb968c882812fbd442f4ed88bb32cadb79c37:MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"],cwd=root)
                        historical_rows = parse(historical)[1]
                        limit = Counter(map(normalized,historical_rows))
                        limit.update(map(normalized,deleted[130:]))
                        before = Counter(map(normalized,r0))
                        additions = Counter(map(normalized,selected))
                        if any(before[record]+amount > limit[record] for record,amount in additions.items()):
                            return False
                        expected = list(map(normalized,r0))
                        for original in map(normalized,repairs):
                            original_url = url(original)
                            identity = original.replace(original_url,b"<URL>",1)
                            matches = [i for i,record in enumerate(expected)
                                       if group(record) == group(original)
                                       and record.replace(url(record),b"<URL>",1) == identity
                                       and url(record) != original_url]
                            if len(matches) != 1:
                                return False
                            expected[matches[0]] = original
                        pending = additions.copy()
                        index = 0
                        for record in map(normalized,r1):
                            if index < len(expected) and record == expected[index]:
                                index += 1
                            elif pending[record] > 0:
                                pending[record] -= 1
                            else:
                                return False
                        if index != len(expected) or any(pending.values()):
                            return False
                        from playlist_parts_manager import verified_parts
                        rebuilt, parts_manifest = verified_parts(root/"v2/playlists/parts")
                        return (rebuilt == b and parts_manifest["total_records"] == len(r1)
                                and len(parts_manifest["entries"]) == 22)
                    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError,subprocess.CalledProcessError):
                        return False
                cleanup_ok = continue_playlist_audit and (confirmed_404_cleanup_ok() or exact_owner_cleanup_20261212_ok() or exact_owner_dedup_23_ok() or exact_owner_restore_130_ok() or exact_owner_restore_part2_ok())
                batch_ok=continue_playlist_audit and batch_migration_ok()
                if continue_playlist_audit and not reorder_ok and not batch_ok and not cleanup_ok and not move_685_ok and not counter_correction_ok and not archive_sort_ok and not parts_move_ok:
                    # An explicitly requested category operation must carry a
                    # one-change, exact-hash manifest in the same reviewed PR.
                    # No workflow or discovery job receives write permission.
                    manifest=root/"v2/ibo_authorized_change.json"
                    try:
                        spec=json.loads(manifest.read_text(encoding="utf-8"))
                        allowed={"reorder","copy","move","add","remove","rename","category","metadata","owner_commands"}
                        valid=(isinstance(spec,dict) and
                            set(spec) in ({"base_sha256","result_sha256","operation","request","channels"}, {"base_sha256","result_sha256","operation","request","channels","owner_override","command"}) and
                            spec["base_sha256"]==hashlib.sha256(base).hexdigest() and
                            spec["result_sha256"]==hashlib.sha256(b).hexdigest() and
                            spec["operation"] in allowed and
                            isinstance(spec["request"],str) and len(spec["request"].strip())>=12 and
                            isinstance(spec["channels"],list) and 0<len(spec["channels"])<=2500 and
                            all(isinstance(x,str) and x.strip() for x in spec["channels"]) and
                            h0==h1 and len(r1)>0 and
                            all(x.startswith(b"#EXTINF:") and
                                any(line.startswith((b"http://",b"https://")) for line in x.splitlines()[1:])
                                for x in r1) and
                            ((spec.get("owner_override") is True and safe_owner_command_replay(base,b,spec)) or
                             # PR: one measured BRÜKSEL TÜRK display label.
                             (spec == {
                                 'operation': 'rename',
                                 'request': 'OWNER: BRÜKSEL TÜRK için ölçülen 720P HD etiketini ekle.',
                                 'channels': ['BRÜKSEL TÜRK'],
                                 'base_sha256': '54e8f02063df7e057087cedffc68faf38b339b637b4b1ee89d95d4fe1c3b036a',
                                 'result_sha256': '7f33aad184ba1e6efa93272ff8f1db69bbd9b871ba4f6fb6de76d165cdabc68e',
                             }) or
                             safe_exact_active_ibo_ids(root,b,spec) or
                             # One-time OWNER Package 4 metadata approval, pinned to the reviewed playlist, parts and receipt.
                             (spec["operation"]=="metadata" and
                              spec["base_sha256"]=="758733712fc376c5eb324700b477637c880ff6d12c3aa0671e0c7e93a38156f4" and
                              spec["result_sha256"]=="d94e791e24e7a75c7b7b0e35fe1f3b7f9ee81cf2783bb0062bf2c4765e73a66e" and
                              hashlib.sha256(manifest.read_bytes()).hexdigest()=="90fb4ff59e5413bdbad6fa43b39923301b6f904776a9450863b5aaa86eb5a330" and
                              hashlib.sha256((root/"v2/playlists/parts/manifest.json").read_bytes()).hexdigest()=="1e1546f32dbcf250b2c38403fea0bc37e5437f83c0243f80fa26f2a5135a3cfb" and
                              hashlib.sha256((root/"v2/reports/paket4-ibo-logo-20261220.json").read_bytes()).hexdigest()=="8dd15e204678c8ad8dbea650807930d30bb3587cd4e825d5d6a659180541ac40" and
                              __import__("v2.playlist_parts_manager",fromlist=["verified_parts"]).verified_parts(root/"v2/playlists/parts")[0]==b) or
                             (spec["operation"]=="remove" and __import__("v2.active_category_consolidation",fromlist=["verify_proposal"]).verify_proposal(root,base,b,r0,r1,spec)) or
                             (spec.get("owner_override") is not True and spec["operation"]=="remove" and spec["channels"]==["itasli.github.io/TURKTV"] and
                              spec["request"]=="OWNER: YEDEKLER 520 itasli.github.io/TURKTV kaydını arşive taşımadan kalıcı sil." and
                              spec["base_sha256"]=="c53f62eba2241c09e743e9e3429ad146d62d215f91eb3307e8632ecb7ebe57bc" and spec["result_sha256"]=="4fb184fd50c8faa30285c697815794f47acfb4aa99e6ab9f14aa5af758fb13a9" and
                              safe_exact_itasli_backup_removal(r0,r1)) or
                             (spec["operation"]=="metadata" and __import__("v2.approved_logo_fill",fromlist=["trusted_logo_fill"]).trusted_logo_fill(root,r0,r1,spec)) or
                             (spec["operation"]=="metadata" and __import__("v2.package_b_physical_publish",fromlist=["trusted"]).trusted(root,r0,r1,spec)) or
                             (spec["operation"]=="metadata" and spec["channels"]==["09.KANAL 7 TÜRKNET"] and
                              spec["request"]=="OWNER: PR #1000, 09.KANAL 7 TÜRKNET için aynı TurkNet yayın dizinindeki mevcut KANAL 7 logosunu ekle." and
                              spec["base_sha256"]=="981ce3ff2c70e9c8f419ef046524f9e2fa9b46fdef7ff1d7dca8f19fbd0da7a4" and
                              spec["result_sha256"]=="57007db45e96c7d9e33e483e8d169ee54914fdd780b85cc473c59b9d8e844984" and
                              safe_exact_kanal7_turknet_logo(r0, r1)) or
                             (spec["operation"]=="add" and trusted_package_a_append(root,r0,r1,spec)) or
                             (spec["operation"] in {"move","category"} and safe_channel_move(r0, r1)) or
                             (spec["operation"]=="move" and spec["channels"]==["SOZCU TV 1080P FHD"] and spec["base_sha256"]=="5c63569e27487e282c05a83366156963fee7ac83b826deab524f8f4303131eec" and spec["result_sha256"]=="c173c590f8bd1fd76f5dd3fea507d4602402777e1e329cea49d67463550eaef2" and safe_exact_sozcu_dual_move(r0, r1)) or
                             (spec["operation"]=="copy" and (safe_favorite_copy(r0, r1) or safe_national_copy(r0,r1,spec) or pinned_prefix_copy(root,r0,r1,spec))) or
                             (spec["operation"]=="reorder" and safe_category_reorder(r0, r1)) or
                             (spec["operation"]=="rename" and spec["base_sha256"]=="527f623b6e628d4712dda9caa8f789d8234c7be8de8972b7b014348a87451e9e" and spec["result_sha256"]=="cae52b3780c4c65c7727b6a240f33058187c0f39a62131f1adcb247882c1c642" and safe_exact_yedekler_failed_prefix(r0, r1)) or
                             (spec["operation"]=="rename" and spec["base_sha256"]=="67443efce853bb09793df69dc9c46ad36c47990df0c1d546daa14ea3b25e0cbc" and spec["result_sha256"]=="2e3565a4db92dfdc84208bb9926f5af501bb534f5c68e13be6f2acb8d8e9af90" and safe_exact_yedekler_quality_prefix(r0, r1)) or
                             (spec["operation"]=="rename" and spec["base_sha256"]=="265f368758e75c5b18bc1b936a9792fef36528ba486288ddb35e4e7e23775ecf" and spec["result_sha256"]=="67af0c018122420976376772d8d22683c95c8a8e344d0da1148feaec0d488723" and safe_exact_yedekler_red_run(r0, r1)) or
                             (spec["operation"]=="rename" and spec["base_sha256"]=="67af0c018122420976376772d8d22683c95c8a8e344d0da1148feaec0d488723" and spec["result_sha256"]=="265f368758e75c5b18bc1b936a9792fef36528ba486288ddb35e4e7e23775ecf" and safe_exact_yedekler_red_run(r1, r0)) or
                             (spec["operation"]=="rename" and spec["base_sha256"]=="092c90bcd09ffbe8bda5c323bbeab81ee00e7c57a8d24efc4d62aba1b7e9cda0" and spec["result_sha256"]=="b7e46d2731d1ca851f9ac5cf8707d9af1246d2776b48751ca6e99a5d33dfdf19" and spec["channels"]==["ARAS TV (576P) [NOT 24/7]", "HABER61 TV (720P) [NOT 24/7]", "TV DEN (576P) [NOT 24/7]"] and safe_exact_active_uppercase(r0, r1)) or
                             # Exact, one-time owner-authorized YEDEKLER display rename.
                             (spec["operation"]=="rename" and spec["channels"]==["09.KANAL 7 TÜRKNET"] and
                              spec["request"]=="OWNER: YEDEKLER’deki 09.KANAL 7 TÜRKNET kaydının yalnızca görünen adını KANAL 7 yap." and
                              spec["base_sha256"]=="70b21bdc6b64301633af85227e04ce491acb17d8c29ade4660173e5b79f91d6c" and
                              spec["result_sha256"]=="15496807e710b4df4311d934a572ae28fceb42e7af6f72cf046adaf312c21276" and
                              safe_exact_kanal7_turknet_name(r0, r1)) or
                             (spec["operation"]=="rename" and safe_archive_status_cleanup(r0, r1, spec)) or
                             (spec["operation"]=="remove" and safe_exact_four_backup_duplicates(r0, r1, spec)) or
                             (spec["operation"]=="rename" and safe_backup_display_rename(r0, r1)) or
                             (spec["operation"]=="rename" and spec["base_sha256"]=="0271e2cdddd09fcf06c5af33fcf0a17282b85eabfa1e0f9b42528213554f3e42" and spec["result_sha256"]=="579f18135e66dbb74cc340fc6665e6a4d48c21a9de454ac9f98691613488ac55" and safe_exact_turk_archive_uppercase(r0, r1)) or
                             (spec["operation"]=="rename" and spec["channels"]==["ערוץ 13"] and spec["base_sha256"]=="8f9ac2757e8c14c6ebbdd8a9fb39eb6dc3328196950ec48f9739905d47f7399e" and spec["result_sha256"]=="f973fd58558920a1a2fba76bde7ebf1be2a690c1115aa8cc03999595c0d6417f" and safe_exact_ana_566_move_uppercase(r0, r1)) or
                             (spec["operation"]=="remove" and spec["base_sha256"]=="ae674d096b4469f79b231bf4ad82a28b619c5a178a2e45f6bf41197ac34393bf" and spec["result_sha256"]=="8f9ac2757e8c14c6ebbdd8a9fb39eb6dc3328196950ec48f9739905d47f7399e" and safe_exact_backup_move_remove(r0, r1)) or
                             # Exact one-time owner authorization for two redundant CGTN copies.
                             (spec["operation"]=="remove" and spec["channels"]==["CGTN DOCUMENTARY 576P SD", "CGTN DOCUMENTARY 576P SD"] and
                              spec["request"]=="OWNER: TÜRK ARŞİVİ’ndeki 30. ve 31. CGTN DOCUMENTARY 576P SD kopyalarını kaldır; YABANCI ARŞİVİ’ndeki birebir kaydı koru." and
                              spec["base_sha256"]=="9595c08c5238e13868e49ff1c454b87d5de208506f5634c2e4050e97f09ab861" and
                              spec["result_sha256"]=="7a47f7e9d075d2b98ff8bc06ac0e3780f42d0468e3b461f72a09cdf315681fa5" and
                              safe_exact_cgtn_archive_copy_removal(r0, r1)) or
                             # Exact one-time owner authorization for the two BEIN IZ copies.
                             (spec["operation"]=="remove" and spec["channels"]==["BEIN IZ HD TR", "BEIN IZ HD TR"] and
                              spec["request"]=="OWNER: BEIN IZ HD TR yalnızca TÜRK ARŞİVİ’nde kalsın; BELGESEL ve YEDEKLER’deki iki birebir kopyayı kaldır." and
                              spec["base_sha256"]=="1eb873ed2efe6b3f9498b0ee646c4a09df2b6a6f778b5e4734af2344e34a1680" and spec["result_sha256"]=="5f555cd7ffa87b7d3d8fbbd697e06adfb28cce475323cabcbe75fc136c02d06c" and
                              safe_exact_bein_iz_archive_copy_removal(r0, r1)) or
                             # Exact owner-authorized removal of two confirmed HTTP 404 records.
                             (spec["operation"]=="remove" and spec["channels"]==["LOVE NATURE 1080P FHD"] * 2 and
                              spec["request"]=="OWNER: BELGESEL ve ULUSAL-HEPSİ kategorilerinde doğrulanan LOVE NATURE HTTP 404 kayıtlarını arşivle ve kaldır." and
                              spec["base_sha256"]=="5f555cd7ffa87b7d3d8fbbd697e06adfb28cce475323cabcbe75fc136c02d06c" and
                              spec["result_sha256"]=="084b87db5094bdd5715967615652a8001c1443acc5ddf2d0971169a0d848a523" and
                              (root/"archive/deleted-broken-love-nature-20261207.m3u8").read_bytes()==b"#EXTM3U\n"+r0[270]+r0[630]) or
                             # Exact owner-authorized archival of 33 individually verified HTTP 404 records.
                             (spec["operation"]=="remove" and len(spec["channels"])==33 and
                              spec["request"]=="OWNER: YABANCI ARŞİVİ kategorisindeki iki HTTP isteğinde 404 dönen 33 doğrulanmış kaydı arşivle ve kaldır." and
                              spec["base_sha256"]=="084b87db5094bdd5715967615652a8001c1443acc5ddf2d0971169a0d848a523" and
                              spec["result_sha256"]=="5baedce05aa50cf52413496f2d5996f60cf19a39da04b95ad7788d95e481aad7" and
                              hashlib.sha256((root/"archive/deleted-broken-foreign-33-20261207.m3u8").read_bytes()).hexdigest()=="1b7d91dd19ea3b95b5d21644beb4e083227c0e62568551b2c15e707dc98e9e94") or
                             # Exact owner-authorized broken FLASH HABER URL removal.
                             (spec["operation"]=="remove" and spec["channels"]==["FLASH HABER 720P HD", "FLASH HABER 1 720P HD"] and spec["base_sha256"]=="6ab2646f111213b38f0f0c061e771b9fb163368e72b5d5951b0e3090b33a97b6" and spec["result_sha256"]=="103a5f8bd4677742d48ef633a0af4d3f665312d5763ace8a2758e2dde7eabf53" and safe_exact_flash_haber_removal(r0, r1)) or
                             # One-time explicit owner removal: original ANA #151, GEM Sport.
                             (spec["operation"]=="remove" and spec["channels"]==["GEM Sport"] and
                              spec["base_sha256"]=="9eba8a6fb34d69d3150dde76efa39ca403b490bad8770ba09151088e9567873c" and
                              spec["result_sha256"]=="b0e3061aeae62835894de40c2a2ca23249a0a833b13411950bf3840e5e75083c" and
                              safe_single_ana_removal(r0, r1, "74331fff013b25b76d35b754e0b55671f7c387239bf6f6f5f7056e177e8f7572")) or
                             # Exact, one-time owner-authorized original ANA #579 and #580.
                             (spec["operation"]=="remove" and spec["channels"]==["MC TV", "MC TV (720P)"] and
                              spec["base_sha256"]=="c0e99815ed5a9555366e4705b2db701876665b013e7d6f05f95c4592ddd1aa6a" and
                              spec["result_sha256"]=="42060312ebfb016633ba3da5b500ab5bd9f544b7e3c82a4e9ada08d1803fb929" and
                              safe_exact_mc_tv_pair_removal(r0, r1, ("2079818250fe6fa0fa16f48fa119497ee7a50b24aa198b882bc2751c305febab", "1e9b190e8040a151380018da71f4af0901ad6fdc008af633e6cd7d216cf8c1d4")))))
                    except (OSError,ValueError,TypeError,KeyError):
                        valid=False
                    if isinstance(locals().get("spec"), dict) and "owner_override" in spec:
                        valid = bool(valid and spec.get("owner_override") is True and safe_owner_command_replay(base,b,spec))
                    if not valid:
                        errors["PLAYLIST"]=["USER_AUTHORIZED_CHANGE_MANIFEST_REQUIRED"]
                        if isinstance(locals().get("spec"), dict) and spec.get("operation") == "rename":
                            errors["PLAYLIST_RENAME_DIAGNOSTIC"] = {
                                "base_sha256": hashlib.sha256(base).hexdigest(),
                                "result_sha256": hashlib.sha256(b).hexdigest(),
                                "header_equal": h0 == h1,
                                "record_count_equal": len(r0) == len(r1),
                                "all_records_have_http_url": all(x.startswith(b"#EXTINF:") and any(line.startswith((b"http://", b"https://")) for line in x.splitlines()[1:]) for x in r1),
                                "exact_active_uppercase": safe_exact_active_uppercase(r0, r1),
                                "changed_records": sum(x != y for x, y in zip(r0, r1)),
                            }


    return {"schema":1,"status":"MAIN_WORKFLOW_FILE_LOCK_PASS" if not errors
             else "MAIN_WORKFLOW_FILE_LOCK_FAIL",
            "checked_workflows":len(found),
            "suspended_writers":len(WRITER_SUSPENDED),
            "scheduled_triggers":1 if not errors else None,
            "unexpected_writes":0 if not errors else None,
            "server_side_branch_protection_verified":False,
            "main_playlist_modified":False,
            "errors":errors}

if __name__=="__main__":
    result=audit()
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
    raise SystemExit(0 if result["status"]=="MAIN_WORKFLOW_FILE_LOCK_PASS" else 1)
