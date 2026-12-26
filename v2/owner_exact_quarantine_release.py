"""One-shot, OWNER-reported quarantine transfer without opening general setup holds."""
import json
import re
from pathlib import Path

from v2.playlist_parts_manager import checksum, verified_parts, split_records, category, logical, MAX_BYTES
from v2.setup_scope_guard import _unique
from v2.channel_command_engine import grouped, lookup_category, record_name, set_label, operate, bind_git_blob_revision

KEY="owner_exact_quarantine_release_20261226"
PLAY="MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
PARTS="v2/playlists/parts"
AUTH="v2/ibo_authorized_change.json"

def release_for(state, command):
    row=state.get(KEY) if isinstance(state,dict) else None
    if not isinstance(row,dict) or row.get("status")!="AUTHORIZED_ONCE":
        return None
    expected=row.get("command")
    if command!=expected:
        return None
    if (not isinstance(command,dict) or command.get("owner_override") is not True
            or command.get("action")!="move" or command.get("source")!="FAVORİLER"
            or command.get("target")!="ÇALIŞMAYANLAR" or command.get("range")!={"start":2,"end":3}
            or set(command)!={"action","source","target","range","expected_git_blob_sha","expected_sha256","request","owner_override"}
            or not isinstance(command.get("request"),str) or not command["request"].startswith("OWNER_DIRECT_COMMAND:")
            or row.get("names")!=["24 TV 1 1080P FHD","24 TV 3 720P HD"]
            or row.get("source_counts")!=[128,126] or row.get("target_counts")!=[139,141]
            or row.get("total_records")!=18058
            or row.get("user_reported_not_working") is not True
            or row.get("independent_three_day_failure_claimed") is not False):
        raise ValueError("Unexpected narrow OWNER release")
    return row

def verify_move(raw, command, release):
    bind_git_blob_revision(raw,command)
    header,buckets,labels=grouped(raw)
    source=lookup_category(command["source"],buckets)
    target=lookup_category(command["target"],buckets)
    selected=buckets[source][1:3]
    if (len(buckets[source])!=128 or len(buckets[target])!=139
            or [record_name(r) for r in selected]!=release["names"]
            or [checksum(r) for r in selected]!=release["record_sha256"]):
        raise ValueError("Exact OWNER occurrence mismatch")
    result,_,report=operate(raw,command)
    new_header,after,new_labels=grouped(result)
    if (new_header!=header or list(after)!=list(buckets)
            or report["selected"]!=release["names"]
            or report["before_total"]!=18058 or report["after_total"]!=18058
            or checksum(result)!=release["result_sha256"]):
        raise ValueError("Unexpected OWNER quarantine result")
    for group,records in buckets.items():
        expected=records
        if group==source:
            expected=[set_label(r,category(after[source][0])) for r in records[:1]+records[3:]]
        elif group==target:
            expected=[set_label(r,category(after[target][0])) for r in records+selected]
        if after[group]!=expected:
            raise ValueError("Unrelated OWNER record changed")
    return result,report

def move_payloads(root, raw, command, result, report):
    root=Path(root)
    parts=root/PARTS
    rebuilt,previous=verified_parts(parts)
    if rebuilt!=raw or len(previous["entries"])!=22:
        raise ValueError("Invalid original physical parts")
    _,after,labels=grouped(result)
    from v2.channel_command_engine import key
    source=lookup_category(command["source"],after); target=lookup_category(command["target"],after)
    entries=[]
    payloads={}
    seen=set()
    for item in previous["entries"]:
        name=item["file"]
        old=(parts/name).read_bytes()
        entry=dict(item)
        groups=item.get("groups",[item["group"]])
        group_keys=[key(g) for g in groups]
        touched=set(group_keys)&{source,target}
        if touched:
            if seen&touched:
                raise ValueError("Moved categories span multiple parts")
            seen|=touched
            # All groups in this part must map to complete categories.
            before_groups=grouped(raw)[1]
            if old!=b"".join(r for g in group_keys for r in before_groups[g]):
                raise ValueError("Mixed part does not contain complete categories")
            new=b"".join(r for g in group_keys for r in after[g])
            entry.update(group=logical(category(after[group_keys[0]][0])), records=sum(len(after[g]) for g in group_keys),sha256=checksum(new))
            if "groups" in item:
                entry["groups"]=[logical(category(after[g][0])) for g in group_keys]
        else:
            new=old
        if len(new)>MAX_BYTES:
            raise ValueError("Part exceeds bound")
        payloads[f"{PARTS}/{name}"]=new
        entries.append(entry)
    if seen!={source,target}:
        raise ValueError("Missing exact changed parts")
    manifest=dict(previous,source_sha256=checksum(raw),entries=entries)
    if (bytes.fromhex(manifest["header_hex"])+b"".join(payloads[f'{PARTS}/{e["file"]}'] for e in entries)!=result
            or sum(e["records"] for e in entries)!=report["before_total"]):
        raise ValueError("OWNER physical reconstruction mismatch")
    receipt={"base_sha256":checksum(raw),"result_sha256":checksum(result),"operation":"move",
             "request":command["request"],"channels":report["selected"],"owner_override":True,"command":command}
    encode=lambda obj:(json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode()
    payloads.update({PLAY:result,f"{PARTS}/manifest.json":encode(manifest),AUTH:encode(receipt)})
    return payloads


def payloads_for(root, raw, command, release):
    result,report=verify_move(raw,command,release)
    return move_payloads(root,raw,command,result,report)

def changed_payloads(root, raw, command, release):
    payloads=payloads_for(root,raw,command,release)
    changed={p:b for p,b in payloads.items() if (Path(root)/p).read_bytes()!=b}
    expected={PLAY,AUTH,f"{PARTS}/manifest.json",f"{PARTS}/0000.m3u",f"{PARTS}/0014.m3u"}
    if set(changed)!=expected:
        raise ValueError("Unexpected physical change inventory")
    return changed

def verify_release_files(root, changed, state):
    """Only the exact pre-recorded trusted MAIN release permits a held data diff."""
    row=state.get(KEY)
    if not isinstance(row,dict):
        return False
    try:
        command=row.get("command")
        if release_for(state,command) is None:
            return False
        hashes=row["changed_file_sha256"]
        expected={PLAY,AUTH,f"{PARTS}/manifest.json",f"{PARTS}/0000.m3u",f"{PARTS}/0014.m3u"}
        if set(hashes)!=expected or set(changed)!=expected or hashes[PLAY]!=row["result_sha256"]:
            return False
        root=Path(root)
        for path, digest in hashes.items():
            f=root/path
            if any(p.is_symlink() for p in (f,*f.parents)) or not f.is_file() or checksum(f.read_bytes())!=digest:
                return False
        receipt=json.loads((root/AUTH).read_bytes(),object_pairs_hook=_unique)
        return (receipt.get("command")==command and receipt.get("owner_override") is True
                and receipt.get("operation")=="move" and receipt.get("channels")==row["names"]
                and receipt.get("base_sha256")==command["expected_sha256"]
                and receipt.get("result_sha256")==row["result_sha256"])
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        return False

def is_owner_chat_pr(event, env):
    try:
        pr=event["pull_request"]
        return (env.get("GITHUB_EVENT_NAME")=="pull_request"
                and env.get("GITHUB_ACTOR")=="Madsc55" and env.get("GITHUB_TRIGGERING_ACTOR")=="Madsc55"
                and event["repository"]["full_name"]=="Madsc55/MADSC55-TV-V2"
                and pr["user"]["login"]=="Madsc55" and pr["author_association"]=="OWNER"
                and pr["base"]["ref"]=="main" and pr["base"]["repo"]["full_name"]=="Madsc55/MADSC55-TV-V2"
                and pr["head"]["repo"]["full_name"]=="Madsc55/MADSC55-TV-V2"
                and re.fullmatch(r"owner/ibo-chat-[1-9][0-9]*",pr["head"]["ref"]) is not None)
    except (KeyError,TypeError,AttributeError):
        return False
