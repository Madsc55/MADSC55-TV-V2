"""Owner-local GitHub publication: one atomic Git commit, one reviewed PR.
Never run with an Actions token; never write main or bypass either CI gate.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import uuid

from v2.playlist_parts_manager import ROOT, MAX_BYTES, category, checksum, logical, split_records
from v2.block2_owner_integration import bind_category_swap, parse_command
from v2.package_a_transaction import prepare_transaction, MANUAL_ACTIONS, protected_snapshot, verified_target, mandatory_category_blocks, optional_owner_blocks
from v2.channel_command_engine import record_name

REPO = "Madsc55/MADSC55-TV-V2"
PLAYLIST = "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
PARTS = "v2/playlists/parts/"
AUTH = "v2/ibo_authorized_change.json"
LEDGERS = {n:"v2/archives/owner_transactions/"+n+".enc" for n in ("deleted","dedup","categories")}
SHA = re.compile(r"[0-9a-f]{40}")
PART = re.compile(r"v2/playlists/parts/[0-9]{4}\.m3u")

def git_blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def encode(doc):
    return (json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()

class GitHubOwner:
    """Use the authenticated owner's gh session outside CI, not a workflow token."""
    def __init__(self):
        if os.environ.get("GITHUB_ACTIONS","").lower()=="true":
            raise ValueError("Owner publication is not allowed in Actions")
        if self.api("GET","user").get("login")!="Madsc55":
            raise ValueError("Authenticated repository owner required")

    def api(self,method,path,payload=None):
        args=["gh","api","--hostname","github.com","--method",method,path]
        if payload is not None:
            args+=["--input","-"]
        run=subprocess.run(args,input=json.dumps(payload).encode() if payload is not None else None,
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False,timeout=120)
        if run.returncode:
            raise RuntimeError("GitHub API request failed: "+method)
        return json.loads(run.stdout)

    def repo(self,method,path,payload=None):
        return self.api(method,"repos/"+REPO+"/"+path,payload)

    def head(self):
        return self.repo("GET","git/ref/heads/main")["object"]["sha"]

    def commit(self,sha):
        return self.repo("GET","git/commits/"+sha)

    def tree(self,sha):
        doc=self.repo("GET","git/trees/"+sha+"?recursive=1")
        if doc.get("truncated"):
            raise ValueError("Incomplete Git tree")
        return {entry["path"]: (entry["sha"], entry["mode"])
                for entry in doc["tree"] if entry["type"] != "tree"}

    def blob(self,sha):
        doc=self.repo("GET","git/blobs/"+sha)
        if doc.get("encoding")!="base64":
            raise ValueError("Unexpected Git blob encoding")
        data=base64.b64decode(doc["content"])
        if git_blob(data)!=sha:
            raise ValueError("Git blob digest mismatch")
        return data

    def put_blob(self,data):
        sha=self.repo("POST","git/blobs",dict(content=base64.b64encode(data).decode(),encoding="base64"))["sha"]
        if sha!=git_blob(data):
            raise ValueError("Uploaded blob digest mismatch")
        return sha

def load_base(client, expected_sha):
    base=client.head()
    commit=client.commit(base)
    tree=commit["tree"]["sha"]
    paths=client.tree(tree)
    raw=client.blob(paths[PLAYLIST][0])
    if checksum(raw)!=expected_sha:
        raise ValueError("Stale explicit owner command")
    return base,tree,paths,raw

def verify_new_owner_address(client, paths, address, secret):
    """Check exact MAIN sealed decisions, both archives and separate backup; no media requests."""
    from v2.package8_repository_inputs import NAMES, DIRECTORY, MAX_ARCHIVE_BYTES
    from v2.package3_common_engine import unique_checkpoint_keys
    from v2.package7_manual_discovery import archive_inputs
    from v2.package_b_readonly_acceptance import archive_coverage, verified_decision_blob
    from v2.package_a_transaction import authenticated_blocks
    from v2.discover import parse_exclusion_inventory
    from v2.shared_url_identity import normalized_url,url_hashes
    def read(name,limit):
        if name not in paths or paths[name][1]!="100644":
            raise ValueError("Missing or unsafe current OWNER exclusion input")
        data=client.blob(paths[name][0])
        if not isinstance(data,bytes) or not 0<len(data)<=limit or git_blob(data)!=paths[name][0]:
            raise ValueError("Unverified current OWNER exclusion input")
        return data
    manifest=json.loads(read(str(DIRECTORY/"manifest.json"),4096),object_pairs_hook=unique_checkpoint_keys)
    if (not isinstance(manifest,dict) or set(manifest)!={"schema","sha256"}
            or type(manifest["schema"]) is not int or manifest["schema"]!=1
            or not isinstance(manifest["sha256"],dict) or set(manifest["sha256"])!=set(NAMES)):
        raise ValueError("Invalid sealed OWNER exclusion manifest")
    env={"V2_ARCHIVE_PASSPHRASE":secret}
    for name in NAMES:
        data=read(str(DIRECTORY/(name+".enc")),MAX_ARCHIVE_BYTES)
        pin=manifest["sha256"][name]
        if checksum(data)!=pin:
            raise ValueError("Sealed OWNER exclusion digest mismatch")
        env[name+"_B64"]=base64.b64encode(data).decode("ascii")
        env[name+"_SHA256"]=pin
    deleted,dedup=archive_inputs(env)
    archive_coverage(deleted,dedup,env)
    _,decisions=verified_decision_blob(env)
    blocked=authenticated_blocks(deleted,dedup,secret)|set(decisions)
    backup=read("YEDEKLER_PLAYLISTESI.m3u8",64*1024*1024)
    backup_urls={normalized_url(row["url"]) for row in parse_exclusion_inventory(backup.decode("utf-8-sig"))}
    identity=normalized_url(address)
    if identity is None or None in backup_urls or identity in backup_urls or url_hashes(address)&blocked:
        raise ValueError("Archived, previously rejected or duplicate backup URL")
    return {"sealed_exclusions_verified":True,"backup_inventory_verified":True}


def build_proposal(raw,command,expected_sha,locked,observations,archives,secret,output,*,admission_reader=None):
    if checksum(raw)!=expected_sha:
        raise ValueError("Stale explicit owner command")
    spec=bind_category_swap(raw,parse_command(command,expected_sha))
    from v2.block2_owner_integration import bind_exact_selectors
    spec=bind_exact_selectors(raw,spec)
    if spec["action"] not in MANUAL_ACTIONS:
        raise ValueError("Not a manual owner command")
    if spec["action"] == "add":
        from v2.package4_owner_metadata import clean_new_name
        spec["name"] = clean_new_name(spec["name"])
        from v2.stage1_metadata_refresh import public_asset
        if not public_asset(spec.get("tvg-logo")):
            raise ValueError("A public HTTPS logo is required for new channels")
        if admission_reader is not None:
            receipt=admission_reader(spec["url"])
            if receipt!={"sealed_exclusions_verified":True,"backup_inventory_verified":True}:
                raise ValueError("Current OWNER admission exclusions were not verified")
    if spec["action"] == "edit" and "tvg-id" in spec["changes"]:
        raise ValueError("Owner EPG/TVG-ID changes are out of scope")
    if spec["action"] in {"move", "archive"}:
        from v2.owner_exact_move import require_unique_move
        require_unique_move(raw, spec)
    result,parts,manifest,updated=prepare_transaction(raw,spec,secret,archives,observations,locked_inventory=locked)
    if result==raw:
        return None
    blocked=mandatory_category_blocks(locked)|optional_owner_blocks(archives,secret)
    eligible={row["url_sha256"] for row in observations if verified_target(row,blocked)}
    if protected_snapshot(raw,eligible)!=protected_snapshot(result,eligible):
        raise ValueError("Protected records changed")
    # Existing gate authorization vocabulary; unsupported edits still require both gates.
    operation={"archive":"move","category_reorder":"reorder","recount":"category",
               "delete":"remove","hide_category":"remove","restore_category":"add","edit":"rename"}.get(spec["action"],spec["action"])
    from v2.channel_command_engine import grouped, resolve_selectors
    if spec["action"] == "add":
        selected = [spec["name"]]
    elif spec["action"] in {"move", "archive", "copy", "reorder", "delete"} and (
            spec.get("channels") or spec.get("range")):
        # Source/target count labels are incidental; bind the receipt only
        # to exact selected occurrences, even if display names are repeated.
        selected = [record_name(r) for _, _, r in resolve_selectors(grouped(raw)[1], spec)]
    else:
        from collections import Counter
        old = Counter(split_records(raw)[1])
        new = Counter(split_records(result)[1])
        selected = list(dict.fromkeys(record_name(r) for r in
                        list((old-new).elements()) + list((new-old).elements())))
        if not selected:
            selected = list(spec.get("order", []))
    if not selected or len(selected)>2500:
        raise ValueError("Missing or excessive authorization selectors")
    receipt=dict(operation=operation,request=command,channels=selected,base_sha256=expected_sha,result_sha256=checksum(result))
    payloads={PLAYLIST:result,AUTH:encode(receipt),PARTS+"manifest.json":encode(manifest)}
    payloads.update({PARTS+n:v for n,v in parts.items()})
    for n,path in LEDGERS.items():
        if updated.get(n) is not None and updated[n]!=archives.get(n):
            payloads[path]=updated[n]
    verify_payloads(payloads,expected_sha)
    from v2.production_payload_bundle import materialize_isolated_files, MAX_FILE
    from v2.secure_archive import _read_regular_bounded
    def readback(staged):
        files={path:_read_regular_bounded(staged/path,MAX_FILE) for path in payloads}
        verify_payloads(files,expected_sha)
        return files
    materialize_isolated_files(output,payloads,readback)
    return payloads

def verify_payloads(payloads,expected_sha, *, measured_artifact=False):
    manifest=json.loads(payloads[PARTS+"manifest.json"])
    auth=json.loads(payloads[AUTH])
    result=payloads[PLAYLIST]
    entries=manifest["entries"]
    names=[PARTS+e["file"] for e in entries]
    if (manifest["source_sha256"]!=(checksum(result) if measured_artifact else expected_sha) or auth["base_sha256"]!=expected_sha or
        auth["result_sha256"]!=checksum(result) or len(names)!=len(set(names)) or
        any(not PART.fullmatch(n) for n in names) or
        set(names)!={p for p in payloads if PART.fullmatch(p)}):
        raise ValueError("Invalid physical manifest")
    for name, entry in zip(names, entries):
        data = payloads[name]
        if len(data) > MAX_BYTES or checksum(data) != entry["sha256"]:
            raise ValueError("Physical part mismatch")
        header, records = split_records(data)
        if header or len(records) != entry["records"]:
            raise ValueError("Physical part mismatch")
        actual_groups = list(dict.fromkeys(logical(category(record)) for record in records))
        expected_groups = entry.get("groups", [entry["group"]]) if measured_artifact else [entry["group"]]
        if actual_groups != expected_groups:
            raise ValueError("Physical part category mismatch")
    if (bytes.fromhex(manifest["header_hex"])+b"".join(payloads[n] for n in names)!=result or
        len(split_records(result)[1])!=manifest["total_records"]):
        raise ValueError("Physical playlist reconstruction failed")
    return checksum(result)

def complete_measured_artifact_payloads(client, paths, raw, changed_payloads, expected_sha):
    """Complete an already authenticated metadata export, without writing or publishing.

    The caller must independently verify artifact provenance and OWNER authorization.
    The existing local production preflight remains mandatory before publication.
    """
    if checksum(raw) != expected_sha or len(split_records(raw)[1]) != 18412:
        raise ValueError("Stale measured artifact base")
    required = {PLAYLIST, AUTH, PARTS + "manifest.json"}
    if not required <= set(changed_payloads) or any(
            p not in required and not PART.fullmatch(p) for p in changed_payloads):
        raise ValueError("Unexpected measured artifact payload paths")
    manifest = json.loads(changed_payloads[PARTS + "manifest.json"])
    auth = json.loads(changed_payloads[AUTH])
    result = changed_payloads[PLAYLIST]
    target_sha = checksum(result)
    if (auth.get("base_sha256") != expected_sha or
            auth.get("result_sha256") != target_sha or
            manifest.get("source_sha256") != target_sha or target_sha == expected_sha):
        raise ValueError("Measured artifact base or target digest mismatch")
    old_manifest = json.loads(client.blob(paths[PARTS + "manifest.json"][0]))
    entries = manifest["entries"]
    old_entries = old_manifest["entries"]
    names = [PARTS + e["file"] for e in entries]
    if (old_manifest["source_sha256"] != expected_sha or
            old_manifest["total_records"] != 18412 or manifest["total_records"] != 18412 or
            len(names) != 22 or len(set(names)) != 22 or
            names != [PARTS + e["file"] for e in old_entries] or
            any(not PART.fullmatch(p) for p in names) or
            manifest["header_hex"] != old_manifest["header_hex"]):
        raise ValueError("Measured artifact inventory mismatch")
    supplied = set(changed_payloads) - required
    expected_changed = {p for p, old, new in zip(names, old_entries, entries)
                        if old["sha256"] != new["sha256"]}
    if supplied != expected_changed or len(supplied) != 13:
        raise ValueError("Expected 13 changed and 9 unchanged parts")
    payloads = dict(changed_payloads)
    original_parts = []
    for p, old, new in zip(names, old_entries, entries):
        before = client.blob(paths[p][0])
        if checksum(before) != old["sha256"]:
            raise ValueError("Base part digest mismatch")
        original_parts.append(before)
        if {k:v for k,v in old.items() if k != "sha256"} != {
                k:v for k,v in new.items() if k != "sha256"}:
            raise ValueError("Measured artifact changed part inventory")
        if p not in supplied:
            payloads[p] = before
    if bytes.fromhex(old_manifest["header_hex"]) + b"".join(original_parts) != raw:
        raise ValueError("Base parts do not reconstruct playlist")
    verify_payloads(payloads, expected_sha, measured_artifact=True)
    return payloads


MEASURED_ARTIFACT_ID = 16780848193
MEASURED_RUN_ID = 49336581187
MEASURED_ZIP_SHA = "59c8bb771baa0f09ad60620788fceb9ba09bb624c30d6dfc51045b03259867ad"
MEASURED_BASE_SHA = "361e816c21f7c301b33671f3655296ddd01a865ad69f3441c1153fed28ad8525"
MEASURED_RESULT_SHA = "3f1c8c6234ecc44f7b13b306e84c12adabd9cfcad849c28b69170b1cfdfea614"
MEASURED_COMMAND = "OWNER_PUBLISH_MEASURED_ARTIFACT:16780848193:49336581187:" + MEASURED_BASE_SHA

def read_measured_artifact(client, artifact, command, expected_sha):
    """Read the exact approved GitHub export locally; never download or extract files."""
    import io
    import zipfile
    if command != MEASURED_COMMAND or expected_sha != MEASURED_BASE_SHA:
        raise ValueError("Explicit revision-bound measured artifact OWNER command required")
    metadata = client.repo("GET", "actions/artifacts/" + str(MEASURED_ARTIFACT_ID))
    if (metadata.get("id") != MEASURED_ARTIFACT_ID or metadata.get("expired") is not False
            or metadata.get("name") != "paket-b-measured-metadata-output"
            or metadata.get("digest") != "sha256:" + MEASURED_ZIP_SHA
            or metadata.get("workflow_run", {}).get("id") != MEASURED_RUN_ID):
        raise ValueError("Measured artifact provenance mismatch")
    run = client.repo("GET", "actions/runs/" + str(MEASURED_RUN_ID))
    if run.get("id") != MEASURED_RUN_ID or run.get("conclusion") != "success":
        raise ValueError("Measured artifact run not accepted")
    with Path(artifact).open("rb") as stream:
        data = stream.read(8_000_001)
    if len(data) > 8_000_000 or checksum(data) != MEASURED_ZIP_SHA:
        raise ValueError("Measured artifact ZIP digest mismatch")
    required = {PLAYLIST, AUTH, PARTS + "manifest.json", "measured-metadata-summary.json"}
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        files = archive.infolist()
        names = {item.filename for item in files}
        if (len(files) != 17 or len(names) != len(files) or not required <= names
                or any(name not in required and not PART.fullmatch(name) for name in names)
                or sum(item.file_size for item in files) > 30_000_000):
            raise ValueError("Unexpected measured artifact members")
        payloads = {item.filename: archive.read(item) for item in files}
    summary = json.loads(payloads.pop("measured-metadata-summary.json"))
    expected = dict(run_id=49224800637, base_sha256=MEASURED_BASE_SHA,
                    result_sha256=MEASURED_RESULT_SHA,
                    resolution_counts={"FULL HD":228,"HD":168,"SD":39},
                    uppercase_reviews=7, changed_records=441, deleted=0,
                    records=18412, parts=22, foreign_archive=15872,
                    quarantine=139, published=False)
    if summary != expected or checksum(payloads[PLAYLIST]) != MEASURED_RESULT_SHA:
        raise ValueError("Measured artifact summary mismatch")
    return payloads

def verify_measured_delta(raw, payloads):
    from v2.ibo_import_visibility_audit import record_fields
    from collections import Counter
    old_header, old = split_records(raw)
    new_header, new = split_records(payloads[PLAYLIST])
    if old_header != new_header or len(old) != len(new) or len(old) != 18412:
        raise ValueError("Measured record conservation failed")
    changed = 0
    protected = Counter()
    for before, after in zip(old, new):
        group = logical(category(before))
        if "YABANCI" in group.upper():
            protected["foreign"] += 1
        # The canonical playlist stores the display count in group-title.
        # Keep the exact quarantine label protected, with or without that suffix.
        is_quarantine = re.fullmatch(r"⚠️ ÇALIŞMAYANLAR(?: \([0-9]+\))?", group) is not None
        if is_quarantine:
            protected["quarantine"] += 1
        if before == after:
            continue
        if "YABANCI" in group.upper() or is_quarantine:
            raise ValueError("Protected measured record changed")
        old_attrs, old_name, old_findings = record_fields(before)
        new_attrs, new_name, new_findings = record_fields(after)
        old_attrs.pop(b"tvg-name", None)
        new_attrs.pop(b"tvg-name", None)
        if (old_findings or new_findings or old_attrs != new_attrs or old_name == new_name
                or before.partition(b"\n")[2] != after.partition(b"\n")[2]):
            raise ValueError("Measured artifact contains non-name changes")
        changed += 1
    receipt = json.loads(payloads[AUTH])
    commands = receipt.get("command", {}).get("commands", [])
    if (changed != 441 or protected != {"foreign":15872,"quarantine":139}
            or receipt.get("operation") != "owner_commands"
            or receipt.get("owner_override") is not True or len(commands) != 441
            or any(c.get("action") != "update_channel_meta" or set(c.get("metadata", {})) != {"name"}
                   for c in commands)):
        raise ValueError("Measured artifact OWNER scope mismatch")


def measured_replay_receipt(raw, payloads):
    from v2.channel_command_engine import operate

    verify_measured_delta(raw, payloads)
    original = split_records(raw)[1]
    updated = split_records(payloads[PLAYLIST])[1]
    changes = [dict(position=pos, name=record_name(after))
               for pos, (before, after) in enumerate(zip(original, updated), 1)
               if before != after]
    request = "OWNER_DIRECT_COMMAND:" + MEASURED_COMMAND
    command = dict(action="metadata", request=request, owner_override=True,
                   expected_git_blob_sha=git_blob(raw), expected_sha256=MEASURED_BASE_SHA,
                   measured_names=changes)
    result, _, report = operate(raw, command)
    if result != payloads[PLAYLIST]:
        raise ValueError("Measured replay must reproduce the authenticated artifact")
    return encode(dict(operation="metadata", request=request, owner_override=True,
                       base_sha256=MEASURED_BASE_SHA, result_sha256=MEASURED_RESULT_SHA,
                       channels=report["selected"], command=command))


def proposed_tree(base, payloads):
    """Retain the base tree except replaced proposal files and obsolete parts."""
    expected = {path: entry for path, entry in base.items()
                if not PART.fullmatch(path) or path in payloads}
    expected.update({path: (git_blob(data), "100644") for path, data in payloads.items()})
    return expected


def verify_live(client, number, expected_head, expected_base, expected_sha, payloads, *, measured_artifact=False):
    """Read back the exact prepared files, including archive bytes and modes."""
    pr = client.repo("GET", "pulls/" + str(number))
    if (pr["head"]["sha"] != expected_head or pr["head"]["repo"]["full_name"] != REPO
            or pr["base"]["ref"] != "main" or pr["base"]["sha"] != expected_base
            or pr["user"]["login"] != "Madsc55"):
        raise ValueError("Live PR identity mismatch")
    commit = client.commit(expected_head)
    if [p["sha"] for p in commit["parents"]] != [expected_base]:
        raise ValueError("Proposal is not a single base-bound commit")
    old = client.tree(client.commit(expected_base)["tree"]["sha"])
    current = client.tree(commit["tree"]["sha"])
    if checksum(client.blob(old[PLAYLIST][0])) != expected_sha:
        raise ValueError("Live base digest mismatch")
    if current != proposed_tree(old, payloads):
        raise ValueError("Live tree differs from prepared proposal")
    retrieved = {path: client.blob(current[path][0]) for path in payloads}
    if retrieved != payloads:
        raise ValueError("Live file bytes differ from prepared proposal")
    result = verify_payloads(retrieved, expected_sha, measured_artifact=measured_artifact)
    return dict(status="LIVE_PR_VERIFIED", number=number, head_sha=expected_head, result_sha256=result)


def preflight_proposal(base, expected_sha, payloads, *, repo_root=ROOT, measured_artifact=False):
    """Run the unchanged main gate on the exact proposal, away from the working tree."""
    if not SHA.fullmatch(base):
        raise ValueError("Invalid local preflight base")
    verify_payloads(payloads, expected_sha, measured_artifact=measured_artifact)
    fixed_paths = {PLAYLIST, AUTH, PARTS + "manifest.json", *LEDGERS.values()}
    if any(path not in fixed_paths and not PART.fullmatch(path) for path in payloads):
        raise ValueError("Unexpected local preflight path")
    env = {name: value for name, value in os.environ.items()
           if name not in {"GH_TOKEN", "GITHUB_TOKEN", "V2_ARCHIVE_PASSPHRASE"}}
    try:
        with tempfile.TemporaryDirectory(prefix="owner-gate-") as directory:
            checkout = Path(directory) / "base"
            subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout", "--",
                            str(Path(repo_root).resolve()), str(checkout)],
                           env=env, check=True, capture_output=True, timeout=90)
            for args in (["checkout", "--quiet", "--detach", base],
                         ["update-ref", "refs/remotes/origin/main", base]):
                subprocess.run(["git", *args], cwd=checkout, env=env,
                               check=True, capture_output=True, timeout=90)
            if checksum((checkout / PLAYLIST).read_bytes()) != expected_sha:
                raise ValueError("Local preflight baseline digest mismatch")
            def proposal_path(relative):
                target = checkout / relative
                for node in (target, *target.parents):
                    if node == checkout:
                        break
                    if node.is_symlink():
                        raise ValueError("Local preflight refuses symbolic-link paths")
                return target

            for part in proposal_path(PARTS).glob("*.m3u"):
                relative = part.relative_to(checkout).as_posix()
                if PART.fullmatch(relative) and relative not in payloads:
                    proposal_path(relative).unlink()
            for path, data in payloads.items():
                target = proposal_path(path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            env["PYTHONPATH"] = os.pathsep.join((str(checkout / "v2"), str(checkout)))
            result = subprocess.run([sys.executable, "-m", "v2.main_actions_security_gate"],
                                    cwd=checkout, env=env, capture_output=True, timeout=180)
            report = json.loads(result.stdout)
            if (result.returncode != 0 or not isinstance(report, dict) or report.get("status") != "MAIN_WORKFLOW_FILE_LOCK_PASS"
                    or report.get("errors") != {}):
                raise ValueError("Current production gate rejected the local proposal; no PR was opened")
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        raise ValueError("Local preflight could not run; refresh the checkout of main. No PR was opened") from exc


def require_exact_owner_release(client, paths):
    from v2.package4_owner_metadata import require_owner_publication_release
    from v2.package3_common_engine import unique_checkpoint_keys
    name="v2/tasks/state.json"
    if name not in paths or paths[name][1]!="100644":
        raise ValueError("Missing current OWNER release ledger")
    data=client.blob(paths[name][0])
    if not isinstance(data,bytes) or git_blob(data)!=paths[name][0]:
        raise ValueError("Invalid current OWNER release ledger")
    require_owner_publication_release(json.loads(data,object_pairs_hook=unique_checkpoint_keys))


def publish(client,command,expected_sha,locked,observations,secret,output, *, check_only=False, measured_artifact=None):
    base,tree,paths,raw=load_base(client,expected_sha)
    if not check_only:
        require_exact_owner_release(client,paths)
    if measured_artifact is not None:
        changed = read_measured_artifact(client, measured_artifact, command, expected_sha)
        payloads = complete_measured_artifact_payloads(client, paths, raw, changed, expected_sha)
        payloads[AUTH] = measured_replay_receipt(raw, payloads)
        preflight_proposal(base, expected_sha, payloads, measured_artifact=True)
    else:
        archives={n:client.blob(paths[p][0]) for n,p in LEDGERS.items() if p in paths}
        payloads=build_proposal(raw,command,expected_sha,locked,observations,archives,secret,output,
            admission_reader=lambda address:verify_new_owner_address(client,paths,address,secret))
        if payloads is None:
            return dict(status="NO_CHANGE")
        preflight_proposal(base, expected_sha, payloads)
    if check_only:
        return dict(status="LOCAL_PREFLIGHT_PASS", base_sha256=expected_sha,
                    result_sha256=checksum(payloads[PLAYLIST]), published=False)
    if client.head()!=base:
        raise ValueError("Main advanced before publication")
    changes=[]
    for path,data in payloads.items():
        if paths.get(path) != (git_blob(data), "100644"):
            changes.append(dict(path=path,mode="100644",type="blob",sha=client.put_blob(data)))
    changes.extend(dict(path=p,mode="100644",type="blob",sha=None)
                   for p in paths if PART.fullmatch(p) and p not in payloads)
    newtree=client.repo("POST","git/trees",dict(base_tree=tree,tree=changes))["sha"]
    if client.tree(newtree) != proposed_tree(paths, payloads):
        raise ValueError("Created tree differs from prepared proposal")
    head=client.repo("POST","git/commits",dict(message="Owner verified Turkish channel command",tree=newtree,parents=[base]))["sha"]
    if not SHA.fullmatch(head):
        raise ValueError("Invalid created commit identity")
    created = client.commit(head)
    if created["tree"]["sha"] != newtree or [p["sha"] for p in created["parents"]] != [base]:
        raise ValueError("Created commit differs from prepared proposal")
    if client.head()!=base:
        raise ValueError("Main advanced before branch creation")
    branch="command/ibo-owner-"+uuid.uuid4().hex
    client.repo("POST","git/refs",dict(ref="refs/heads/"+branch,sha=head))
    if client.head()!=base:
        raise ValueError("Main advanced before PR creation")
    pr=client.repo("POST","pulls",dict(title="Owner verified Turkish channel command",head=branch,base="main",
        body="Explicit SHA-bound owner command. Both required CI gates must pass; no direct main write."))
    if measured_artifact is not None:
        report=verify_live(client,pr["number"],head,base,expected_sha,payloads,measured_artifact=True)
    else:
        report=verify_live(client,pr["number"],head,base,expected_sha,payloads)
    report["url"]=pr["html_url"]
    report["status"]="PR_OPEN_LIVE_VERIFIED"
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--command-file",type=Path,required=True)
    p.add_argument("--expected-sha256",required=True)
    p.add_argument("--measured-artifact",type=Path,help="Existing local ZIP for the exact approved measured export")
    p.add_argument("--locked",type=Path)
    p.add_argument("--verified-scope",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--check-only", action="store_true", help="Run local production preflight without opening a PR")
    a=p.parse_args()
    secret=os.environ.pop("V2_ARCHIVE_PASSPHRASE","")
    if a.measured_artifact is not None:
        if any(v is not None for v in (a.locked, a.verified_scope, a.output)):
            p.error("Measured artifact mode does not accept manual transaction inputs")
        report=publish(GitHubOwner(),a.command_file.read_text().strip(),a.expected_sha256,
                       None, None, secret, None, check_only=a.check_only,
                       measured_artifact=a.measured_artifact)
    else:
        if any(v is None for v in (a.locked, a.verified_scope, a.output)):
            p.error("Manual commands require --locked, --verified-scope and --output")
        report=publish(GitHubOwner(),a.command_file.read_text().strip(),a.expected_sha256,a.locked.read_bytes(),
                       json.loads(a.verified_scope.read_text()),secret,a.output,check_only=a.check_only)
    print(json.dumps(report,ensure_ascii=False))

if __name__=="__main__":
    main()
