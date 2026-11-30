"""Compose existing owner prefix, reviewed-wave and channel-command engines."""
import argparse
import json
from pathlib import Path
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

def command(raw, spec):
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
