"""Re-use the existing bounded decoder and media review for today's working records.
No discovery, identity inference, playlist mutation or health-day/streak updates.
"""
import json
import os
import re
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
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

def bounded_long_probe(address, exe, *, model, labels, inspector=None, language_summary=None):
    """Use the existing pinned, bounded multi-segment collector for 20s quality.
    Never promote a partial, discontinuous, ambiguous or non-TS observation.
    """
    from v2.stage2_unified_runner import observe_local
    if language_summary is None:
        from v2.package8_media_quality import language_observations
        language_summary=language_observations
    from v2.yedekler_quality_review import inspect, MAX_BYTES, MEDIA_SECONDS
    from shared_url_safe_probe import program_table
    inspector = inspector or inspect

    def observe(data, fmt):
        if fmt != "mpegts" or not 0 < len(data) <= MAX_BYTES:
            return {"status": "UNSUPPORTED_LOCAL_FORMAT"}
        programs=program_table(data)
        if len(programs)>1:
            return {"status":"MULTIPROGRAM_REQUIRES_SELECTION"}
        if len(programs)!=1 or not programs[0]["video_pids"] or not programs[0]["audio_pids"]:
            return {"status":"PROGRAM_OR_SAMPLE_REVIEW_REQUIRED"}
        local=observe_local(data,fmt,exe,model,identity_labels=labels)
        return {"status":"BOUNDED_LOCAL_OBSERVATION","sample_sha256":checksum(data),
                "measurements":local.get("measurements",{}),
                "program_sha256":checksum(json.dumps(programs[0],sort_keys=True).encode()),
                "speech_and_subtitle_hints":language_summary([local]),
                "ocr_catalogue_label_hint":local.get("ocr",{}).get("catalogue_label_observed") is True,
                "publisher_identity_verified":False}

    rows=inspector(address,exe,timeout=12,seconds=MEDIA_SECONDS,language_probe=observe)
    if not rows:
        return {"status":"NO_MEDIA_OBSERVATION"}
    # A collector may emit an error followed by a retained partial observation.
    # Preserve the error, and never describe such an attempt as full quality.
    samples=[r for r in rows if isinstance(r.get("language_review"),dict)]
    if len(samples)!=1:
        return {"status":str(rows[-1].get("status","UNVERIFIED"))}
    result=samples[0]
    media=dict(result["language_review"])
    measured={k:v for k,v in result.items() if k!="language_review"}
    media["sample_quality"]=measured
    if media.get("status")!="BOUNDED_LOCAL_OBSERVATION":
        return {"status":media.get("status","UNVERIFIED"),"media_observation":media}
    video=result.get("video") is True
    audio=result.get("audio") is True
    media["quality_sample_eligible"]=bool(
        len(rows)==1 and video and audio and result.get("full_sample") is True
        and result.get("contiguous_timestamps") is True
        and min(result.get("video_seconds",0),result.get("audio_seconds",0))>=MEDIA_SECONDS-0.5
        and not result.get("quality_flags"))
    media["capture_error_observed"]=len(rows)!=1
    return {"status":"VIDEO_AND_AUDIO_DECODED" if video and audio else "PARTIAL_MEDIA",
            "decoded_video":video,"decoded_audio":audio,"media_observation":media}

def independent_quality_observation(result):
    samples=[r.get("media_observation",{}) for r in result["attempts"]]
    eligible=[r for r in samples if r.get("quality_sample_eligible") is True]
    return (len(eligible)==2 and len({r.get("sample_sha256") for r in eligible})==2
            and all(isinstance(r.get("sample_sha256"),str) and re.fullmatch(r"[a-f0-9]{64}",r["sample_sha256"]) for r in eligible)
            and len({r.get("program_sha256") for r in eligible})==1
            and all(isinstance(r.get("program_sha256"),str) and re.fullmatch(r"[a-f0-9]{64}",r["program_sha256"]) for r in eligible))

def main():
    from v2.package6_setup_security import playlist_integrity
    from v2.package8_repository_inputs import sealed_runtime_inputs
    from v2.package_a_transaction import authenticated_blocks
    from v2.package7_production_proposal import historical_blocks
    from v2.active_target_tv_audit import attempts
    from v2.yedekler_quality_review import get_quality_decoder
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
    exe=get_quality_decoder()
    if temp==ROOT or ROOT in temp.parents or not temp.is_dir() or not exe:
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
                return bounded_long_probe(address,exe,model=model,labels=[x["label"] for x in rows])
        observation=attempts(url,blocked,probe)
        observation["independent_20s_quality_observation"]=independent_quality_observation(observation)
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
                independent_20s_quality_urls=sum(r["independent_20s_quality_observation"] for r in results),
                physical_changes=False,discovery=False,production_accepted=False)
    write_output(temp/"step7-existing"/"quality.json",report,ROOT,temp)
    print("Targeted quality observations:",len(results),"addresses, 615 records; outcomes:",dict(counts))

if __name__=="__main__":
    main()
