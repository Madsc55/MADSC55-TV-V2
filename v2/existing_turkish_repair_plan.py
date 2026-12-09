"""Read-only existing TV audit; category membership is scope, not identity proof."""
import json
import os
import re
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from v2.active_target_tv_audit import ACTIVE, BACKUP, require_manual, scoped_probe, get_local_ffmpeg
from v2.playlist_parts_manager import ROOT, PLAYLIST, checksum, split_records, category
from v2.channel_command_engine import key, record_url
from v2.ibo_import_visibility_audit import record_fields, load_observation
from v2.discover import entries, excluded_claim
from v2.owner_metadata_filter import excluded_record
from v2.shared_url_identity import normalized_url
from v2.mpts_program_evidence import record_program
from v2.package4_owner_metadata import clean_new_name

REQUEST = "v2/tasks/EXISTING_TURKISH_REPAIR_REQUEST.json"
OPERATIONS = ("video", "audio", "name", "logo")
DECODE_STATUSES = {"VIDEO_AND_AUDIO_DECODED", "VIDEO_ONLY_DECODED",
                   "AUDIO_ONLY_DECODED", "NO_DECODED_FRAME_IN_SAMPLE"}
SCOPE = ACTIVE | {BACKUP}
RETRY_STATUSES = {"UNVERIFIED", "INTERMITTENT"}
PRIOR_SHA = "28418bb8084b62175b7861f0990d3f4a51a4de70706bfb03234b284279241a12"

def normalized_name(value):
    value = unicodedata.normalize("NFKC", value).casefold().replace("ı","i").replace("\u0307","")
    # Strip only explicit terminal quality labels, never channel numbers or service names.
    value = re.sub(r"(?:[\s()\[\]_-]+(?:[0-9]{3,4}p|uhd|qhd|fhd|hd|sd|4k)[)\]]*)+$", "", value.strip())
    return " ".join(re.sub(r"[^\w]+"," ",value).split())

def prior_index(prior, selected, digest):
    if prior.get("playlist_sha256") != digest or not isinstance(prior.get("records"),list):
        raise ValueError("Stale retry report")
    rows = prior["records"]
    index = {x["position"]:x for x in rows}
    if len(index)!=len(rows) or set(index)!={x["position"] for x in selected}:
        raise ValueError("Incomplete retry scope")
    for item in selected:
        old=index[item["position"]]
        if any(old.get(k)!=item.get(k) for k in ("category","record_sha256","url_sha256","program_number")):
            raise ValueError("Retry occurrence mismatch")
    return index


def sample(url, probe):
    result = []
    for _ in range(2):
        try:
            row = probe(url, frozenset())
            status = row.get("status", "UNVERIFIED")
            if not isinstance(status, str) or not re.fullmatch(r"[A-Z0-9_]{1,80}", status):
                status = "UNVERIFIED"
            programs = []
            for p in row.get("program_observations", []):
                if type(p.get("program_number")) is int and 1 <= p["program_number"] <= 65535:
                    programs.append(dict(program_number=p["program_number"],
                        video=p.get("decoded_video") is True, audio=p.get("decoded_audio") is True))
            count = row.get("mpegts_program_count")
            result.append(dict(status=status, video=row.get("decoded_video") is True,
                audio=row.get("decoded_audio") is True, programs=programs[:16],
                multiprogram=(status=="MULTIPROGRAM_REQUIRES_SELECTION" or
                              type(count) is int and count>1),
                program_coverage_complete=row.get("program_coverage_complete") is True))
        except Exception:
            result.append(dict(status="PROBE_ERROR",video=False,audio=False,programs=[],multiprogram=False))
    return result

def occurrence_av(samples, selector):
    # Never attribute another program's decoded frames to an occurrence.
    if selector is not None or any(x["multiprogram"] for x in samples):
        if selector is None:
            return dict(video="PROGRAM_UNVERIFIED", audio="PROGRAM_UNVERIFIED"), "PROGRAM_UNVERIFIED"
        observed = []
        for x in samples:
            matches = [p for p in x["programs"] if p["program_number"] == selector]
            observed.append(matches[0] if len(matches)==1 else None)
    else:
        observed = [x if x["status"] in DECODE_STATUSES else None for x in samples]
    checks = {}
    for kind in ("video","audio"):
        values = [x[kind] for x in observed if x is not None]
        checks[kind] = ("UNVERIFIED" if len(values)!=2 else "OBSERVED_OK" if all(values)
                        else "INTERMITTENT" if any(values) else "REVIEW_NEEDED")
    good = sum(x is not None and x["video"] and x["audio"] for x in observed)
    status = ("WORKING_SAMPLE" if good==2 else "INTERMITTENT" if good==1 else
              "NOT_WORKING_IN_SAMPLES" if all(x is not None for x in observed) else "UNVERIFIED")
    return checks,status

def report(raw, state, env, review=None, *, archives=None, probe=None, prior=None):
    require_manual(env, state)
    plan = state["owner_system_first_plan_20261208"]
    if plan.get("existing_turkish_repair_enabled") is not True or plan.get("repair_publication_enabled") is not False:
        raise ValueError("Repair intent gate closed")
    digest = checksum(raw)
    if review is not None and (not isinstance(review, dict) or review.get("playlist_sha256") != digest
                               or not isinstance(review.get("records"), list)):
        raise ValueError("Stale or malformed reviewed evidence")
    records = split_records(raw)[1]
    selected, skipped, scope_counts = [], Counter(), Counter()
    by_url = defaultdict(list)
    for pos, record in enumerate(records, 1):
        try:
            group = key(category(record))
        except (ValueError, UnicodeError):
            skipped["INVALID_CATEGORY"] += 1
            continue
        if group not in SCOPE:
            skipped["OUTSIDE_SCOPE"] += 1
            continue
        scope_counts["backups" if group==BACKUP else "active"] += 1
        item = dict(position=pos,category=group,record_sha256=checksum(record),
                    checks=dict.fromkeys(OPERATIONS,"UNVERIFIED"),intent_authorized=False,
                    broadcaster_identity_verified=False,automatic_removal_allowed=False,
                    sample_status="UNVERIFIED")
        selected.append(item)
        try:
            attrs, name, findings = record_fields(record)
            display = name.decode("utf-8").strip()
            item["name"] = display
            try:
                item["checks"]["name"] = "FORMAT_OK" if clean_new_name(display)==display else "FORMAT_REVIEW"
            except ValueError:
                item["checks"]["name"] = "FORMAT_REVIEW"
            item["checks"]["logo"] = ("MISSING_LOGO_REVIEW" if not any(v.strip() for v in attrs.get(b"tvg-logo",[]))
                else "LOGO_PRESENT_UNVERIFIED")
            url = record_url(record)
            parsed = list(entries(record.decode("utf-8")))
            if findings or len(parsed)!=1 or parsed[0]["url"]!=url or not normalized_url(url):
                raise ValueError("Invalid record")
            row=parsed[0]
            if excluded_record(record) or excluded_claim(row):
                item["sample_status"]="PROTECTED_METADATA"
                continue
            # Explicit conflicting foreign origin remains report-only, not probed.
            if row.get("country") and row["country"].upper()!="TR":
                item["sample_status"]="NON_TR_METADATA"
                continue
            selector = row.get("program_number")
            if selector != record_program(record):
                raise ValueError("Ambiguous program selector")
            item.update(program_number=selector,url_sha256=checksum(normalized_url(url).encode()),
                        origin_metadata=row.get("country","UNVERIFIED"),
                        tvg_id_sha256=checksum(row["tvg_id"].strip().casefold().encode()) if row["tvg_id"].strip() else None)
            by_url[url].append(item)
        except (ValueError, UnicodeError, KeyError, TypeError):
            item["sample_status"]="INVALID_RECORD"
    old = prior_index(prior, selected, digest) if prior is not None else None
    targets = {p for p,x in old.items() if x["sample_status"] in RETRY_STATUSES} if old is not None else None
    if old is not None:
        for item in selected:
            previous=old[item["position"]]
            item["sample_status"]=previous["sample_status"]
            item["checks"].update({k:previous["checks"][k] for k in ("video","audio")})
            item["attempts"]=previous.get("attempts",[])
            item["evidence_source"]="PRIOR_RUN_48378711733"
    def inspect(pair):
        url,items=pair
        chosen = targets is None or any(x["position"] in targets for x in items)
        samples=sample(url,probe) if probe is not None and chosen else []
        return items,samples
    with ThreadPoolExecutor(max_workers=8) as pool:
        for items,samples in pool.map(inspect,sorted(by_url.items())):
            for item in items:
                item["shared_url_in_scope"]=len(items)>1
                if samples and (targets is None or item["position"] in targets):
                    item["attempts"]=samples
                    item["evidence_source"]="CURRENT_RETRY" if old is not None else "CURRENT_RUN"
                    av,status=occurrence_av(samples,item["program_number"])
                    item["checks"].update(av)
                    item["sample_status"]=status
    # Exact name, URL, group, and selector only. Shared URLs alone are not duplicates.
    repeats=defaultdict(list)
    identities=defaultdict(list)
    for url,items in by_url.items():
        for item in items:
            repeats[(item["category"],url,item["name"],item["program_number"])].append(item["position"])
            name_key=normalized_name(item["name"])
            if name_key:
                identities[name_key].append(item)
    duplicates=[dict(category=k[0],url_sha256=checksum(k[1].encode()),name=k[2],
                     program_number=k[3],positions=v,automatic_removal_allowed=False)
                for k,v in repeats.items() if len(v)>1]
    matches=[]
    for items in identities.values():
        for active in items:
            if active["category"] not in ACTIVE or active["sample_status"] not in {"NOT_WORKING_IN_SAMPLES","INTERMITTENT"}:
                continue
            alternatives=[b["position"] for b in items if b["category"]==BACKUP and
                b["sample_status"]=="WORKING_SAMPLE" and all(b["checks"][k]=="OBSERVED_OK" for k in ("video","audio")) and b["url_sha256"]!=active["url_sha256"]]
            if alternatives:
                matches.append(dict(active_position=active["position"],backup_positions=alternatives,
                                    identity_verified=False,automatic_replacement_allowed=False))
    return dict(playlist_sha256=digest, records=selected, skipped=dict(skipped),scope_counts=dict(scope_counts),
                counts={kind:dict(Counter(row["checks"][kind] for row in selected)) for kind in OPERATIONS},
                sample_counts=dict(Counter(row["sample_status"] for row in selected)),
                same_category_exact_duplicates=duplicates,working_backup_matches=matches,
                unique_urls=len(by_url),retry_target_records=len(targets) if targets is not None else None,
                retry_attempted_records=sum(x.get("evidence_source")=="CURRENT_RETRY" for x in selected),
                retry_unique_urls=sum(any(x["position"] in targets for x in items) for items in by_url.values()) if targets is not None else None,
                prior_run_id=48378711733 if old is not None else None,authorized_records=0,
                playlist_modified=False, archives_modified=False, live_repair_started=False,
                discovery_enabled=False, scheduler_enabled=False, publication_authorized=False,
                network_used=probe is not None and bool(by_url))

def main():
    env = os.environ
    state = load_observation((ROOT/"v2/tasks/state.json").read_text())
    require_manual(env,state)
    path = ROOT/REQUEST
    if path.is_symlink() or path.stat().st_size > 4096:
        raise ValueError("Invalid request")
    request = load_observation(path.read_text())
    raw = PLAYLIST.read_bytes()
    if request != {"confirmation":"READ_ONLY_TURKISH_REPAIR_PLAN","playlist_sha256":checksum(raw)}:
        raise ValueError("Exact current playlist request required")
    if not get_local_ffmpeg():
        raise ValueError("Local FFmpeg required")
    temp = Path(env["RUNNER_TEMP"]).resolve()
    if temp == ROOT or ROOT in temp.parents or not temp.is_dir():
        raise ValueError("External runner temp required")
    prior_path=temp/"prior-repair"/"existing-turkish-repair-plan.json"
    prior_bytes=prior_path.read_bytes()
    if checksum(prior_bytes)!=PRIOR_SHA:
        raise ValueError("Pinned prior report mismatch")
    prior=json.loads(prior_bytes)
    if Counter(x["sample_status"] for x in prior["records"]) != {"UNVERIFIED":1171,"INTERMITTENT":38,"WORKING_SAMPLE":896,"NOT_WORKING_IN_SAMPLES":10,"PROTECTED_METADATA":1}:
        raise ValueError("Unexpected baseline counts")
    from v2.repair_retry_probe import retry_probe
    result = report(raw,state,env,probe=retry_probe,prior=prior)
    if PLAYLIST.read_bytes() != raw:
        raise ValueError("Playlist changed")
    with (temp/"existing-turkish-repair-plan.json").open("x",encoding="utf-8") as handle:
        json.dump(result,handle,ensure_ascii=False,indent=2)

if __name__ == "__main__":
    main()
