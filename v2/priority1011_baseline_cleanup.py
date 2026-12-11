"""Owner-authorized baseline cleanup staging, from two existing audit artifacts.
No network probes, canonical writes, publication, EPG, MPTS or scheduler changes.
"""
import base64
import hashlib
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
from v2.active_target_tv_audit import ACTIVE, BACKUP, select
from v2.playlist_parts_manager import ROOT, PLAYLIST, checksum, split_records, category, verified_parts, PARTS
from v2.channel_command_engine import key, record_url, record_name, grouped, _retag_and_recount, parts_for
from v2.shared_url_identity import normalized_url
from v2.mpts_program_evidence import record_program
from v2.secure_archive import encrypt, decrypt, atomic_write
from v2.dedup_archive import SCHEMA
from v2.block2_archive_proposal import exclusion_index
from v2.block2_dedup_transaction import dead_exclusions

BASELINE = "d306fec4e7d9ea2740f61390c49ab7e62b4ce0501208981f7943de1f100346f4"
PRIOR = "e838c6f954d55aaf297d3efbbbdce86752f0a6ff84e407cee67281d4d1863d2e"
LATEST = "f93efef636866f57f13f2cd832e69714ddea5205181a07a0090cd3526d951f23"
SCOPE = ACTIVE | {BACKUP}
REQUEST = {"confirmation":"STAGE_OWNER_BASELINE_CLEANUP", "baseline_sha256":BASELINE,
           "prior_run":48886744473, "latest_run":48895172838}

def good(row):
    a = row.get("attempts", [])
    return len(a)==2 and all(x.get("video") is True and x.get("audio") is True
                            and x.get("multiprogram") is False for x in a)

def failed(row):
    a = row.get("attempts", [])
    return len(a)==2 and all(x.get("video") is False and x.get("audio") is False
                            and x.get("multiprogram") is False for x in a)

def turkish(row):
    return any(x.get("media_observation",{}).get("sample",{}).get("speech",{}).get("turkish_speech_observed") is True
               for x in row.get("attempts",[]))

def bind(raw, report):
    if report.get("playlist_sha256") != checksum(raw) or report.get("playlist_modified") is not False:
        raise ValueError("Stale audit evidence")
    eligible,_ = select(raw, owner_category_review=True)
    by_pos = {r["position"]:r for r in eligible}
    out = {}
    for result in report["results"]:
        for ev in result["records"]:
            p=ev["position"]
            r=by_pos.get(p)
            if p in out or not r or any(ev.get(k)!=r.get(k) for k in ("category","name","record_sha256","target_metadata_hint","program_number")):
                raise ValueError("Audit occurrence mismatch")
            if result["url_sha256"]!=checksum(normalized_url(r["url"]).encode()):
                raise ValueError("Audit URL mismatch")
            out[p]=(r,result)
    if set(out)!=set(by_pos) or len(out)!=report.get("selected_records"):
        raise ValueError("Incomplete audit inventory")
    return out

def candidate(raw, previous, latest):
    header, blocks=split_records(raw)
    old, current=bind(raw,previous),bind(raw,latest)
    # A shared URL with a protected occurrence or any program selector is
    # never edited, even if some of its other occurrences are in scope.
    protected=set()
    for p,b in enumerate(blocks,1):
        try:
            u=normalized_url(record_url(b))
            if p not in current or record_program(b) is not None:
                protected.add(u)
        except (ValueError,UnicodeError):
            try:
                protected.add(normalized_url(record_url(b)))
            except (ValueError,UnicodeError):
                pass
    groups=defaultdict(list)
    for p,(r,x) in current.items():
        if (r["target_metadata_hint"] and r["program_number"] is None
            and normalized_url(r["url"]) not in protected and good(x) and turkish(x)):
            # Use literal URL AND exact display name AND identical directives.
            # Do not collapse different URLs/resolutions or different headers.
            b=blocks[p-1]
            directives=tuple(line for line in b.splitlines()[1:] if line.startswith(b"#"))
            groups[(record_name(b),record_url(b),directives)].append(p)
    duplicates={}
    for positions in groups.values():
        if len(positions)>1:
            keep=min(positions,key=lambda p:(current[p][0]["category"]==BACKUP,p))
            duplicates.update({p:keep for p in positions if p!=keep})
    deleted=set()
    for p,(r,x) in current.items():
        if (r["category"] in ACTIVE and r["target_metadata_hint"] and r["program_number"] is None
            and normalized_url(r["url"]) not in protected and failed(x) and failed(old[p][1])):
            deleted.add(p)
    # A category must never disappear during this cleanup.
    counts=Counter(key(category(b)) for b in blocks)
    for group in SCOPE:
        removals=sorted(p for p in set(duplicates)|deleted if current[p][0]["category"]==group)
        if len(removals)>=counts[group]>0:
            retain=removals[0]
            duplicates.pop(retain,None)
            deleted.discard(retain)
    removed=set(duplicates)|deleted
    touched={current[p][0]["category"] for p in removed}
    remaining=[b for p,b in enumerate(blocks,1) if p not in removed]
    interim=header+b"".join(remaining)
    _,buckets,labels=grouped(interim)
    rebuilt,_=_retag_and_recount(buckets,labels,groups=touched)
    proposed=header+b"".join(rebuilt)
    if [b for b in blocks if key(category(b)) not in SCOPE]!=[b for b in rebuilt if key(category(b)) not in SCOPE]:
        raise ValueError("Protected category changed")
    if Counter(map(record_url,remaining))!=Counter(map(record_url,rebuilt)):
        raise ValueError("Record conservation failure")
    if split_records(proposed)!=(header,rebuilt):
        raise ValueError("Invalid candidate record boundaries")
    parts,manifest=parts_for(proposed,checksum(raw))
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=proposed:
        raise ValueError("Parts reconstruction mismatch")
    # Identity matches in the report are explicitly unverified; never promote.
    pending=latest.get("working_backup_matches",[])
    active_working=sum(r["category"] in ACTIVE and good(x) for r,x in current.values())
    active_working_after=active_working-sum(current[p][0]["category"] in ACTIVE for p in duplicates)
    receipt={"status":"CANDIDATE_COMPUTED_NOT_PUBLISHED","baseline_sha256":checksum(raw),
             "candidate_sha256":checksum(proposed),"records_before":len(blocks),"records_after":len(rebuilt),
             "duplicate_records_candidate":len(duplicates),"failed_active_records_candidate":len(deleted),
             "repair_candidates_pending_identity":len(pending),"repaired_records":0,
             "active_working_before":active_working,"active_working_candidate":active_working_after,
             "active_working_is_record_count_not_unique_broadcaster_count":True,
             "permanent_failure_verified":False,"publication_authorized":False,
             "canonical_playlist_modified":False,"new_live_scan":False}
    return proposed,parts,manifest,duplicates,deleted,receipt

def archived(raw, duplicates, deleted, secret, previous_deleted=None, previous_dedup=None):
    if not secret:
        raise ValueError("Existing runner archive passphrase required")
    if bool(previous_deleted)!=bool(previous_dedup):
        raise ValueError("Incomplete prior archive pair")
    if previous_deleted:
        exclusion_index(previous_deleted,secret,all_records=True)
        dead_exclusions(previous_dedup,secret,all_records=True)
    # If there is no prior pair available, initialize a separate baseline epoch.
    # This never overwrites or claims to recover older private archive history.
    d=json.loads(decrypt(previous_deleted,secret)) if previous_deleted else {"schema":1,"entries":{}}
    u=json.loads(decrypt(previous_dedup,secret)) if previous_dedup else {"schema":SCHEMA,"entries":{}}
    _,blocks=split_records(raw)
    def entry(p,reason):
        b=blocks[p-1]
        return {"record_b64":base64.b64encode(b).decode(),"record_sha256":checksum(b),
                "url_sha256":checksum(record_url(b).encode()),"category":category(b),
                "name":record_name(b),"position":p,"source_playlist_sha256":checksum(raw),
                "reason":reason}
    for p in sorted(deleted):
        k=checksum(raw)+":"+str(p)
        if k in d["entries"]:
            raise ValueError("Archive occurrence already exists")
        d["entries"][k]={**entry(p,"OWNER_DELETED"),"reason_detail":"OWNER_SAMPLE_BASELINE_CLEANUP_NOT_PERMANENT_DEATH"}
    for p,keep in sorted(duplicates.items()):
        k=checksum(raw)+":"+str(p)
        if k in u["entries"]:
            raise ValueError("Dedup occurrence already exists")
        u["entries"][k]={**entry(p,"EXACT_URL_COPY"),"keep_position":keep}
    out=[]
    for doc in (d,u):
        plain=json.dumps(doc,ensure_ascii=False,sort_keys=True).encode()
        cipher=encrypt(plain,secret)
        if decrypt(cipher,secret)!=plain:
            raise ValueError("Archive restore mismatch")
        out.append(cipher)
    exclusion_index(out[0],secret,all_records=True)
    dead_exclusions(out[1],secret,all_records=True)
    return out

def main():
    env=os.environ
    if (env.get("GITHUB_REPOSITORY"),env.get("GITHUB_ACTOR"),env.get("GITHUB_TRIGGERING_ACTOR"),
        env.get("GITHUB_EVENT_NAME"),env.get("GITHUB_REF"))!=(
        "Madsc55/MADSC55-TV-V2","Madsc55","Madsc55","push","refs/heads/dev/priority1011-baseline-cleanup"):
        raise ValueError("Owner staging scope only")
    state=json.loads((ROOT/"v2/tasks/state.json").read_text())["owner_system_first_plan_20261208"]
    if any(state.get(k) is not False for k in ("channel_search_enabled","channel_transfer_enabled","section2_enabled","scheduler_enabled","repair_publication_enabled")):
        raise ValueError("Production holds must remain closed")
    request_path=ROOT/"v2/tasks/PRIORITY1011_CLEANUP_REQUEST.json"
    if request_path.is_symlink() or json.loads(request_path.read_text())!=REQUEST:
        raise ValueError("Invalid exact staging request")
    raw=PLAYLIST.read_bytes()
    if checksum(raw)!=BASELINE or verified_parts(PARTS)[0]!=raw:
        raise ValueError("Baseline or canonical parts changed")
    temp=Path(env["RUNNER_TEMP"]).resolve()
    if not temp.is_dir() or ROOT==temp or ROOT in temp.parents:
        raise ValueError("External staging directory required")
    a=(temp/"priority1011-prior"/"active-target-tv-audit.json").read_bytes()
    b=(temp/"priority1011-latest"/"active-target-tv-audit.json").read_bytes()
    if checksum(a)!=PRIOR or checksum(b)!=LATEST:
        raise ValueError("Pinned audit JSON digest mismatch")
    proposed,parts,manifest,duplicates,deleted,receipt=candidate(raw,json.loads(a),json.loads(b))
    receipt.update(archive_restore_verified=False,archive_durable_storage_verified=False)
    secret=env.get("V2_ARCHIVE_PASSPHRASE","")
    previous=[env.get(k,"") for k in ("DELETED_BROKEN_ARCHIVE_B64","DEDUP_ARCHIVE_B64")]
    output=temp/"priority1011-output"
    output.mkdir(mode=0o700)
    if not secret:
        receipt["status"]="BLOCKED_MISSING_EXISTING_ARCHIVE_PASSPHRASE"
    elif bool(previous[0])!=bool(previous[1]):
        receipt["status"]="BLOCKED_INCOMPLETE_EXISTING_ARCHIVE_PAIR"
    else:
        previous=[base64.b64decode(x,validate=True) if x else None for x in previous]
        deleted_cipher,dedup_cipher=archived(raw,duplicates,deleted,secret,*previous)
        # Keep candidate and exact rollback data encrypted in external staging.
        package=json.dumps({"baseline_b64":base64.b64encode(raw).decode(),
          "candidate_b64":base64.b64encode(proposed).decode(),"manifest":manifest,
          "parts_b64":{k:base64.b64encode(v).decode() for k,v in parts.items()}},
          ensure_ascii=False,sort_keys=True).encode()
        staged=encrypt(package,secret)
        if decrypt(staged,secret)!=package:
            raise ValueError("Candidate roundtrip mismatch")
        for name,value in (("deleted_archive.enc",deleted_cipher),("dedup_archive.enc",dedup_cipher),("candidate.enc",staged)):
            atomic_write(output/name,value)
            if (output/name).read_bytes()!=value:
                raise ValueError("Staged archive write mismatch")
        receipt.update(status="ENCRYPTED_STAGING_VERIFIED_NOT_PUBLISHED",archive_restore_verified=True,
            prior_archive_pair_preserved=bool(previous[0]),separate_baseline_epoch=not bool(previous[0]),
            deleted_archive_sha256=checksum(deleted_cipher),dedup_archive_sha256=checksum(dedup_cipher),
            candidate_archive_sha256=checksum(staged))
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed")
    atomic_write(output/"receipt.json",json.dumps(receipt,sort_keys=True,indent=2).encode())

if __name__=="__main__":
    main()
