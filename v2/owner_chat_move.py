"""Bounded authenticated OWNER transfers; no discovery, URL changes or archive release."""
import json
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler

from v2.channel_command_engine import (RENAME_ACTIVE_GROUPS, bind_git_blob_revision,
    grouped, key, lookup_category, operate, record_name, record_url, set_label)
from v2.owner_exact_quarantine_release import PLAY, PARTS, AUTH, move_payloads
from v2.owner_metadata_filter import excluded_record
from v2.playlist_parts_manager import checksum, category, split_records
from v2.setup_scope_guard import _unique
from v2.shared_url_identity import url_hashes, normalized_url

REPO="Madsc55/MADSC55-TV-V2"
ISSUE_URL=f"https://api.github.com/repos/{REPO}/issues/1428"
POLICY="owner_authenticated_existing_move_v1"
BLOCK685="v2/reports/issue497-historical-exclusion-manifest.json"
BLOCK48="v2/archives/test001_quarantined_48.json"
SHA=re.compile(r"[0-9a-f]{40}\Z")
DIGEST=re.compile(r"[0-9a-f]{64}\Z")
QUARANTINE=key("ÇALIŞMAYANLAR")
SAFE_ACTIVE=RENAME_ACTIVE_GROUPS-{key("MÜZİK")}

def policy_enabled(state):
    return state.get(POLICY)=={"enabled":True,"operation":"move","maximum_records":10,
                               "protected_groups_unchanged":True,"explicit_owner_comment":True}

def parse_comment(comment, expected_id):
    if (type(expected_id) is not int or expected_id<1 or comment.get("id")!=expected_id
            or comment.get("issue_url")!=ISSUE_URL
            or comment.get("user",{}).get("login")!="Madsc55"
            or comment.get("author_association")!="OWNER"
            or not comment.get("created_at") or comment.get("created_at")!=comment.get("updated_at")):
        raise ValueError("Unverified or edited OWNER comment")
    body=comment.get("body")
    if not isinstance(body,str) or len(body)>8192 or not body.startswith("/owner-propose "):
        raise ValueError("Invalid OWNER command body")
    request=json.loads(body[len("/owner-propose "):],object_pairs_hook=_unique)
    if not isinstance(request,dict) or set(request)!={"owner_move","expected_main_sha","records"}:
        raise ValueError("Not an exact reusable OWNER move")
    return request

def get_comment(comment_id):
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):
            raise ValueError("Unexpected GitHub API redirect")
    if type(comment_id) is not int or comment_id<1:
        raise ValueError("Invalid GitHub comment ID")
    headers={"Accept":"application/vnd.github+json","User-Agent":"MADSC55-owner-move-verification"}
    req=Request(f"https://api.github.com/repos/{REPO}/issues/comments/{comment_id}",headers=headers)
    with build_opener(NoRedirect()).open(req,timeout=10) as response:
        data=response.read(32769)
        if len(data)>32768:
            raise ValueError("Oversized OWNER comment")
    return json.loads(data,object_pairs_hook=_unique)

def blocked_urls(root,raw):
    data=(root/BLOCK685).read_bytes()
    if checksum(data)!="b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc":
        raise ValueError("Historical block inventory changed")
    rows=json.loads(data,object_pairs_hook=_unique)["retry_queue"]
    old=json.loads((root/BLOCK48).read_bytes(),object_pairs_hook=_unique)["entries"]
    if len(rows)!=685 or len(old)!=48:
        raise ValueError("Historical block inventory incomplete")
    hashes={r["url_sha256"] for r in rows}
    for row in old:
        hashes.update(url_hashes(row["url"]))
    buckets=grouped(raw)[1]
    backup=buckets[key("YEDEKLER")]
    if len(backup)!=1224:
        raise ValueError("Foreign-tail inventory changed")
    for row in backup[-41:]:
        hashes.update(url_hashes(record_url(row)))
    return hashes

def same_network_scope(old,new):
    """A transfer must not introduce new daily probe targets or remove exclusions."""
    from v2.step7_existing_health import scope_selection,policy
    from v2.stream_health_job import daily_music_only_addresses
    def selected(raw):
        counts=Counter(policy.category_key(category(r)) for r in split_records(raw)[1])
        active=sum(counts[k] for k in policy.ACTIVE|policy.FAVORITES if k!="YEDEKLER")
        quarantine=counts[policy.QUARANTINE]
        if active+quarantine!=515:
            raise ValueError("Daily scope total changed")
        _,rows,skips=scope_selection(raw,expected_sha=checksum(raw),
                                     active_count=active,quarantine_count=quarantine)
        return (Counter((r["url_sha256"],r["channel"]) for r in rows),
                skips,daily_music_only_addresses(rows))
    if selected(old)!=selected(new):
        raise ValueError("OWNER move would change approved daily network scope")

def bind_request(root,raw,request,base,state):
    if not policy_enabled(state) or request["expected_main_sha"]!=base or not SHA.fullmatch(base):
        raise ValueError("Reusable move policy or exact MAIN revision not accepted")
    command=request["owner_move"]
    required={"action","source","target","channels","expected_git_blob_sha","expected_sha256","request"}
    if (not isinstance(command,dict) or set(command)!=required or command["action"]!="move"
            or not isinstance(command["request"],str)
            or not command["request"].startswith("OWNER_DIRECT_COMMAND:")
            or not command["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()
            or not isinstance(command["expected_git_blob_sha"],str) or not SHA.fullmatch(command["expected_git_blob_sha"])
            or not isinstance(command["expected_sha256"],str) or not DIGEST.fullmatch(command["expected_sha256"])):
        raise ValueError("Only explicit bounded move supported")
    bound=bind_git_blob_revision(raw,dict(command,owner_override=True))
    header,buckets,_=grouped(raw)
    source=lookup_category(command["source"],buckets)
    target=lookup_category(command["target"],buckets)
    if source not in SAFE_ACTIVE or target not in SAFE_ACTIVE|{QUARANTINE} or source==target:
        raise ValueError("Protected or unsupported move category")
    records=request["records"]
    if not isinstance(records,list) or not 1<=len(records)<=10:
        raise ValueError("Expected 1–10 exact occurrences")
    positions=[]
    selected=[]
    blocked=blocked_urls(Path(root),raw)
    for entry in records:
        if (not isinstance(entry,dict) or set(entry)!={"position","name","record_sha256"}
                or type(entry["position"]) is not int or not 1<=entry["position"]<=len(buckets[source])):
            raise ValueError("Invalid occurrence")
        position=entry["position"]
        record=buckets[source][position-1]
        hashes=url_hashes(record_url(record))
        if (position in positions or entry["name"]!=record_name(record)
                or entry["record_sha256"]!=checksum(record) or not hashes or hashes&blocked
                or excluded_record(record)):
            raise ValueError("Occurrence or protected identity mismatch")
        positions.append(position)
        selected.append(record)
    if command["channels"]!=[{"position":p} for p in positions] or len(positions)==len(buckets[source]):
        raise ValueError("Selector mismatch or empty source")
    result,_,report=operate(raw,bound)
    new_header,after,_=grouped(result)
    if header!=new_header or list(after)!=list(buckets) or report["before_total"]!=report["after_total"]:
        raise ValueError("Unexpected move result")
    for group,rows in buckets.items():
        expected=rows
        if group==source:
            expected=[set_label(r,category(after[source][0])) for i,r in enumerate(rows,1) if i not in positions]
        elif group==target:
            expected=[set_label(r,category(after[target][0])) for r in rows+selected]
        if after[group]!=expected:
            raise ValueError("Unrelated record changed")
    same_network_scope(raw,result)
    return bound,result,report

def candidate_payloads(root,request,base,state):
    root=Path(root)
    raw=(root/PLAY).read_bytes()
    bound,result,report=bind_request(root,raw,request,base,state)
    all_payloads=move_payloads(root,raw,bound,result,report)
    changed={p:b for p,b in all_payloads.items() if (root/p).read_bytes()!=b}
    if (not {PLAY,AUTH,f"{PARTS}/manifest.json"}.issubset(changed)
            or not 4<=len(changed)<=5):
        raise ValueError("Unexpected OWNER move payload inventory")
    return bound,changed

def git_bytes(root,revision,path):
    return subprocess.check_output(["git","show",f"{revision}:{path}"],cwd=root,timeout=20)

def expected_from_base(root,base,branch,*,fetch=get_comment):
    if not SHA.fullmatch(base) or not re.fullmatch(r"owner/ibo-chat-[1-9][0-9]*",branch):
        raise ValueError("Invalid trusted base or branch")
    comment_id=int(branch.rsplit("-",1)[1])
    request=parse_comment(fetch(comment_id),comment_id)
    with tempfile.TemporaryDirectory(prefix="owner-move-base-") as tmp:
        work=Path(tmp)
        paths=[PLAY,AUTH,BLOCK685,BLOCK48,"v2/tasks/state.json",f"{PARTS}/manifest.json"]
        manifest=json.loads(git_bytes(root,base,f"{PARTS}/manifest.json"),object_pairs_hook=_unique)
        names=[e["file"] for e in manifest["entries"]]
        if len(names)!=22 or len(set(names))!=22 or any(not re.fullmatch(r"[0-9]{4}\.m3u",n) for n in names):
            raise ValueError("Invalid trusted part inventory")
        paths.extend(f"{PARTS}/{n}" for n in names)
        for p in paths:
            f=work/p
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(git_bytes(root,base,p))
        state=json.loads((work/"v2/tasks/state.json").read_bytes(),object_pairs_hook=_unique)
        return candidate_payloads(work,request,base,state)[1]

def verify_candidate(root,changed,event,*,fetch=get_comment):
    try:
        pr=event["pull_request"]
        base=pr["base"]["sha"]
        if subprocess.check_output(["git","rev-parse","origin/main"],cwd=root,text=True,timeout=10).strip()!=base:
            return False
        expected=expected_from_base(root,base,pr["head"]["ref"],fetch=fetch)
        if set(changed)!=set(expected):
            return False
        for p,data in expected.items():
            f=Path(root)/p
            if any(x.is_symlink() for x in (f,*f.parents)) or f.read_bytes()!=data:
                return False
        return True
    except (OSError,ValueError,KeyError,TypeError,AttributeError,subprocess.SubprocessError):
        return False
