"""Materialize exact wave reorder into isolated proposal files, never write main."""
import argparse,json
from pathlib import Path
from collections import Counter
from foreign_archive_checkpoint import load_baseline,stable_inventory,digest
from foreign_archive_wave_review import collect
from foreign_archive_reorder import prepare_wave
from channel_command_engine import parts_for
from playlist_parts_manager import split_records

REQUEST="USER_AUTHORIZED_CHANGE_MANIFEST: stable foreign archive verified Turkish/Turkic prefix only"

def build_proposal(raw,baseline,results,receipt):
    if receipt.get("baseline_sha256")!=digest(baseline) or receipt.get("current_sha256")!=digest(raw):
        raise ValueError("Stale wave receipt")
    if receipt.get("completed_records")!=len(results):
        raise ValueError("Missing coverage")
    reviewed=receipt["reviewed"]
    if any(not isinstance(x.get("publisher_page_sha256"),str) or len(x["publisher_page_sha256"])!=64 for x in reviewed):
        raise ValueError("Missing independent publisher receipt")
    proposed,manifest=prepare_wave(raw,baseline,results,reviewed,REQUEST)
    if manifest!=receipt.get("manifest") or digest(proposed)!=receipt.get("result_sha256"):
        raise ValueError("Manifest recomputation mismatch")
    stable_inventory(proposed,baseline)
    if not manifest:
        return None
    h0,old=split_records(raw)
    h1,new=split_records(proposed)
    if h0!=h1 or Counter(old)!=Counter(new):
        raise ValueError("Record conservation failed")
    payloads,parts=parts_for(proposed,digest(raw))
    rebuilt=bytes.fromhex(parts["header_hex"])+b"".join(payloads[e["file"]] for e in parts["entries"])
    if rebuilt!=proposed:
        raise ValueError("Parts rebuild mismatch")
    return proposed,manifest,payloads,parts

def materialize(output,proposal):
    if proposal is None:
        return False
    proposed,manifest,payloads,parts=proposal
    output.mkdir(parents=True,exist_ok=False)
    part_dir=output/"v2/playlists/parts"
    part_dir.mkdir(parents=True)
    for name,payload in payloads.items():
        (part_dir/name).write_bytes(payload)
    (part_dir/"manifest.json").write_text(json.dumps(parts,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (output/"v2/ibo_authorized_change.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (output/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").write_bytes(proposed)
    return True

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--playlist",type=Path,required=True)
    p.add_argument("--baseline",type=Path,required=True)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--receipt",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=a.playlist.read_bytes()
    baseline=load_baseline(a.baseline)
    _,results=collect(raw,baseline,a.root)
    receipt=json.loads(a.receipt.read_text())
    proposal=build_proposal(raw,baseline,results,receipt)
    if not materialize(a.output,proposal):
        print("No verified reorder changes")
    if a.playlist.read_bytes()!=raw:
        raise ValueError("Source changed")

if __name__=="__main__":
    main()
