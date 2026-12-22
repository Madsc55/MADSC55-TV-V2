"""Manual, existing active target-TV inventory only; no discovery or mutations."""
import hashlib
import json
import os
import re
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit
from v2.playlist_parts_manager import PLAYLIST, ROOT, split_records, category
from v2.channel_command_engine import key, record_url
from v2.ibo_import_visibility_audit import record_fields
from v2.discover import entries, turkish_candidate, excluded_claim
from v2.owner_metadata_filter import excluded_record
from v2.shared_url_identity import normalized_url, url_hashes
from v2.full_playlist_av_decode import decode_url, get_local_ffmpeg
# The existing decoder imports this same top-level sampler.
from shared_url_safe_probe import owner_iptv_scope

ACTIVE={key(x) for x in ("FAVORİLER","FAVORİLER 1","FAVORİLER 2","ULUSAL-HEPSİ",
    "SİNEMA","HABER","SPOR","BELGESEL","ÇOCUK","MÜZİK","YEREL","DİNİ")}
BACKUP=key("YEDEKLER")
TURK_ARCHIVE=key("TÜRK ARŞİVİ")
IN_SCOPE=ACTIVE|{BACKUP}
BASELINE_GLOBAL_COLLISIONS=135
BASELINE_SHA="d306fec4e7d9ea2740f61390c49ab7e62b4ce0501208981f7943de1f100346f4"
REPO="Madsc55/MADSC55-TV-V2"

def sha(value):
    return hashlib.sha256(value).hexdigest()

def select(raw, *, owner_category_review=False):
    selected=[]
    skipped=Counter()
    for pos,record in enumerate(split_records(raw)[1],1):
        try:
            group=key(category(record))
        except (ValueError,UnicodeError):
            skipped["INVALID_CATEGORY"]+=1
            continue
        if group not in IN_SCOPE:
            skipped["OUTSIDE_ACTIVE_SCOPE"]+=1
            continue
        try:
            attrs,name,_=record_fields(record)
            if len(attrs[b"group-title"])!=1 or len(attrs.get(b"tvg-id",[]))>1:
                raise ValueError("ambiguous metadata")
            url=record_url(record)
            parsed=list(entries(record.decode("utf-8")))
            if len(parsed)!=1 or parsed[0]["url"]!=url or not normalized_url(url):
                raise ValueError("invalid active record")
            row=parsed[0]
            if excluded_record(record) or excluded_claim(row):
                skipped["NON_TV_OR_PROTECTED_METADATA"]+=1
                continue
            # Explicit target origin/language or recognizable target metadata;
            # never infer nationality solely from an active category.
            target_hint=turkish_candidate(row,"candidate")
            if owner_category_review and not target_hint and (row.get("country") or row.get("language")):
                skipped["EXPLICIT_NON_TARGET_METADATA"]+=1
                continue
            selected.append(dict(position=pos,category=group,original_category=category(record),name=name.decode("utf-8").strip(),
                tvg_id=row["tvg_id"].strip().casefold(),url=url,record_sha256=sha(record),
                target_metadata_hint=target_hint,program_number=row.get("program_number")))
        except (ValueError,UnicodeError):
            skipped["INVALID_ACTIVE_RECORD"]+=1
    return selected,dict(skipped)

QUARANTINE_CATEGORY = "⚠️ ÇALIŞMAYANLAR"
QUARANTINE_STATUSES = frozenset({"NOT_WORKING_IN_SAMPLES", "INTERMITTENT"})

def quarantine_decision(record, status, *, owner_verified=False):
    """Return a reversible per-record decision, never a deletion or playlist write."""
    original = record.get("original_category", record.get("category"))
    decision = dict(action="KEEP", automatic_removal_allowed=False)
    if not isinstance(original, str) or not original:
        return decision
    group = key(original)
    if group not in IN_SCOPE | {TURK_ARCHIVE}:
        return decision
    if not (record.get("target_metadata_hint") is True or owner_verified is True):
        return decision
    if status not in QUARANTINE_STATUSES:
        return decision
    if key(record.get("category", original)) == key(QUARANTINE_CATEGORY):
        return decision
    return dict(action="QUARANTINE", original_category=original,
                destination_category=QUARANTINE_CATEGORY,
                position=record["position"], record_sha256=record["record_sha256"],
                reason=status, automatic_removal_allowed=False,
                owner_restore_allowed=True)


def current_audit_exclusions(root, env, temp, *, allow_empty_archive=False):
    """Allow missing/oversized encrypted inputs only for read-only diagnostics.

    Preserve pinned historical and local snapshot exclusions; an incomplete
    encrypted inventory never authorizes quarantine, deletion or publication.
    Invalid encoding, conflicting pins and authentication failures remain fatal.
    """
    from v2.package7_production_proposal import historical_blocks
    from v2.package8_repository_inputs import repository_inputs, SNAPSHOTS
    from v2.package7_manual_discovery import archive_inputs
    from v2.package_a_transaction import authenticated_blocks
    from v2.secure_archive import _read_regular_bounded
    from v2.discovery_archive_readiness import MAX_ARCHIVE_BYTES
    blocked = historical_blocks(root, temp)
    resolved = repository_inputs(root, env)
    try:
        deleted, dedup = archive_inputs(resolved)
    except ValueError as exc:
        if not allow_empty_archive or str(exc) != "Missing or oversized archive input":
            raise
        for path, count, pin, _ in SNAPSHOTS:
            source = _read_regular_bounded(root / path, MAX_ARCHIVE_BYTES)
            records = split_records(source)[1]
            if sha(source) != pin or len(records) != count:
                raise ValueError("Pinned local exclusion snapshot mismatch")
            for record in records:
                blocked.update(url_hashes(record_url(record)))
        return blocked, False
    blocked.update(authenticated_blocks(deleted, dedup, resolved["V2_ARCHIVE_PASSPHRASE"]))
    return blocked, True


def full_owner_inventory(raw, blocked):
    """Account for each OWNER-category record, including non-probeable records.

    OWNER membership permits diagnostic sampling, not broadcaster identity proof.
    Unknown backup identities are diagnostic only; explicit foreign claims remain excluded.
    """
    from v2.owner_name_review import turkish_upper
    from v2.package_a_transaction import protected_group
    selected, deferred = defaultdict(list), []
    for pos, record in enumerate(split_records(raw)[1], 1):
        label = category(record)
        group = key(label)
        if protected_group(label) or group not in IN_SCOPE | {TURK_ARCHIVE}:
            continue
        row = dict(position=pos, category=group, original_category=label,
                   record_sha256=sha(record))
        def defer(reason):
            deferred.append(dict(row, status=reason))
        try:
            attrs, name, findings = record_fields(record)
            address = record_url(record)
            parsed = list(entries(record.decode("utf-8")))
            identity = normalized_url(address)
            if len(attrs.get(b"group-title", [])) != 1 or len(parsed) != 1 or parsed[0]["url"] != address or not identity:
                defer("INVALID_RECORD")
                continue
            if excluded_record(record) or excluded_claim(parsed[0]):
                defer("NON_TV_OR_PROTECTED_METADATA")
                continue
            if findings:
                defer("AMBIGUOUS_METADATA")
                continue
            hint = turkish_candidate(parsed[0], "candidate")
            if not hint and (parsed[0].get("country") or parsed[0].get("language")):
                defer("EXPLICIT_NON_TARGET_METADATA")
                continue
            selected[identity].append(dict(row, target_metadata_hint=hint,
                metadata_review=dict(missing_logo=not any(v.strip() for v in attrs.get(b"tvg-logo", [])),
                                     uppercase_review_required=name.decode() != turkish_upper(name.decode())),
                url=address, archive_overlap=bool(url_hashes(address) & blocked),
                program_number=parsed[0].get("program_number")))
        except (ValueError, UnicodeError):
            defer("INVALID_RECORD")
    return selected, deferred


def owner_record_sample_status(result, selector):
    """Keep transport failures and ambiguous programs distinct from AV failures."""
    observed = {"VIDEO_AND_AUDIO_DECODED", "VIDEO_ONLY_DECODED",
                "AUDIO_ONLY_DECODED", "NO_DECODED_FRAME_IN_SAMPLE"}
    samples = result["attempts"]
    if len(samples) != 2:
        return "UNVERIFIED"
    codes = {s["status"] for s in samples}
    if codes & {"HTTP_403", "HTTP_451"}:
        return "GEO_BLOCKED_KEEP"
    if codes <= {"HTTP_404", "HTTP_410", "CONNECTION_REFUSED"}:
        return "DEAD_ENDPOINT_SAMPLE"

    if selector is not None or any(s.get("multiprogram") for s in samples):
        matches = [[p for p in s.get("programs", []) if p["program_number"] == selector]
                   for s in samples]
        if selector is None or any(len(m) != 1 for m in matches):
            return "PROGRAM_UNVERIFIED"
        good = sum(m[0]["video"] and m[0]["audio"] for m in matches)
        return "WORKING_SAMPLE" if good == 2 else "INTERMITTENT" if good else "NOT_WORKING_IN_SAMPLES"
    if any(s["status"] not in observed for s in samples):
        return "TRANSPORT_OR_POLICY_UNVERIFIED"
    return result["status"]


def measure_owner_sample(data, programs, executable):
    """Measure only the bounded local TV sample used by the decoder."""
    from v2.stage2_unified_runner import local_measurement
    if len(programs) != 1 or len(programs[0]["video_pids"]) != 1:
        return {"status": "SINGLE_VIDEO_PROGRAM_REQUIRED"}
    measurement = local_measurement(data, "mpegts")
    return {"status": "SAMPLE_OBSERVED", "sample": {
        "sample_sha256": sha(data), "measurements": measurement}}


def measured_owner_label(attempt_rows):
    samples = {}
    for attempt in attempt_rows:
        if not (attempt.get("video") and attempt.get("audio")) or attempt.get("multiprogram") or attempt.get("hls_master_sampled"):
            return None
        sample = (attempt.get("media_observation") or {}).get("sample", {})
        dimensions = sample.get("measurements", {})
        height, width = dimensions.get("height"), dimensions.get("width")
        digest = sample.get("sample_sha256", "")
        if (type(height) is not int or type(width) is not int or min(height, width) <= 0
                or not re.fullmatch(r"[a-f0-9]{64}", digest)):
            return None
        samples[digest] = height
    if len(samples) != 2:
        return None
    height = min(samples.values())
    return "4K" if height >= 2160 else "FULL HD" if height >= 1080 else "HD" if height >= 720 else "SD"


def owner_diagnostic_probe(url, blocked):
    """Only the current selected root may overlap archive exclusions.
    Redirects and media subresources still pass the original exclusion checks.
    """
    from shared_url_safe_probe import bounded_get
    with owner_iptv_scope(url, blocked, {url}, active_audit=True,
                          diagnostic_current_root=True):
        return decode_url(url, follow_manifest_redirect=True,
                          fetcher=bounded_get, observe_sample=measure_owner_sample)


def owner_diagnostic_decision(row, status, archive_complete):
    # No transport failure proves permanent failure. Archive overlaps and
    # unknown identities remain KEEP; any quarantine is a reversible proposal.
    if (archive_complete and not row.get("archive_overlap") and
            status in {"DEAD_ENDPOINT_SAMPLE", "NOT_WORKING_IN_SAMPLES"}):
        decision = quarantine_decision(row, "NOT_WORKING_IN_SAMPLES")
    else:
        decision = {"action": "KEEP", "automatic_removal_allowed": False}
    if "metadata_review" in row:
        decision["metadata_review"] = row["metadata_review"]
    return decision


def scoped_probe(url,blocked,*,observe_sample=None):
    # Allow bounded public HTTPS CDN hops only in this selected audit scope.
    with owner_iptv_scope(url,blocked,{url},active_audit=True):
        return decode_url(url,follow_manifest_redirect=True,observe_sample=observe_sample)

def verified_subtitle_tracks(attempts):
    """Match independently classified texts across both single-program AV samples."""
    observations = []
    for attempt in attempts:
        media = attempt.get("media_observation") or {}
        if (attempt.get("multiprogram") or not attempt.get("video") or not attempt.get("audio")
                or media.get("status") != "SAMPLE_OBSERVED"):
            return []
        tracks = media["sample"].get("subtitle_independent_review", {}).get("tracks", [])
        observations.append({t["track_index"]: t["classified_text_sha256"][0] for t in tracks
                             if t.get("all_samples_turkish") is True
                             and len(t.get("classified_text_sha256", [])) == 1})
    if len(observations) != 2:
        return []
    first, second = observations
    return sorted(index for index in first.keys() & second.keys() if first[index] != second[index])


def attempts(url,blocked,probe):
    results=[]
    for _ in range(2):
        try:
            row=probe(url,blocked)
            status=row.get("status","UNVERIFIED")
            if not isinstance(status,str) or not re.fullmatch(r"[A-Z0-9_]{1,80}",status):
                status="UNVERIFIED"
            results.append(dict(status=status,video=row.get("decoded_video") is True,
                                audio=row.get("decoded_audio") is True,
                                media_observation=row.get("media_observation",{}),
                                hls_master_sampled=row.get("hls_master_sampled") is True,
                                multiprogram=(row.get("status")=="MULTIPROGRAM_REQUIRES_SELECTION" or (type(row.get("mpegts_program_count")) is int and row["mpegts_program_count"]>1)),
                                programs=[dict(program_number=p["program_number"],video=p.get("decoded_video") is True,audio=p.get("decoded_audio") is True) for p in row.get("program_observations",[]) if isinstance(p,dict) and type(p.get("program_number")) is int and 1<=p["program_number"]<=65535][:16]))
        except Exception:
            results.append(dict(status="PROBE_ERROR",video=False,audio=False))
    if probe is owner_diagnostic_probe:
        results[-1]["single_program_measured_label"] = measured_owner_label(results)
    good=sum(r["video"] and r["audio"] for r in results)
    status=("WORKING_SAMPLE" if good==2 else "INTERMITTENT" if good else
            "NOT_WORKING_IN_SAMPLES")
    if any(r.get("multiprogram") for r in results):
        status="MULTIPROGRAM_REQUIRES_SELECTION"
    return dict(status=status,attempts=results,permanently_broken_verified=False,
                verified_turkish_subtitle_tracks=verified_subtitle_tracks(results))

def sampled_quarantine_decision(record, status, observations):
    # A failed decode, blocked request or unsupported container does not
    # establish that the stream is gone. The report is advisory even on 404/410.
    statuses = [observation["status"] for observation in observations]
    if (len(statuses) == 2 and statuses[0] == statuses[1]
            and statuses[0] in {"HTTP_404", "HTTP_410"}
            and not any(row.get("video") or row.get("audio") or row.get("multiprogram")
                        for row in observations)):
        return quarantine_decision(record, status)
    return {"action": "KEEP", "automatic_removal_allowed": False}


def audit_active(raw,*,probe=scoped_probe,target_only=False,owner_category_review=False):
    selected,skipped=select(raw,owner_category_review=owner_category_review)
    if target_only:
        skipped["TARGET_METADATA_UNVERIFIED"] = sum(not r["target_metadata_hint"] for r in selected)
        selected = [r for r in selected if r["target_metadata_hint"]]
    by_url=defaultdict(list)
    by_id=defaultdict(list)
    for row in selected:
        by_url[normalized_url(row["url"])].append(row)
        if row["tvg_id"]:
            by_id[row["tvg_id"]].append(row)
    # Only explicitly allowed active, backup and Turkish archive records enter the probe.
    # Foreign and main archive categories never enter this inventory.
    def inspect(pair):
        identity,rows=pair
        result=attempts(rows[0]["url"],frozenset(),probe)
        return dict(url_sha256=sha(identity.encode()),**result,
                    records=[{k:v for k,v in row.items() if k not in ("url","tvg_id")}
                             for row in rows])
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(inspect,sorted(by_url.items())))
    collisions=[dict(tvg_id_sha256=sha(ident.encode()),positions=[r["position"] for r in rows],
                     distinct_urls=len({normalized_url(r["url"]) for r in rows}))
                for ident,rows in sorted(by_id.items())
                if len({normalized_url(r["url"]) for r in rows})>1]
    same_category=[]
    cross_category=[]
    for result in results:
        categories=defaultdict(list)
        for record in result["records"]:
            categories[record["category"]].append(record)
        for group,rows in sorted(categories.items()):
            if len(rows)>1:
                same_category.append(dict(url_sha256=result["url_sha256"],category=group,
                                          records=rows,automatic_removal_allowed=False))
        if len(categories)>1:
            cross_category.append(dict(url_sha256=result["url_sha256"],records=result["records"],
                                       automatic_removal_allowed=False))
    status_by_position={}
    for result in results:
        for record in result["records"]:
            selector=record.get("program_number")
            status=result["status"]
            if status=="MULTIPROGRAM_REQUIRES_SELECTION" or selector is not None:
                matches=[[p for p in a.get("programs",[]) if p["program_number"]==selector]
                         for a in result["attempts"]]
                if selector is None or any(len(m)!=1 for m in matches):
                    status="PROGRAM_UNVERIFIED"
                else:
                    good=sum(m[0]["video"] and m[0]["audio"] for m in matches)
                    status="WORKING_SAMPLE" if good==2 else "INTERMITTENT" if good else "NOT_WORKING_IN_SAMPLES"
            record["program_sample_status"]=status
            record["broadcaster_identity_verified"]=False
            record["automatic_removal_allowed"]=False
            record["quarantine_decision"] = sampled_quarantine_decision(record, status, result["attempts"])
            status_by_position[record["position"]]=status
    scopes={"active":ACTIVE,"backups":{BACKUP}}
    scope_results={}
    for label,groups in scopes.items():
        rows=[r for r in selected if r["category"] in groups]
        scope_results[label]=dict(records=len(rows),
            counts=dict(Counter(status_by_position[r["position"]] for r in rows)),
            unique_urls=len({normalized_url(r["url"]) for r in rows}))
    backup_matches=[]
    for ident,rows in sorted(by_id.items()):
        failed=[r for r in rows if r["category"] in ACTIVE and
                status_by_position[r["position"]]=="NOT_WORKING_IN_SAMPLES"]
        good=[r for r in rows if r["category"] == BACKUP and
              status_by_position[r["position"]]=="WORKING_SAMPLE"]
        for row in failed:
            # Matching ID AND exact casefolded display name: metadata hint only.
            matches=[r for r in good if r["name"].strip().casefold()==row["name"].strip().casefold()
                     and normalized_url(r["url"])!=normalized_url(row["url"])]
            if matches:
                backup_matches.append(dict(active_position=row["position"],
                    active_name=row["name"],alternatives=[dict(position=r["position"],
                    category=r["category"],url_sha256=sha(normalized_url(r["url"]).encode()))
                    for r in matches],identity_verified=False,automatic_replacement_allowed=False))
    from v2.final_ibo_identity_audit import collision_plan
    plan=collision_plan(raw)
    return dict(playlist_sha256=sha(raw),selected_records=len(selected),skipped=skipped,
        global_tvg_id_plan=plan,
        scope_results=scope_results,working_backup_matches=backup_matches,
        same_category_url_duplicates=same_category,cross_category_url_memberships=cross_category,
        active_scope_records=scope_results["active"]["records"],
        target_metadata_unverified_records=sum(not r["target_metadata_hint"] for r in selected),
        results=results,counts=dict(Counter(r["status"] for r in results)),
        duplicate_urls=[dict(url_sha256=r["url_sha256"],records=r["records"]) for r in results
                        if len(r["records"])>1],active_tvg_id_collisions=collisions,
        historical_global_collision_reference=dict(groups=BASELINE_GLOBAL_COLLISIONS,
            playlist_sha256=BASELINE_SHA,recomputed=False),
        archive_categories_scanned=False,turkish_archive_scanned=False,foreign_archive_scanned=False,main_archive_scanned=False,playlist_modified=False,discovery_enabled=False,
        scheduler_enabled=False,epg_enabled=False,device_verified=False,
        permanent_failure_verified=False)

def require_manual(env,state):
    expected=dict(GITHUB_REPOSITORY=REPO,GITHUB_ACTOR="Madsc55",GITHUB_TRIGGERING_ACTOR="Madsc55")
    if any(env.get(k)!=v for k,v in expected.items()):
        raise ValueError("Explicit OWNER authorization required")
    allowed = {("workflow_dispatch","refs/heads/main"),("push","refs/heads/owner/active-audit-request")}
    if env.get("V2_PRIORITY79_MAIN") == "1":
        allowed = {("push","refs/heads/main")}
    if (env.get("GITHUB_EVENT_NAME"),env.get("GITHUB_REF")) not in allowed:
        raise ValueError("Unapproved audit trigger")
    plan=state["owner_system_first_plan_20261208"]
    if any(plan.get(k) is not False for k in ("channel_search_enabled","channel_transfer_enabled",
                                            "section2_enabled","scheduler_enabled")):
        raise ValueError("Required holds must remain closed")

def audit_request(env,root=ROOT):
    mode = "READ_ONLY_ACTIVE_TV"
    if env.get("GITHUB_EVENT_NAME")=="push":
        name = "PRIORITY79_AUDIT_REQUEST.json" if env.get("V2_PRIORITY79_MAIN") == "1" else "ACTIVE_TV_AUDIT_REQUEST.json"
        path=root/"v2/tasks"/name
        if path.is_symlink() or path.stat().st_size>4096:
            raise ValueError("Invalid isolated request")
        req=json.loads(path.read_text())
        allowed = {"READ_ONLY_ACTIVE_TV"}
        if env.get("V2_PRIORITY79_MAIN") == "1":
            allowed.add("READ_ONLY_SHORT_QUALITY_RETRY")
        if set(req)!={"confirmation","playlist_sha256"} or req["confirmation"] not in allowed:
            raise ValueError("Invalid audit request")
        mode=req["confirmation"]
        value=req["playlist_sha256"]
    else:
        if env.get("V2_ACTIVE_AUDIT_CONFIRM")!="READ_ONLY_ACTIVE_TV":
            raise ValueError("Explicit audit confirmation required")
        value=env.get("V2_ACTIVE_AUDIT_SHA256")
    if not isinstance(value,str) or not re.fullmatch(r"[a-f0-9]{64}",value):
        raise ValueError("Invalid playlist SHA-256")
    return value, mode


def request_sha(env,root=ROOT):
    return audit_request(env,root)[0]

def main():
    ledger=json.loads((ROOT/"v2/tasks/state.json").read_text())
    require_manual(os.environ,ledger)
    raw=PLAYLIST.read_bytes()
    expected, mode = audit_request(os.environ)
    if sha(raw)!=expected:
        raise ValueError("Explicit current playlist SHA-256 required")
    import sys
    if sys.argv[1:]==["--validate-request"]:
        return
    if sys.argv[1:]:
        raise ValueError("Unexpected arguments")
    if ledger.get("owner_scope_20261222",{}).get("channel_testing_on_hold") is True:
        raise ValueError("OWNER setup-first hold: no live channel tests")
    if not get_local_ffmpeg():
        raise ValueError("Local FFmpeg required")
    temp=Path(os.environ["RUNNER_TEMP"]).resolve()
    if temp==ROOT or ROOT in temp.parents or not temp.is_dir():
        raise ValueError("External runner temp required")
    if mode == "READ_ONLY_SHORT_QUALITY_RETRY":
        from v2.short_sample_retry import review, targets
        report = review(targets(raw), get_local_ffmpeg())
    else:
        from functools import partial
        from faster_whisper import WhisperModel
        from v2.turkish_webvtt_evidence import configured_subtitle_classifier
        from v2.active_audit_media import observe_sample
        classifier=configured_subtitle_classifier(os.environ)
        if classifier is None:
            raise ValueError("Pinned subtitle classifier required")
        model=WhisperModel(os.environ["V2_AUDIT_WHISPER_MODEL"],device="cpu",compute_type="int8",local_files_only=True)
        report=audit_active(raw,probe=partial(scoped_probe,observe_sample=partial(observe_sample,model=model,classifier=classifier)),owner_category_review=os.environ.get("V2_PRIORITY79_MAIN")=="1")
        if os.environ.get("V2_PRIORITY79_MAIN") == "1":
            from v2.active_audit_identity import review_identities
            report["publisher_review"] = review_identities(raw, report)
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Playlist changed during audit")
    with (temp/"active-target-tv-audit.json").open("x",encoding="utf-8") as handle:
        json.dump(report,handle,ensure_ascii=False,indent=2)

if __name__=="__main__":
    main()
