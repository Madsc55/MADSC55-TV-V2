"""Compose existing owner prefix, reviewed-wave and channel-command engines."""
import argparse
import json
from pathlib import Path
from v2.shared_url_identity import normalized_url, url_hashes
from collections import Counter
from playlist_parts_manager import PLAYLIST, split_records, category, checksum
from channel_command_engine import record_name, parts_for, bind_git_blob_revision, operate
from foreign_archive_apply import build_proposal, materialize
from foreign_archive_checkpoint import load_baseline, stable_inventory
from foreign_archive_wave_review import collect

def owner_prefix(raw, manifest):
    header, rows = split_records(raw)
    foreign = [i for i,r in enumerate(rows) if category(r).startswith("YABANCI ARŞİVİ")]
    if not foreign or foreign != list(range(foreign[0], foreign[-1]+1)):
        raise ValueError("Invalid archive slots")
    names = [c["name"] for c in manifest["channels"]]
    if [record_name(rows[i]) for i in foreign[:len(names)]] == names:
        return raw
    if checksum(raw) != manifest["expected_sha256"]:
        raise ValueError("Stale explicit owner request")
    selected = [c["position"]-1 for c in manifest["channels"]]
    if len(set(selected)) != len(names) or any(i not in foreign or record_name(rows[i]) != n for i,n in zip(selected,names)):
        raise ValueError("Owner selector mismatch")
    result = header + b"".join(rows[:foreign[0]] + [rows[i] for i in selected] + [rows[i] for i in foreign if i not in selected] + rows[foreign[-1]+1:])
    if Counter(split_records(result)[1]) != Counter(rows):
        raise ValueError("Record loss")
    return result

# Explicit owner commands remain SHA-bound; no unattended mutation is authorized.
OWNER_DIRECT_COMMAND = "OWNER_DIRECT_COMMAND"
TARGET_ORIGINS = frozenset(("TR","CY-NORTH","AZ","TM","KZ","UZ","KG"))
TARGET_LANGUAGES = frozenset(("tr","tur","az","aze","tk","tuk","kk","kaz","uz","uzb","ky","kir"))

def require_owner(spec):
    if spec.get("authority") != OWNER_DIRECT_COMMAND or not str(spec.get("request","")).strip():
        raise ValueError("Explicit owner command required")

def archive_records(path, records, key):
    """Authenticated encrypted archive; reject corrupt input and preserve prior entries."""
    import os
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from hashlib import sha256
    if len(key) != 32:
        raise ValueError("AES-256 key required")
    path = Path(path)
    aad = b"DELETED_BROKEN_ARCHIVE:v1"
    cipher = AESGCM(key)
    old = path.read_bytes() if path.exists() else None
    entries = json.loads(cipher.decrypt(old[:12],old[12:],aad)) if old else {}
    for entry in records:
        if not all(isinstance(entry.get(k),str) for k in ("name","url","tvg-id","tvg-logo","status")) or not entry["url"]:
            raise ValueError("Invalid archive entry")
        entries[sha256(entry["url"].strip().encode()).hexdigest()] = entry
    nonce = os.urandom(12)
    path.parent.mkdir(parents=True,exist_ok=True)
    import tempfile
    fd,tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(nonce+cipher.encrypt(nonce,json.dumps(entries,ensure_ascii=False).encode(),aad))
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return entries

def discovery_allowed(candidate, blocked):
    from v2.clear_stream_policy import encrypted
    from v2.owner_metadata_filter import excluded_metadata, valid_stream_url

    url = candidate.get("url")
    if (encrypted(candidate) or excluded_metadata(candidate) or not valid_stream_url(url)
            or normalized_url(url) is None or url_hashes(url) & blocked):
        return False
    language = candidate.get("language")
    target_speech = isinstance(language, str) and language.strip().casefold() in TARGET_LANGUAGES
    if candidate.get("speech_review_verified") is True and not target_speech:
        return False
    origin = candidate.get("origin")
    return (isinstance(origin, str) and origin in TARGET_ORIGINS) or target_speech


def eligible_new_channel(candidate, blocked, existing_urls):
    from v2.clear_stream_policy import clear_verified
    if not clear_verified(candidate) or not discovery_allowed(candidate,blocked) or normalized_url(candidate["url"]) in {normalized_url(url) for url in existing_urls}:
        return False
    rounds=candidate.get("rounds",[])
    return len(rounds)==3 and all(any(e.get("full_sample") is True and e.get("video") is True
        and e.get("audio") is True and not e.get("quality_flags") for e in rnd.get("evidence",[]))
        for rnd in rounds)

def command(raw, spec):
    require_owner(spec)
    aliases = {"taşı":"move","kopyala":"copy","sırala":"reorder","sil":"remove","kategori say":"recount","işaretle":"mark"}
    spec = dict(spec)
    spec["action"] = aliases.get(spec["action"],spec["action"])
    return operate(raw,bind_git_blob_revision(raw,spec))

def wave_proposal(raw, baseline, results, receipt):
    from foreign_archive_reorder import one_pass_language
    from foreign_archive_checkpoint import key, digest
    from nonforeign_fresh_full import inventory
    from collections import defaultdict, deque
    if receipt.get("baseline_sha256") != digest(baseline) or receipt.get("current_sha256") != digest(raw) or receipt.get("completed_records") != len(results):
        raise ValueError("Stale or incomplete receipt")
    original = {r["position"]: r for r in stable_inventory(raw, baseline)}
    slots = defaultdict(deque)
    for row in inventory(raw, "foreign"):
        slots[key(row)].append(row["position"])
    current = {pos: slots[key(row)].popleft() for pos,row in original.items()}
    seen = set()
    selected = []
    for row in results:
        pos = row["position"]
        if pos in seen or pos not in original or key(row) != key(original[pos]):
            raise ValueError("Unbound or duplicate evidence")
        seen.add(pos)
        av = any(e.get("video") is True and e.get("audio") is True and not e.get("quality_flags")
                 for rnd in row.get("rounds", []) for e in rnd.get("evidence", []))
        if av and one_pass_language(row):
            selected.append(current[pos]-1)
    header, rows = split_records(raw)
    foreign = [i for i,r in enumerate(rows) if category(r).startswith("YABANCI ARŞİVİ")]
    if not foreign or foreign != list(range(foreign[0],foreign[-1]+1)):
        raise ValueError("Invalid archive slots")
    chosen = set(selected)
    if not chosen.issubset(foreign):
        raise ValueError("Outside archive")
    ordered = sorted(chosen)
    result = header+b"".join(rows[:foreign[0]]+[rows[i] for i in ordered]+[rows[i] for i in foreign if i not in chosen]+rows[foreign[-1]+1:])
    stable_inventory(result,baseline)
    if Counter(split_records(result)[1]) != Counter(rows):
        raise ValueError("Record loss")
    if result == raw:
        return None
    auth = dict(operation="reorder",base_sha256=checksum(raw),result_sha256=checksum(result),
                request="USER_AUTHORIZED_CHANGE_MANIFEST: verified AV and Turkish/Turkic language evidence, minimum 0.85",
                channels=[record_name(rows[i]) for i in ordered])
    payloads, parts = parts_for(result,checksum(raw))
    return result,auth,payloads,parts

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--baseline",type=Path)
    p.add_argument("--root",type=Path)
    p.add_argument("--receipt",type=Path)
    p.add_argument("--command",type=Path)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    if a.command:
        spec=json.loads(a.command.read_text())
        result,_,report=command(raw,spec)
        auth={"operation":{"remove":"move","archive":"move","recount":"category"}.get(spec["action"],spec["action"]), "request":spec["request"],"channels":report["selected"]}
    elif a.receipt:
        baseline=load_baseline(a.baseline)
        _,results=collect(raw,baseline,a.root)
        proposal=wave_proposal(raw,baseline,results,json.loads(a.receipt.read_text()))
        materialize(a.output,proposal)
        return
    else:
        m=json.loads(Path("v2/USER_AUTHORIZED_CHANGE_MANIFEST.json").read_text())
        result=owner_prefix(raw,m)
        stable_inventory(result,raw)
        auth={"operation":"reorder","request":m["request"],"channels":[c["name"] for c in m["channels"]]}
    if raw==result:
        return
    auth.update(base_sha256=checksum(raw),result_sha256=checksum(result))
    payloads,parts=parts_for(result,checksum(raw))
    assert bytes.fromhex(parts["header_hex"])+b"".join(payloads[e["file"]] for e in parts["entries"])==result
    materialize(a.output,(result,auth,payloads,parts))

if __name__=="__main__":
    main()
