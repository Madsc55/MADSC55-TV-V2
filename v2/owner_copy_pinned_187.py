"""Materialize owner-authorized pinned prefix copy, never remove original records."""
import json
import subprocess
from pathlib import Path
from channel_command_engine import key, parts_for
from playlist_parts_manager import PLAYLIST, PARTS, split_records, category, checksum
from main_actions_security_gate import build_pinned_prefix_copy, pinned_prefix_copy

def main():
    import sys
    raw = PLAYLIST.read_bytes()
    header, records = split_records(raw)
    historic = subprocess.check_output(["git","show","f7ef2edccccee0a120e1e04ce7421ad69f05cde9:MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"],cwd=PLAYLIST.parent)
    prefix = [r for r in split_records(historic)[1] if key(category(r)) == key("YABANCI ARŞİVİ")][:187]
    if len(prefix) != 187:
        raise ValueError("Pinned prefix count mismatch")
    locked = Path(sys.argv[1]).read_bytes()
    if checksum(locked) != "b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc":
        raise ValueError("Locked inventory mismatch")
    holds = json.loads(locked)["retry_queue"]
    banned = json.loads((PLAYLIST.parent/"v2/archives/test001_quarantined_48.json").read_text())["entries"]
    if len(holds)!=685 or len(banned)!=48:
        raise ValueError("Missing exclusions")
    blocked = {r["url_sha256"] for r in holds} | {checksum(r["url"].encode()) for r in banned}
    new,names = build_pinned_prefix_copy(records,prefix,blocked)
    if not names:
        print(json.dumps({"copied":0,"deleted":0,"live_tests":0}))
        return
    result = header+b"".join(new)
    spec = dict(operation="copy",request="OWNER_DIRECT_COMMAND: copy pinned PR 924 prefix to YEDEKLER without deletion",channels=names,base_sha256=checksum(raw),result_sha256=checksum(result))
    if not pinned_prefix_copy(PLAYLIST.parent,records,new,spec):
        raise ValueError("Pinned copy validation failed")
    payloads,manifest = parts_for(result,checksum(raw))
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
    print(json.dumps({"copied":len(names),"deleted":0,"live_tests":0,"excluded_or_already_present":187-len(names)}))

if __name__=="__main__":
    main()
