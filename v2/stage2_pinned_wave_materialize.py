"""Owner-approved, pinned foreign-wave materialization; no network stream probes or repo writes."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

from channel_command_engine import parts_for, record_name
from foreign_archive_checkpoint import BASE_BLOB, digest, load_baseline, stable_inventory, completed_wave
from foreign_archive_plan import pending_batches, needs_recheck
from foreign_archive_reorder import prepare_wave
from foreign_archive_wave_review import collect
from playlist_parts_manager import PLAYLIST, PARTS, MANIFEST, split_records, category, checksum
from turkic_auto_pipeline import owner_prefix

ROOT = Path(__file__).resolve().parents[1]
REQUEST = "USER_AUTHORIZED_CHANGE_MANIFEST: stable foreign archive verified Turkish/Turkic prefix only"

def get_zip(pin, root):
    dest = root / (str(pin["id"]) + ".zip")
    with dest.open("wb") as stream:
        subprocess.run(["gh", "api", f"repos/Madsc55/MADSC55-TV-V2/actions/artifacts/{pin['id']}/zip"],
                       stdout=stream, check=True, timeout=120)
    if digest(dest.read_bytes()) != pin["sha256"]:
        raise ValueError("Artifact digest mismatch")
    return dest

def extract_json(archive, target, pattern):
    names = []
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            if not re.fullmatch(pattern, info.filename):
                continue
            if info.filename in names or info.file_size > 50_000_000:
                raise ValueError("Unexpected artifact member")
            data = z.read(info)
            json.loads(data)
            (target / info.filename).write_bytes(data)
            names.append(info.filename)
    return names

def compose(raw, baseline, owner, results, receipt):
    if checksum(raw) != owner["expected_sha256"]:
        raise ValueError("Owner revision mismatch; require new authorization")
    if receipt["baseline_sha256"] != digest(baseline) or receipt["current_sha256"] != digest(raw):
        raise ValueError("Stale wave receipt")
    if receipt["completed_records"] != len(results):
        raise ValueError("Wave coverage mismatch")
    reviewed = receipt["reviewed"]
    if any(not re.fullmatch("[0-9a-f]{64}", str(x.get("publisher_page_sha256", ""))) for x in reviewed):
        raise ValueError("Missing publisher receipt")
    wave, manifest = prepare_wave(raw, baseline, results, reviewed, REQUEST)
    if manifest != receipt["manifest"] or digest(wave) != receipt["result_sha256"]:
        raise ValueError("Wave recomputation mismatch")
    header, records = split_records(raw)
    slots = [i for i, row in enumerate(records) if category(row).startswith("YABANCI ARŞİVİ")]
    if not slots or slots != list(range(slots[0], slots[-1]+1)):
        raise ValueError("Invalid archive slots")
    explicit = owner["channels"]
    names = [x["name"] for x in explicit]
    if len(explicit) != 13 or "KANAL D2 (360P)" not in names or "GS TV (576P)" in names:
        raise ValueError("Unexpected owner request")
    positions = [x["position"]-1 for x in explicit]
    if len(set(positions)) != 13 or any(i not in slots or record_name(records[i]) != n for i,n in zip(positions,names)):
        raise ValueError("Owner occurrence mismatch")
    prefix = [records[i] for i in positions]
    if split_records(owner_prefix(raw, owner))[1][slots[0]:slots[0]+13] != prefix:
        raise ValueError("Owner prefix mismatch")
    wave_rows = split_records(wave)[1]
    selected = wave_rows[slots[0]:slots[0]+len(manifest["channels"])] if manifest else []
    remaining = Counter(prefix)
    for row in selected:
        if remaining[row]:
            remaining[row] -= 1
        elif record_name(row) != "GS TV (576P)":
            prefix.append(row)
    consumed = Counter(prefix)
    tail = []
    for i in slots:
        row = records[i]
        if consumed[row]:
            consumed[row] -= 1
        else:
            tail.append(row)
    if any(consumed.values()):
        raise ValueError("Unknown selected record")
    result = header + b"".join(records[:slots[0]] + prefix + tail + records[slots[-1]+1:])
    stable_inventory(result, baseline)
    if Counter(split_records(result)[1]) != Counter(records):
        raise ValueError("Record loss")
    auth = dict(operation="reorder", base_sha256=checksum(raw), result_sha256=checksum(result),
                request="USER_AUTHORIZED_CHANGE_MANIFEST: PR #853 owner prefix plus verified completed foreign wave; no deletion",
                channels=[record_name(x) for x in prefix])
    return result, auth

def reconcile_authorized_moves(current, original, revisions):
    """Replay only the two exact owner-approved moves; preserve all later placements."""
    from channel_command_engine import operate
    previous = original
    for before_sha, after_sha, start, end in revisions:
        if checksum(previous) != before_sha:
            raise ValueError("Unbound owner move predecessor")
        spec = dict(action="move", source="YABANCI ARŞİVİ", target="ANA ARŞİV",
                    range={"start":start,"end":end}, expected_sha256=before_sha)
        previous, _, _ = operate(previous,spec)
        if checksum(previous) != after_sha:
            raise ValueError("Owner move replay mismatch")
    if previous != current:
        raise ValueError("Unexpected current playlist revision")

def rebase_prefix(current, historical, proposed, selected_count):
    """Translate reviewed occurrences through authorized group-count changes only."""
    from channel_command_engine import set_label, key
    from collections import defaultdict, deque
    h, old = split_records(historical)
    hp, new = split_records(proposed)
    hc, now = split_records(current)
    if h != hp or h != hc or Counter(old) != Counter(new):
        raise ValueError("Historical conservation failure")
    foreign = key("YABANCI ARŞİVİ")
    def ident(row):
        return set_label(row, "__STAGE2_IDENTITY__")
    old_foreign = [r for r in old if key(category(r)) == foreign]
    new_foreign = [r for r in new if key(category(r)) == foreign]
    slots = [i for i,r in enumerate(now) if key(category(r)) == foreign]
    if not slots or slots != list(range(slots[0],slots[-1]+1)):
        raise ValueError("Current foreign category not contiguous")
    if not 0 <= selected_count <= len(new_foreign):
        raise ValueError("Invalid selected prefix")
    # Duplicate identities crossing categories cannot be distinguished safely.
    from_old = Counter(map(ident,old_foreign))
    in_now = Counter(ident(now[i]) for i in slots)
    chosen = Counter(map(ident,new_foreign[:selected_count]))
    if any(n > from_old[k] for k,n in in_now.items()):
        raise ValueError("Unknown current foreign identity")
    if any(0 < in_now[k] < from_old[k] and chosen[k] for k in chosen):
        raise ValueError("Ambiguous moved duplicate")
    available = defaultdict(deque)
    for i in slots:
        available[ident(now[i])].append(i)
    indexes = []
    for row in new_foreign[:selected_count]:
        queue = available[ident(row)]
        if queue:
            indexes.append(queue.popleft())
    selected = set(indexes)
    result = hc + b"".join(now[:slots[0]] + [now[i] for i in indexes] +
        [now[i] for i in slots if i not in selected] + now[slots[-1]+1:])
    if Counter(split_records(result)[1]) != Counter(now):
        raise ValueError("Current record conservation failure")
    return result, [record_name(now[i]) for i in indexes]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    pins = json.loads((ROOT/"v2/tasks/stage2_wave_inputs.json").read_text())
    raw = PLAYLIST.read_bytes()
    old = json.loads(MANIFEST.read_text())
    old_parts = [((PARTS/e["file"]).read_bytes(), e) for e in old["entries"]]
    if any(checksum(p) != e["sha256"] for p,e in old_parts) or bytes.fromhex(old["header_hex"]) + b"".join(p for p,e in old_parts) != raw:
        raise ValueError("Existing parts mismatch")
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        state = temp/"state"
        state.mkdir()
        baseline_path = temp/"baseline.m3u8"
        with baseline_path.open("wb") as stream:
            subprocess.run(["git","cat-file","blob",BASE_BLOB],stdout=stream,check=True)
        baseline = load_baseline(baseline_path)
        extract_json(get_zip(pins["plan"],temp),state,r"batch-[0-9]+\.json")
        numbers = []
        for pin in pins["batches"]:
            n = pin["batch"]
            if extract_json(get_zip(pin,temp),state,rf"batch-{n}\.json") != [f"batch-{n}.json"]:
                raise ValueError("Missing batch artifact")
            numbers.append(n)
        if numbers != list(range(20)):
            raise ValueError("Wrong pinned wave")
        # Replay against the immutable reviewed playlist, not changed category coordinates.
        historical = subprocess.check_output(["git","show","0b17287268e290894d5f22738ddc27688826f8e1:"+PLAYLIST.name])
        owner = json.loads((ROOT/"v2/USER_AUTHORIZED_CHANGE_MANIFEST.json").read_text())
        if checksum(historical) != owner["expected_sha256"]:
            raise ValueError("Historical owner revision mismatch")
        if raw != historical:
            revisions = []
            for commit,start,end in (("076b41c5da99b455bf82e281048760a8afd1c4fd",1,8),
                                     ("9a6661c65a8b294e2d671ad36fae4d44218068e5",16,25)):
                move = json.loads(subprocess.check_output(["git","show",commit+":v2/ibo_authorized_change.json"]))
                if move["operation"]!="move" or len(move["channels"])!=end-start+1:
                    raise ValueError("Unexpected owner move manifest")
                revisions.append((move["base_sha256"],move["result_sha256"],start,end))
            reconcile_authorized_moves(raw,historical,revisions)
        completed = completed_wave(historical,baseline,state,numbers)
        if len(completed) != 500:
            raise ValueError("Incomplete wave")
        rows, results = collect(historical,baseline,state)
        if extract_json(get_zip(pins["review"],temp),temp,r"wave-review\.json") != ["wave-review.json"]:
            raise ValueError("Missing review")
        receipt = json.loads((temp/"wave-review.json").read_text())
        result, auth = compose(historical,baseline,owner,results,receipt)
        if raw != historical:
            result,names = rebase_prefix(raw,historical,result,len(auth["channels"]))
            auth.update(base_sha256=checksum(raw),result_sha256=checksum(result),channels=names)
        payloads, parts = parts_for(result,checksum(raw))
        rebuilt = bytes.fromhex(parts["header_hex"]) + b"".join(payloads[e["file"]] for e in parts["entries"])
        if rebuilt != result or any(checksum(payloads[e["file"]]) != e["sha256"] for e in parts["entries"]):
            raise ValueError("Generated parts mismatch")
        from foreign_archive_apply import materialize
        materialize(args.output,(result,auth,payloads,parts))
        physical = (args.output/PLAYLIST.name).read_bytes()
        dest_parts = args.output/"v2/playlists/parts"
        actual_manifest = json.loads((dest_parts/"manifest.json").read_text())
        actual_parts = [(dest_parts/e["file"]).read_bytes() for e in actual_manifest["entries"]]
        if physical != rebuilt or any(checksum(p) != e["sha256"] for p,e in zip(actual_parts,actual_manifest["entries"])):
            raise ValueError("Physical verification failed")
        if PLAYLIST.read_bytes() != raw:
            raise ValueError("Canonical source changed")
        pending = pending_batches(state,digest(baseline),rows)
        summary = dict(source_run=pins["run"],wave_batches=len(numbers),wave_records=len(completed),
                       completed_records=len(results),inventory=len(rows),pending_batches=len(pending),
                       pending_observed_records=sum(needs_recheck(x) for x in results),
                       selected_records=len(auth["channels"]),base_sha256=checksum(raw),
                       result_sha256=checksum(physical),parts=len(actual_parts),records=parts["total_records"],
                       deleted=0,physical_runner_verified=True,published=False)
        (args.output/"stage2-receipt.json").write_text(json.dumps(summary,indent=2)+"\n")
        print(json.dumps(summary))

if __name__ == "__main__":
    main()
