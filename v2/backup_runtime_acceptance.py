"""Real-input, no-network decision filtering and isolated post-rename recovery receipts."""
import base64
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
import signal
import tempfile

from v2.channel_command_engine import record_url
from v2.playlist_parts_manager import PLAYLIST, PARTS, checksum, split_records, verified_parts
from v2.secure_archive import decrypt, _read_regular_bounded
from v2.package3_common_engine import unique_checkpoint_keys
from v2.shared_url_identity import url_hashes, normalized_url
from v2.production_payload_bundle import MAX_FILE, reconcile_isolated_files

def decision_filter_receipt(deleted,dedup,env,root):
    """Authenticate actual archive/decision inputs and exercise both real exclusion gates."""
    from v2.package_b_readonly_acceptance import archive_coverage,verified_decision_blob
    from v2.block2_owner_integration import filter_discovery
    from v2.discover import candidate_pool
    from v2.package_a_transaction import authenticated_blocks
    archive_coverage(deleted,dedup,env)
    _,decisions=verified_decision_blob(env)
    rejected=set(decisions)
    key=env["V2_ARCHIVE_PASSPHRASE"]
    blocked=authenticated_blocks(deleted,dedup,key)
    rows=[]
    records=[]
    covered=set()
    for blob in (deleted,dedup):
        doc=json.loads(decrypt(blob,key),object_pairs_hook=unique_checkpoint_keys)
        for entry in doc["entries"].values():
            raw=base64.b64decode(entry["record_b64"],validate=True)
            if checksum(raw)!=entry["record_sha256"]:
                raise ValueError("Archived occurrence digest mismatch")
            url=record_url(raw)
            hashes=url_hashes(url)
            if not hashes or not hashes<=blocked:
                raise ValueError("Unauthenticated archive occurrence")
            rows.append({"url":url})
            records.append(raw)
            covered.update(hashes&rejected)
    if not covered:
        raise ValueError("No current decisions linked to genuine archive inputs")
    baseline=filter_discovery(rows,set())
    expected=[r for r in baseline if not url_hashes(r["url"])&rejected]
    filtered=filter_discovery(rows,rejected)
    if baseline!=rows or filtered!=expected or filter_discovery(rows,blocked|rejected):
        raise ValueError("Runtime exclusion filter mismatch")
    # Use genuine authenticated archive records as a private replay catalogue.
    # Header-only inventory isolates the decision effect; neither is a live source.
    text=(b"#EXTM3U\n"+b"".join(r.rstrip(b"\r\n")+b"\n" for r in records)).decode("utf-8-sig")
    sources=[("archived-runtime-replay",text)]
    scopes={"archived-runtime-replay":"candidate"}
    baseline_pool,_=candidate_pool(sources,"#EXTM3U",scopes,blocked=set(),backup_text="#EXTM3U")
    decision_pool,_=candidate_pool(sources,"#EXTM3U",scopes,blocked=rejected,backup_text="#EXTM3U")
    # A claim's exact hash or any normalized alias can exclude the entire URL.
    from collections import defaultdict
    aliases=defaultdict(set)
    for row in rows:
        aliases[normalized_url(row["url"])].update(url_hashes(row["url"]))
    expected_pool=[r for r in baseline_pool if not aliases[normalized_url(r["url"])]&rejected]
    if decision_pool!=expected_pool:
        raise ValueError("Production candidate pool decision filter mismatch")
    root=Path(root)
    live=_read_regular_bounded(root/PLAYLIST.name,MAX_FILE)
    backup=_read_regular_bounded(root/"YEDEKLER_PLAYLISTESI.m3u8",MAX_FILE)
    production_pool,_=candidate_pool(sources,live.decode("utf-8-sig"),scopes,
                                     blocked=blocked|rejected,backup_text=backup.decode("utf-8-sig"))
    if production_pool:
        raise ValueError("Authenticated archived URL escaped current production pool")
    if (_read_regular_bounded(root/PLAYLIST.name,MAX_FILE)!=live or
            _read_regular_bounded(root/"YEDEKLER_PLAYLISTESI.m3u8",MAX_FILE)!=backup):
        raise ValueError("Production snapshot changed during verification")
    return {"status":"AUTHENTICATED_RUNTIME_FILTER_ENFORCEMENT_VERIFIED" if covered==rejected else "PARTIAL_AUTHENTICATED_RUNTIME_FILTER",
            "decision_count":len(rejected),"decision_hashes_linked_to_real_records":len(covered),
            "archive_occurrences":len(rows),"decision_filter_rejected_occurrences":len(baseline)-len(filtered),
            "isolated_candidate_pool_preblock":len(baseline_pool),
            "isolated_candidate_pool_decision_rejected":len(baseline_pool)-len(decision_pool),
            "current_production_pool_escaped_archive_records":len(production_pool),
            "all_decisions_linked":covered==rejected,"read_only_runtime_filter_accepted":covered==rejected,
            "runtime_integration_accepted":False,"live_source_discovery":False,
            "network_requests":0,"playlist_modified":False}

def read_snapshot(root):
    root=Path(root)
    from v2.package8_repository_inputs import DIRECTORY,NAMES
    parts=root/"v2/playlists/parts"
    rebuilt,manifest=verified_parts(parts)
    raw=_read_regular_bounded(root/PLAYLIST.name,MAX_FILE)
    if rebuilt!=raw or len(manifest["entries"])!=22:
        raise ValueError("Current canonical parts mismatch")
    pins=json.loads(_read_regular_bounded(root/DIRECTORY/"manifest.json",4096),
                    object_pairs_hook=unique_checkpoint_keys)["sha256"]
    paths=[PLAYLIST.name,"v2/playlists/parts/manifest.json"]+[
           "v2/playlists/parts/"+e["file"] for e in manifest["entries"]]
    paths.extend((DIRECTORY/(name+".enc")).as_posix() for name in NAMES)
    files={p:_read_regular_bounded(root/p,MAX_FILE) for p in paths}
    if len(files)!=27 or any(checksum(files[(DIRECTORY/(name+".enc")).as_posix()])!=pins[name] for name in NAMES):
        raise ValueError("Current encrypted snapshot mismatch")
    return files,pins,len(split_records(raw)[1])

def interrupt_after_promotion(target, files, verify):
    """Terminate only the disposable worker after rename, before acknowledgement."""
    from v2 import production_payload_bundle as bundle
    def child():
        original=bundle._promote_no_replace
        def killed_after_promote(*args):
            original(*args)
            os.kill(os.getpid(),signal.SIGKILL)
        bundle._promote_no_replace=killed_after_promote
        bundle.materialize_isolated_files(target,files,verify)
    ctx=multiprocessing.get_context("fork")
    p=ctx.Process(target=child)
    p.start()
    p.join(30)
    if p.is_alive():
        p.kill()
        p.join(5)
        raise ValueError("Recovery child did not reach promotion")
    if p.exitcode!=-signal.SIGKILL or not target.is_dir():
        raise ValueError("Post-promotion loss not observed")
    return p.exitcode


def post_promotion_recovery(root):
    """Real MAIN bytes; kill only a disposable child after atomic rename, reconcile exact bytes."""
    files,pins,count=read_snapshot(root)
    def verify(path):
        actual={n:_read_regular_bounded(path/n,MAX_FILE) for n in files}
        rebuilt,manifest=verified_parts(path/"v2/playlists/parts")
        if rebuilt!=actual[PLAYLIST.name] or len(manifest["entries"])!=22:
            raise ValueError("Recovery parts mismatch")
        if len(split_records(rebuilt)[1])!=count:
            raise ValueError("Recovery channel count mismatch")
        return actual
    with tempfile.TemporaryDirectory(prefix="owner-post-commit-recovery-") as tmp:
        target=Path(tmp)/"restored"
        exit_code=interrupt_after_promotion(target,files,verify)
        if verify(target)!=files:
            raise ValueError("Partial output after atomic promotion")
        inode=target.stat().st_ino
        receipt=reconcile_isolated_files(target,files,verify)
        if receipt["rewritten"] or target.stat().st_ino!=inode or verify(target)!=files:
            raise ValueError("Recovery acknowledged different data")
        if list(Path(tmp).iterdir())!=[target]:
            raise ValueError("Recognized staging not cleaned")
        if read_snapshot(root)!=(files,pins,count):
            raise ValueError("Source snapshot changed")
    return {"status":"REAL_PAYLOAD_POST_PROMOTION_RESTART_VERIFIED",
            "snapshot_files":len(files),"parts":22,"encrypted_archives":3,
            "playlist_records":count,"playlist_sha256":checksum(files[PLAYLIST.name]),
            "actual_child_exit":exit_code,"all_bytes_identical":True,"already_promoted_target_preserved":True,
            "source_unchanged":True,"recognized_staging_cleaned":True,
            "production_written":False,"real_live_production_interruption_accepted":False}
