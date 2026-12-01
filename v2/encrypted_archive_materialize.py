"""Materialize owner-authorized encrypted archive proposal without modifying checkout."""
import argparse
import json
from collections import Counter
from pathlib import Path
from playlist_parts_manager import PLAYLIST, PARTS, MANIFEST, split_records, category, checksum
from channel_command_engine import parts_for, record_name, set_label
from nonforeign_fresh_full import inventory
from foreign_archive_apply import materialize

TARGET = "🔒 ŞİFRELİ KANALLAR ARŞİVİ"
REQUEST = "USER_AUTHORIZED_CHANGE_MANIFEST: move only confirmed HLS-encrypted foreign channels; preserve every record"
FIELDS = ("position", "record_sha256", "url_sha256")

def compose(raw, docs):
    rows = inventory(raw, "foreign")
    if len(rows) > 16000 or len(docs) != 32:
        raise ValueError("Unexpected audit coverage")
    selected = set()
    counts = Counter()
    for i, doc in enumerate(docs):
        expected = rows[i*500:(i+1)*500]
        if (doc["playlist_sha256"] != checksum(raw) or doc["shard"] != i
                or doc["total"] != len(rows) or len(doc["results"]) != len(expected)):
            raise ValueError("Stale or incomplete audit")
        for actual, want in zip(doc["results"], expected):
            if tuple(actual[k] for k in FIELDS) != tuple(want[k] for k in FIELDS):
                raise ValueError("Evidence occurrence mismatch")
            status = actual["status"]
            counts[status] += 1
            if status == "HLS_ENCRYPTION_DECLARED" and want["url_sha256"]:
                selected.add(want["position"]-1)
    if not selected:
        return None, dict(moved=0, deleted=0, audited=len(rows), statuses=dict(counts))
    header, records = split_records(raw)
    slots = [r["position"]-1 for r in rows]
    if slots != list(range(slots[0],slots[-1]+1)):
        raise ValueError("Noncontiguous foreign archive")
    if len(selected) >= len(slots) or len(selected)>2500:
        raise ValueError("Selection requires separate review")
    if any(category(r).startswith(TARGET) for r in records):
        raise ValueError("Existing target requires separate merge")
    remaining = [records[i] for i in slots if i not in selected]
    chosen = [records[i] for i in slots if i in selected]
    foreign_label = "YABANCI ARŞİVİ (" + str(len(remaining)) + ")"
    target_label = TARGET + " (" + str(len(chosen)) + ")"
    replacement = [set_label(r,foreign_label) for r in remaining] + [set_label(r,target_label) for r in chosen]
    if Counter(set_label(r,"") for r in replacement) != Counter(set_label(records[i],"") for i in slots):
        raise ValueError("Foreign record preservation failure")
    result = header+b"".join(records[:slots[0]]+replacement+records[slots[-1]+1:])
    new_header, new_records = split_records(result)
    if new_header != header or len(new_records) != len(records) or Counter(set_label(r,"") for r in new_records) != Counter(set_label(r,"") for r in records):
        raise ValueError("Global record preservation failure")
    auth = dict(operation="move", request=REQUEST, base_sha256=checksum(raw), result_sha256=checksum(result),
                channels=[record_name(r) for r in chosen])
    payloads, parts = parts_for(result, checksum(raw))
    rebuilt = bytes.fromhex(parts["header_hex"])+b"".join(payloads[e["file"]] for e in parts["entries"])
    if rebuilt != result or any(checksum(payloads[e["file"]]) != e["sha256"] for e in parts["entries"]):
        raise ValueError("Parts integrity failure")
    return (result,auth,payloads,parts), dict(moved=len(chosen),deleted=0,audited=len(rows),
        statuses=dict(counts),base_sha256=checksum(raw),result_sha256=checksum(result),
        total_records=len(records),category=target_label,parts=len(parts["entries"]))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--reports",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    raw=PLAYLIST.read_bytes()
    old=json.loads(MANIFEST.read_text())
    payloads=[(PARTS/e["file"]).read_bytes() for e in old["entries"]]
    if any(checksum(b)!=e["sha256"] for b,e in zip(payloads,old["entries"])) or bytes.fromhex(old["header_hex"])+b"".join(payloads)!=raw:
        raise ValueError("Current parts mismatch")
    docs=[json.loads((args.reports/f"encrypted-foreign-{i}"/"encryption.json").read_text()) for i in range(32)]
    proposal,receipt=compose(raw,docs)
    args.output.mkdir(parents=True,exist_ok=False)
    if proposal:
        materialize(args.output/"physical-proposal",proposal)
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Canonical playlist changed")
    receipt.update(published=False, publication_blocker="Running foreign checkpoint requires unchanged inventory; migration must be reviewed before publication")
    (args.output/"receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(receipt,ensure_ascii=False))

if __name__=="__main__":
    main()
