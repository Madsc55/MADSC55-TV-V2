"""Re-use the existing bounded decoder and media review for today's working records.
No discovery, identity inference, playlist mutation or health-day/streak updates.
"""
import json
import os
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

from v2.step7_existing_health import selection, existing_release, SHA, RELEASE
from v2.playlist_parts_manager import ROOT, PLAYLIST, checksum, split_records
from v2.ibo_import_visibility_audit import record_fields
from v2.stream_health_history_store import validate_source
from v2.setup_scope_guard import _unique

CONFIRM = "READ_ONLY_STEP7_QUALITY"
RECEIPT = "v2/reports/stream-health-history/2026-12-23-step7-manual.json"
PIN = "e73c2bb751aa788887fede535b830f77e0be411aa8954ab38f82d096ea889f3c"

def targets(raw, receipt):
    if checksum(receipt) != PIN:
        raise ValueError("First-day health receipt changed")
    doc = json.loads(receipt, object_pairs_hook=_unique)
    if (doc["playlist_integrity"]["playlist_sha256"] != SHA
            or doc["source"]["run_id"] != 51313473258
            or doc["record_status_counts"].get("OK") != 615):
        raise ValueError("First-day health receipt mismatch")
    _, rows, _ = selection(raw)
    by_position = {r["position"]:r for r in rows}
    seen = set()
    current = split_records(raw)[1]
    groups = defaultdict(list)
    for row in doc["records"]:
        pos, rank, category, fingerprint, url_hash, status, reason = row
        if pos in seen or pos not in by_position:
            raise ValueError("Unknown or repeated health position")
        seen.add(pos)
        actual = by_position[pos]
        if (actual["record_sha256"] != fingerprint or actual["url_sha256"] != url_hash
                or actual["category_position"] != rank):
            raise ValueError("Health receipt no longer matches playlist")
        if status != "OK":
            continue
        if reason != "decoded_av":
            raise ValueError("Missing positive AV evidence")
        name = record_fields(current[pos-1])[1].decode().strip()
        groups[url_hash].append(dict(position=pos, record_sha256=fingerprint,
                                     url=actual["_url"], label=name))
    if len(seen) != len(rows) or len(groups) != 415 or sum(map(len,groups.values())) != 615:
        raise ValueError("Incomplete quality target coverage")
    return groups

def compact_sample(data, programs, exe, *, model, labels):
    from v2.stage2_unified_runner import observe_local
    from v2.yedekler_quality_review import quality
    from v2.package8_media_quality import language_observations
    if len(programs) > 1 or not 0 < len(data) <= 3_000_000:
        return {"status":"PROGRAM_OR_SAMPLE_REVIEW_REQUIRED"}
    local = observe_local(data,"mpegts",exe,model,identity_labels=labels)
    result = quality(data,"mpegts",exe)
    return {"status":"BOUNDED_LOCAL_OBSERVATION","sample_sha256":checksum(data),
            "measurements":local.get("measurements",{}),
            "sample_quality":result,
            "speech_and_subtitle_hints":language_observations([local]),
            "ocr_catalogue_label_hint":local.get("ocr",{}).get("catalogue_label_observed") is True,
            "publisher_identity_verified":False}

def main():
    from v2.package6_setup_security import playlist_integrity
    from v2.package8_repository_inputs import sealed_runtime_inputs
    from v2.package_a_transaction import authenticated_blocks
    from v2.package7_production_proposal import historical_blocks
    from v2.active_target_tv_audit import attempts
    from v2.full_playlist_av_decode import decode_url,get_local_ffmpeg
    from shared_url_safe_probe import owner_iptv_scope
    from v2.stream_health_job import write_output
    state=json.loads((ROOT/"v2/tasks/state.json").read_bytes(),object_pairs_hook=_unique)
    existing_release(state,os.environ,confirmation=CONFIRM)
    if state[RELEASE].get("quality_receipt_sha256") != PIN:
        raise ValueError("Quality receipt not OWNER-approved")
    head = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    source=dict(repository=os.environ["GITHUB_REPOSITORY"],ref=os.environ["GITHUB_REF"],
                event=os.environ["GITHUB_EVENT_NAME"],head_sha=head,
                run_id=int(os.environ["GITHUB_RUN_ID"]),run_attempt=1)
    validate_source(source)
    if head != os.environ["GITHUB_SHA"] or subprocess.check_output(
            ["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True).strip():
        raise ValueError("Unverified checkout")
    integrity=playlist_integrity(ROOT)
    groups=targets(PLAYLIST.read_bytes(),(ROOT/RECEIPT).read_bytes())
    temp=Path(os.environ["RUNNER_TEMP"]).resolve()
    if temp==ROOT or ROOT in temp.parents or not temp.is_dir() or not get_local_ffmpeg():
        raise ValueError("Isolated decoder required")
    resolved,deleted,dedup,_=sealed_runtime_inputs(ROOT,os.environ)
    blocked=historical_blocks(ROOT,temp)|authenticated_blocks(deleted,dedup,resolved["V2_ARCHIVE_PASSPHRASE"])
    del resolved,deleted,dedup
    os.environ.pop("V2_ARCHIVE_PASSPHRASE",None)
    from faster_whisper import WhisperModel
    model=WhisperModel(os.environ["V2_AUDIT_WHISPER_MODEL"],device="cpu",compute_type="int8",
                       cpu_threads=2,num_workers=1,local_files_only=True)
    def review(pair):
        identity, rows=pair
        url=rows[0]["url"]
        if any(x["url"]!=url for x in rows):
            raise ValueError("Ambiguous exact URL identity")
        def probe(address, exclusions):
            with owner_iptv_scope(address, exclusions, {address},active_audit=True,
                                  diagnostic_current_root=True):
                return decode_url(address,follow_manifest_redirect=True,
                    observe_sample=partial(compact_sample,model=model,labels=[x["label"] for x in rows]))
        observation=attempts(url,blocked,probe)
        return dict(url_sha256=identity,records=[dict(position=x["position"],record_sha256=x["record_sha256"])
                                                for x in rows],**observation)
    # Limit concurrent local ASR and decoders; no broad catalogue IO.
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(review,sorted(groups.items())))
    if playlist_integrity(ROOT)!=integrity:
        raise ValueError("Playlist changed")
    counts=Counter(x["status"] for x in results)
    report=dict(source=source,playlist_sha256=SHA,health_receipt_sha256=PIN,
                records=615,unique_urls=415,counts=dict(counts),results=results,
                physical_changes=False,discovery=False,production_accepted=False)
    write_output(temp/"step7-existing"/"quality.json",report,ROOT,temp)
    print("Targeted quality observations:",len(results),"addresses, 615 records; outcomes:",dict(counts))

if __name__=="__main__":
    main()
