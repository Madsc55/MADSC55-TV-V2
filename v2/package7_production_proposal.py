"""Manual OWNER discovery proposal. Existing production gate remains authoritative."""
import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path
from collections import Counter
from v2.package7_manual_discovery import require_owner_context
from v2.package_a_transaction import authenticated_blocks
from v2.full_autonomous_pipeline import HISTORICAL_MANIFEST_SHA256
from v2.playlist_parts_manager import ROOT, checksum, split_records, logical, category
from v2.channel_command_engine import grouped, key, record_url, record_name, parts_for, _retag_and_recount, set_label
from v2.shared_url_identity import normalized_url, url_hashes
from shared_url_safe_probe import owner_iptv_scope, SafeFetchError
from v2.shared_url_safe_probe import SafeFetchError as PackageSafeFetchError
from v2.owner_metadata_filter import target_channel, excluded_metadata, eligible_catalogue_channel, TARGET
from v2.stage1_metadata_refresh import fetch, directory_index, directory_match, confirm, image_decode, public_asset
from v2.package4_owner_metadata import clean_new_name
from v2.block3_turkic_admission import verified
from v2.owner_prefix_live import clear_hls_tree
from v2.nonforeign_fresh_full import review
from v2.yedekler_quality_review import get_quality_decoder
from v2.owner_physical_pr import PLAYLIST, PARTS, AUTH, PART, verify_payloads, preflight_proposal
from v2.production_payload_bundle import build_payloads, materialize_bundle, load_bundle

def rights_registry(env):
    raw=env.get("OWNER_APPROVED_DISCOVERY_RIGHTS_JSON","")
    if not raw or len(raw)>48000:
        raise ValueError("Reviewed distribution authorization missing")
    from v2.package3_common_engine import unique_checkpoint_keys
    rows=json.loads(raw, object_pairs_hook=unique_checkpoint_keys)
    if not isinstance(rows,list) or not rows or len(rows)>100:
        raise ValueError("Invalid reviewed rights registry")
    result={}
    for row in rows:
        digest=row["url_sha256"]
        if (not re.fullmatch(r"[a-f0-9]{64}",digest) or digest in result
                or row.get("distribution_rights_verified") is not True
                or not isinstance(row.get("authorization_reference"),str)
                or not row["authorization_reference"].strip()
                or type(row.get("expires_at")) not in (int,float)
                or not time.time()<row["expires_at"]<time.time()+366*86400
                or not public_asset(row.get("publisher_page"))):
            raise ValueError("Invalid distribution authorization")
        result[digest]=row
    return result

def historical_blocks(root,temp):
    raw=(temp/"package7-locked/manifest.json").read_bytes()
    if checksum(raw)!=HISTORICAL_MANIFEST_SHA256:
        raise ValueError("Historical exclusion digest mismatch")
    queue=json.loads(raw)["retry_queue"]
    quarantine=json.loads((root/"v2/archives/test001_quarantined_48.json").read_text())["entries"]
    if len(queue)!=685 or len(quarantine)!=48:
        raise ValueError("Historical exclusion count mismatch")
    return {r["url_sha256"] for r in queue}|set().union(*(url_hashes(r["url"]) for r in quarantine))

def append_verified(raw, rows, blocked):
    header,buckets,labels=grouped(raw)
    target=key("YEDEKLER")
    if target not in buckets:
        raise ValueError("YEDEKLER absent")
    old=list(split_records(raw)[1])
    known={normalized_url(record_url(r)) for r in old}
    additions=[]
    for row in rows:
        url=row["url"]
        if (normalized_url(url) in known or not verified(row,blocked)
                or not public_asset(row.get("logo"))
                or row.get("distribution_rights_verified") is not True):
            raise ValueError("Unverified addition")
        name=clean_new_name(row["name"])
        rec=f'#EXTINF:-1 tvg-logo="{row["logo"]}" group-title="{labels[target]}",{name}\n{url}\n'.encode()
        buckets[target].append(rec)
        additions.append(rec)
        known.add(normalized_url(url))
    if not additions:
        return None
    rebuilt,_=_retag_and_recount(buckets,labels,groups={target})
    before=[set_label(r,"") if logical(category(r))=="YEDEKLER" else r for r in old]
    after=[set_label(r,"") if logical(category(r))=="YEDEKLER" else r for r in rebuilt]
    if Counter(after)!=Counter(before)+Counter(set_label(r,"") for r in additions):
        raise ValueError("Existing records changed")
    result=header+b"".join(rebuilt)
    parts,manifest=parts_for(result,checksum(raw))
    receipt=dict(operation="add",request="OWNER_DIRECT_COMMAND: reviewed Package 7 append",base_sha256=checksum(raw),result_sha256=checksum(result),channels=[record_name(r) for r in additions])
    return result,receipt,parts,manifest

def personal_candidate_receipt(raw, backup_raw, rows, blocked):
    """Private, non-publishable selection; never substitute for append_verified."""
    from urllib.parse import urlsplit
    if blocked is None:
        raise ValueError("Authenticated exclusions required")
    known={normalized_url(record_url(r)) for blob in (raw,backup_raw) for r in split_records(blob)[1]}
    if None in known:
        raise ValueError("Incomplete URL inventory")
    selected=[]
    for row, observation, publisher, logo_proof in rows:
        url=row["url"]
        identity=normalized_url(url)
        parsed=urlsplit(url)
        logo=logo_proof.get("evidence",{}).get("logo",{})
        expected={"personal_playback_observed":True,"publication_authorized":False,
                  "distribution_rights_verified":False,"archive_eligible":False,"playlist_modified":False}
        if (observation!=expected or row.get("distribution_rights_verified") is not False
                or not target_channel(row) or excluded_metadata(row)
                or identity is None or identity in known or url_hashes(url)&blocked
                or parsed.scheme!="https" or not parsed.path.lower().endswith(".m3u8")
                or parsed.username or parsed.password or parsed.fragment
                or row.get("url_sha256")!=checksum(url.encode())
                or publisher.get("publisher_url_confirmed") is not True
                or not row.get("channel_id") or publisher.get("channel_id")!=row["channel_id"]
                or not re.fullmatch(r"[a-f0-9]{64}",publisher.get("publisher_page_sha256",""))
                or logo_proof.get("channel_id")!=row["channel_id"]
                or logo_proof.get("url_sha256")!=row["url_sha256"]
                or logo_proof.get("publisher_page_sha256")!=publisher["publisher_page_sha256"]
                or logo.get("channel_id")!=row["channel_id"]
                or logo.get("official_origin_verified") is not True or logo.get("content_verified") is not True
                or not re.fullmatch(r"[a-f0-9]{64}",logo.get("content_sha256",""))
                or not public_asset(logo.get("url"))):
            raise ValueError("Unverified personal candidate")
        known.add(identity)
        selected.append({"url":url,"url_sha256":row["url_sha256"],"channel_id":row["channel_id"],
                         "name":clean_new_name(row["name"]),"logo":logo["url"],
                         "publisher_page_sha256":publisher["publisher_page_sha256"],
                         "logo_sha256":logo["content_sha256"]})
    return {"schema":1,"mode":"PERSONAL_ONLY","base_sha256":checksum(raw),
            "backup_sha256":checksum(backup_raw),"publication_allowed":False,
            "distribution_rights_verified":False,"target":"YEDEKLER","candidates":selected}


def collect(root,env,blocked,rights, *, deleted, dedup):
    from v2.secure_archive import decrypt, _read_regular_bounded
    from v2.package3_common_engine import (MAX_CHECKPOINT_BYTES, unique_checkpoint_keys,
                                          load_independent_source_evidence, review_snapshot_candidates,
                                          independent_source_review)
    temp=Path(env["RUNNER_TEMP"])
    secret=env["V2_ARCHIVE_PASSPHRASE"]
    snapshot=json.loads(decrypt(_read_regular_bounded(temp/"common-candidate-snapshot.enc",MAX_CHECKPOINT_BYTES),secret),
                        object_pairs_hook=unique_checkpoint_keys)
    from v2.package_b_readonly_acceptance import verified_decision_blob
    _, decisions=verified_decision_blob(env)
    decisions.update({h:"REJECT" for h in historical_blocks(root,temp)})
    blocked=blocked|set(decisions)
    bindings={"schema":2,"base_sha256":checksum((root/PLAYLIST).read_bytes()),"backup_sha256":checksum((root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes()),"deleted_sha256":checksum(deleted),"dedup_sha256":checksum(dedup),"rights_sha256":checksum(json.dumps(rights,sort_keys=True).encode()),"source_config_sha256":checksum((root/"v2/config/sources.json").read_bytes()),"decision_sha256":checksum(json.dumps(decisions,sort_keys=True).encode())}
    if any(snapshot.get(k)!=v for k,v in bindings.items()):
        raise ValueError("Stale common snapshot")
    if not snapshot.get("sources") or any(r["status"]!="PARSED_NOT_PLAYBACK_VERIFIED" for r in snapshot["sources"]):
        raise ValueError("Incomplete source evidence")
    raw=(root/PLAYLIST).read_bytes()
    evidence=load_independent_source_evidence(temp/"common-independent-evidence.enc",secret)
    reviewed=review_snapshot_candidates(snapshot,rights,evidence,now=time.time())
    if not reviewed:
        return raw, []
    known={normalized_url(record_url(r)) for r in split_records(raw)[1]}
    known.update(normalized_url(record_url(r)) for r in split_records((root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes())[1])
    index=directory_index(*(json.loads(fetch("https://iptv-org.github.io/api/"+name+".json",25_000_000)) for name in ("channels","streams","logos")))
    exe=get_quality_decoder()
    if not exe:
        raise ValueError("Real decoder unavailable")
    rows=[]
    for candidate in reviewed:
        if not independent_source_review(candidate,rights,evidence,now=time.time(),source_audit=snapshot["sources"]):
            continue
        url=candidate["url"]
        digest=checksum(url.encode())
        if digest not in rights or normalized_url(url) in known or url_hashes(url)&blocked:
            continue
        channel=eligible_catalogue_channel(index,url)
        if not channel or not target_channel(channel) or excluded_metadata(channel):
            continue
        # Diaspora needs independent actual speech evidence, not source metadata.
        if channel.get("country") not in TARGET:
            continue
        match=directory_match(dict(url=url,tvg_id=""),index)
        if not match or match[1]!=rights[digest]["publisher_page"]:
            continue
        try:
            proof=confirm(dict(url=url,tvg_id="",logo="",position=0,record_sha256=digest),match,{},decode_logo=image_decode)
            logo=proof.get("evidence",{}).get("logo",{})
            if not logo.get("content_verified") or not logo.get("official_origin_verified"):
                continue
            row=dict(url=url,url_sha256=digest,name=channel["name"],provider="official_tv",origin=channel["country"],origin_review_verified=True,identity_evidence_verified=True,distribution_rights_verified=True,logo=logo["url"])
            from v2.shared_url_safe_probe import review_selected_media
            def hls_review(selected,exclusions):
                with owner_iptv_scope(selected["url"],exclusions,{selected["url"]}):
                    clear_hls_tree(selected["url"])
                    result=review(selected,exe,set())
                    clear_hls_tree(selected["url"])
                    return result
            from urllib.parse import urlsplit
            protocol="dash" if urlsplit(url).path.lower().endswith(".mpd") else "hls"
            measured=review_selected_media(row,blocked,protocol=protocol,review_hls=hls_review)
            if protocol=="dash":
                # Independent track decode is not synchronized AV acceptance.
                continue
            measured.update(row,encryption_status="CLEAR",encryption_evidence_verified=True,encryption_url_sha256=digest)
            if verified(measured,blocked) and independent_source_review(candidate,rights,evidence,now=time.time(),source_audit=snapshot["sources"]):
                rows.append(measured)
                known.add(normalized_url(url))
            if len(rows)>=3:
                break
        except (ValueError,OSError,TimeoutError,SafeFetchError,PackageSafeFetchError):
            continue
    return raw,rows

def prepare(root,env):
    require_owner_context(env,json.loads((root/"v2/tasks/state.json").read_text()))
    from v2.package8_repository_inputs import sealed_runtime_inputs
    env, a, b, decisions = sealed_runtime_inputs(root, env)
    temp=Path(env["RUNNER_TEMP"])
    blocked=authenticated_blocks(a,b,env["V2_ARCHIVE_PASSPHRASE"])|historical_blocks(root,temp)|set(decisions)
    rights=rights_registry(env)
    raw,rows=collect(root,env,blocked,rights,deleted=a,dedup=b)
    from v2.package6_setup_security import guarded_inventory_candidates
    guarded=guarded_inventory_candidates(rows,raw,(root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes(),deleted=a,dedup=b,secret=env["V2_ARCHIVE_PASSPHRASE"])
    if guarded!=rows:
        raise ValueError("Common last-mile admission mismatch")
    proposal=append_verified(raw,guarded,blocked)
    if proposal:
        result,receipt,_,_=proposal
        files=build_payloads(raw,result,receipt,expected_parts=22)
        materialize_bundle(temp/"package7-proposal",files,checksum(raw),expected_parts=22)

def publish(root,env):
    require_owner_context(env,json.loads((root/"v2/tasks/state.json").read_text()))
    out=Path(env["RUNNER_TEMP"])/"package7-proposal"
    if not out.exists():
        return
    base=env["GITHUB_SHA"]
    if not re.fullmatch(r"[a-f0-9]{40}",base) or not re.fullmatch(r"[0-9]+",env["GITHUB_RUN_ID"]):
        raise ValueError("Invalid dispatch revision")
    expected=checksum((root/PLAYLIST).read_bytes())
    payloads=load_bundle(out,expected,expected_parts=22)
    # Reauthenticate all inventories and the reviewed candidate snapshot immediately before writing.
    from v2.package8_repository_inputs import sealed_runtime_inputs
    env, a, b, decisions = sealed_runtime_inputs(root, env)
    from v2.package6_setup_security import verify_setup_inventory
    verify_setup_inventory(root,deleted=a,dedup=b,secret=env["V2_ARCHIVE_PASSPHRASE"])
    from v2.secure_archive import decrypt, _read_regular_bounded
    from v2.package3_common_engine import (MAX_CHECKPOINT_BYTES, unique_checkpoint_keys,
                                          load_independent_source_evidence, review_snapshot_candidates)
    temp=Path(env["RUNNER_TEMP"])
    snapshot=json.loads(decrypt(_read_regular_bounded(temp/"common-candidate-snapshot.enc",MAX_CHECKPOINT_BYTES),env["V2_ARCHIVE_PASSPHRASE"]),
                        object_pairs_hook=unique_checkpoint_keys)
    rights=rights_registry(env)
    decisions.update({h:"REJECT" for h in historical_blocks(root,temp)})
    bindings={"schema":2,"base_sha256":expected,"backup_sha256":checksum((root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes()),"deleted_sha256":checksum(a),"dedup_sha256":checksum(b),"rights_sha256":checksum(json.dumps(rights,sort_keys=True).encode()),"source_config_sha256":checksum((root/"v2/config/sources.json").read_bytes()),"decision_sha256":checksum(json.dumps(decisions,sort_keys=True).encode())}
    if any(snapshot.get(k)!=v for k,v in bindings.items()):
        raise ValueError("Stale publication snapshot")
    old=Counter(normalized_url(record_url(r)) for r in split_records((root/PLAYLIST).read_bytes())[1])
    new=Counter(normalized_url(record_url(r)) for r in split_records(payloads[PLAYLIST])[1])
    evidence=load_independent_source_evidence(temp/"common-independent-evidence.enc",env["V2_ARCHIVE_PASSPHRASE"])
    reviewed=review_snapshot_candidates(snapshot,rights,evidence,now=time.time())
    eligible={normalized_url(r["url"]) for r in reviewed if checksum(r["url"].encode()) in rights and not url_hashes(r["url"]) & (authenticated_blocks(a,b,env["V2_ARCHIVE_PASSPHRASE"])|set(decisions))}
    backup={normalized_url(record_url(r)) for r in split_records((root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes())[1]}
    if old-new or any(n!=1 or u in old or u in backup or u not in eligible for u,n in (new-old).items()):
        raise ValueError("Unauthorized publication delta")
    preflight_proposal(base,expected,payloads,repo_root=root)
    def cmd(*args):
        return subprocess.check_output(args,cwd=root,stderr=subprocess.PIPE,timeout=120).decode().strip()
    if cmd("git","rev-parse","HEAD")!=base or cmd("git","ls-remote","origin","refs/heads/main").split()[0]!=base:
        raise ValueError("Main advanced")
    for p in (root/PARTS).glob("*.m3u"):
        if p.relative_to(root).as_posix() not in payloads:
            p.unlink()
    for path,data in payloads.items():
        (root/path).write_bytes(data)
    cmd("git","add","--",PLAYLIST,AUTH,PARTS)
    cmd("git","-c","user.name=github-actions[bot]","-c","user.email=41898282+github-actions[bot]@users.noreply.github.com","commit","-m","Owner verified worldwide discovery proposal")
    branch="bot/owner-discovery-"+env["GITHUB_RUN_ID"]
    cmd("gh","auth","setup-git")
    cmd("git","push","origin","HEAD:refs/heads/"+branch)
    cmd("gh","pr","create","--repo","Madsc55/MADSC55-TV-V2","--base","main","--head",branch,"--title","Owner verified worldwide discovery proposal","--body","Manual OWNER proposal; both required CI checks must pass. No automatic merge.")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--publish",action="store_true")
    args=p.parse_args()
    try:
        (publish if args.publish else prepare)(ROOT,os.environ)
    except Exception:
        raise SystemExit("Package 7 production proposal stopped by preflight") from None
