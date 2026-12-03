"""Materialize only the pinned Package A delta on a reviewed proposal branch."""
import json
import subprocess
from pathlib import Path
from channel_command_engine import key, set_label, parts_for
from playlist_parts_manager import PLAYLIST, PARTS, split_records, category, checksum
from main_actions_security_gate import trusted_package_a_append

def apply(delta):
    raw = PLAYLIST.read_bytes()
    spec = delta["authorization"]
    if checksum(raw) != spec["base_sha256"]:
        raise ValueError("Stale receipt baseline")
    header, old = split_records(raw)
    extra = [bytes.fromhex(x) for x in delta["records_hex"]]
    if not extra:
        raise ValueError("Empty delta")
    target = key("YEDEKLER")
    positions = [i for i,r in enumerate(old) if key(category(r)) == target]
    if not positions:
        raise ValueError("Missing YEDEKLER")
    label = category(extra[0])
    last = positions[-1]+1
    updated = [set_label(r,label) if key(category(r)) == target else r for r in old]
    new = updated[:last]+extra+updated[last:]
    result = header+b"".join(new)
    if checksum(result) != spec["result_sha256"] or not trusted_package_a_append(PLAYLIST.parent,old,new,spec):
        raise ValueError("Trusted receipt or exact append validation failed")
    payloads, manifest = parts_for(result,checksum(raw))
    if bytes.fromhex(manifest["header_hex"])+b"".join(payloads[e["file"]] for e in manifest["entries"]) != result:
        raise ValueError("Parts mismatch")
    for p in PARTS.glob("*.m3u"):
        if p.name not in payloads:
            p.unlink()
    for name,payload in payloads.items():
        (PARTS/name).write_bytes(payload)
    (PARTS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    (PLAYLIST.parent/"v2/ibo_authorized_change.json").write_text(json.dumps(spec,ensure_ascii=False,indent=2)+"\n")
    PLAYLIST.write_bytes(result)
    print(json.dumps({"added":len(extra),"result_sha256":checksum(result),"proposal_only":True}))

if __name__ == "__main__":
    import sys
    apply(json.loads(Path(sys.argv[1]).read_text()))
