"""Prepare the exact OWNER restore proposal locally; never push or publish."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAY = "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
PARTS = ROOT / "v2/playlists/parts"
def digest(data):
    return hashlib.sha256(data).hexdigest()

def split(data):
    offsets = [m.start() for m in re.finditer(rb"(?m)^#EXTINF:", data)]
    if not offsets:
        raise ValueError("No records")
    return data[:offsets[0]], [data[a:b] for a,b in zip(offsets, offsets[1:]+[len(data)])]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def group(record):
    return re.search(rb'group-title="([^"]+)"', record.splitlines()[0]).group(1)

def logical(record):
    return re.sub(rb" \([0-9]+\)$", b"", group(record))

def recount(record, count):
    return re.sub(rb'(group-title="[^"\r\n]*?) \([0-9]+\)"',
                  lambda m: m.group(1)+b" ("+str(count).encode()+b')"',
                  record, count=1)

def historic(ref):
    return subprocess.check_output(["git","show",ref+":"+PLAY],cwd=ROOT)

def main():
    request = json.loads((ROOT/"v2/owner_restore_257_request.json").read_text())
    require(request["source_pr"] == 1321 and request["status"] == "authorized_pending_execution", "Wrong request")
    receipt = json.loads((ROOT/"archive/snapshots/cleanup_20261212/receipt.json").read_text())
    raw = (ROOT/PLAY).read_bytes()
    require(digest(raw)==request["base_playlist_sha256"],"Stale base")
    old = historic("556c537f9b9d49ee70e7039bd9ee55ab8ee9fcab")
    cleaned = historic("ed503572a1c346d91ab3c4872ee351ee21872190")
    require(digest(old)==receipt["baseline_sha256"]==request["original_baseline_sha256"],"Baseline mismatch")
    require(digest(cleaned)==receipt["result_sha256"],"Cleanup mismatch")
    h, original=split(old)
    hc, after=split(cleaned)
    hb, current=split(raw)
    _, archived=split((ROOT/"archive/snapshots/cleanup_20261212/deleted_and_replaced.m3u").read_bytes())
    positions=request["original_positions"]
    repairs={int(k):v for k,v in request["repair_positions"].items()}
    require(positions==receipt["original_positions"] and len(set(positions))==257 and len(repairs)==2 and repairs=={int(k):v for k,v in receipt["repairs"].items()},"Receipt mismatch")
    require(archived==[original[p-1] for p in positions],"Archive mismatch")
    require(h==hc==hb and len(current)==18157 and len(after)==18180,"Inventory mismatch")
    # Replay the independently approved dedup against the cleanup revision.
    dedup=json.loads((ROOT/"archive/snapshots/dedup_20261212_23/receipt.json").read_text())
    drop={r["remove_position"] for r in dedup["records"]}
    require(len(drop)==23,"Dedup mismatch")
    for r in dedup["records"]:
        p,q=r["keep_position"],r["remove_position"]
        require(p not in drop and after[p-1]==after[q-1] and digest(after[q-1])==r["record_sha256"],"Dedup witness mismatch")
    affected={logical(original[p-1]) for p in positions}
    kept=[]; restored=[]; j=0
    selected=set(positions)
    for p,record in enumerate(original,1):
        if p in selected and p not in repairs:
            restored.append(record)
            continue
        actual=after[j]; j+=1
        if p not in repairs:
            require(actual==record,"Unexpected cleanup edit")
        else:
            require(actual.splitlines()[0]==record.splitlines()[0],"Repair metadata mismatch")
        if j in drop:
            require(p not in repairs,"Repair removed by dedup")
            continue
        kept.append(actual)
        restored.append(record if p in repairs else actual)
    require(j==len(after) and len(kept)==len(current) and len(restored)==18412,"Replay count mismatch")
    def counts(rows):
        from collections import Counter
        return Counter(logical(r) for r in rows)
    def normalize(rows):
        c=counts(rows)
        return [recount(r,c[logical(r)]) if logical(r) in affected else r for r in rows]
    require(normalize(kept)==current,"Current playlist differs beyond approved changes")
    result=normalize(restored)
    output=hb+b"".join(result)
    require([r for r in current if logical(r) not in affected]==[r for r in result if logical(r) not in affected],"Protected records changed")
    manifest=json.loads((PARTS/"manifest.json").read_text())
    require(len(manifest["entries"])==22 and manifest["total_records"]==18157,"Parts mismatch")
    require(hb+b"".join((PARTS/e["file"]).read_bytes() for e in manifest["entries"])==raw,"Parts differ")
    pending={}
    for e in manifest["entries"]:
        path=PARTS/e["file"]
        data=path.read_bytes()
        require(digest(data)==e["sha256"],"Part digest mismatch")
        _, rows=split(data)
        key=logical(rows[0])
        if key in affected:
            rows=[r for r in result if logical(r)==key]
            data=b"".join(rows)
            e.update(group=group(rows[0]).decode(),records=len(rows),sha256=digest(data))
            pending[path]=data
    require(hb+b"".join(pending.get(PARTS/e["file"],(PARTS/e["file"]).read_bytes()) for e in manifest["entries"])==output,"Rebuild mismatch")
    manifest.update(total_records=len(result),source_sha256=digest(output))
    spec={"operation":"restore","request":request["request"],"base_sha256":digest(raw),"result_sha256":digest(output),"channels":[r.splitlines()[0].rsplit(b",",1)[-1].decode() for r in archived]}
    pending[ROOT/PLAY]=output
    pending[PARTS/"manifest.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode()
    pending[ROOT/"v2/ibo_authorized_change.json"]=(json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode()
    for path,data in pending.items():
        path.write_bytes(data)
    print("Prepared local proposal: 255 restored, 2 reverted, 18412 records; required checks and publication pending.")

if __name__=="__main__":
    main()
