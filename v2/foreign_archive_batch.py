"""Foreign archive bounded batches; never writes the canonical playlist."""
import argparse
import hashlib
import json
from pathlib import Path
from nonforeign_fresh_full import inventory, history_index
from yedekler_quality_review import inspect
from yedekler_quality_review import get_quality_decoder
from yedekler_deep_review import PLAYLIST
from full_playlist_url_audit import write_json_atomic

BATCH_SIZE = 25
EXPECTED = 15940
def digest(data):
    return hashlib.sha256(data).hexdigest()

def identity(row):
    return tuple(row.get(k) for k in ("position", "record_sha256", "url_sha256"))

TARGET_LANGUAGES={"tr","tur","az","aze","tk","tuk","kk","kaz","uz","uzb","ky","kir","tt","tat","ug","uig"}

def language_candidate(result):
    """Report observed hints regardless of metadata; never authorize a move."""
    observations=result.get("language_review",[])
    speech=set()
    ocr=0
    subtitles=0
    for obs in observations:
        if not isinstance(obs,dict):
            continue
        a=obs.get("asr",{})
        if a.get("speech_detected") is True and a.get("detected_language") in TARGET_LANGUAGES:
            speech.add(a["detected_language"])
        o=obs.get("ocr",{})
        ocr+=sum(x.get("turkish_review_hint") is True for x in o.get("observations",[]))
        v=obs.get("webvtt",{})
        subtitles+=int(bool(v.get("cue_count",0)>0 and (v.get("turkish_text_hint") or v.get("tag_and_text_turkish_hint"))))
    av=any(e.get("video") is True and e.get("audio") is True
           for rnd in result.get("rounds",[]) for e in rnd.get("evidence",[]))
    metadata=result.get("turkic_metadata_hint","Belirsiz/diğer")!="Belirsiz/diğer"
    return {"av_observed":av,"speech_language_hints":sorted(speech),"ocr_hints":ocr,
            "subtitle_hints":subtitles,"metadata_hint":metadata,
            "candidate":bool(av and (speech or ocr or subtitles or metadata)),
            "identity_review_pending":av,"identity_verified":False,
            "reorder_eligible":False}

def quick_language_probe(row,exe,language_probe,inspect_fn=inspect):
    """Every occurrence gets an AV check, irrespective of label or country."""
    import time
    captures=[]
    def observe(data,fmt):
        value=language_probe(data,fmt)
        value["sample_sha256"]=digest(data)
        captures.append(value)
        return value
    started=time.time()
    evidence=inspect_fn(row["url"],exe,timeout=12,seconds=20,language_probe=observe) if row.get("url") else []
    av=any(e.get("video") is True and e.get("audio") is True for e in evidence)
    healthy=any(e.get("full_sample") is True and e.get("video") is True and e.get("audio") is True and not e.get("quality_flags") for e in evidence)
    return {**{k:v for k,v in row.items() if k!="url"},
            "rounds":[{"started":started,"finished":time.time(),"evidence":evidence,"healthy_60s":False},{},{}],
            "healthy_rounds":0,"language_engine_version":2,"local_language_captures":captures,
            "classification":"QUICK_AV_VERIFIED" if healthy else "AV_SHORT_REVIEW" if av else "QUICK_RECHECK_REQUIRED",
            "scan_protocol":"ALL_NAMES_QUICK_AV_20S","red_eligible":False}

def batch(raw, number, path, probe, resume=None, expected=EXPECTED, baseline=None,workers=1):
    from foreign_archive_checkpoint import stable_inventory, validate_checkpoint
    baseline=raw if baseline is None else baseline
    rows = stable_inventory(raw,baseline)
    if len(rows) != expected or not 0 <= number < (len(rows)+BATCH_SIZE-1)//BATCH_SIZE:
        raise ValueError("Unexpected archive inventory or batch")
    selected = rows[number*BATCH_SIZE:(number+1)*BATCH_SIZE]
    doc = {"schema":1,"scope":"foreign","playlist_sha256":digest(baseline),
           "batch":number,"expected":len(selected),"complete":False,"results":[]}
    if resume:
        old=json.loads(Path(resume).read_text())
        doc["results"]=validate_checkpoint(old,selected,digest(baseline),number)
    from playlist_parts_manager import split_records
    blocks=split_records(baseline)[1]
    def name(row):
        return blocks[row["position"]-1].splitlines()[0].decode("utf-8",errors="replace").rsplit(",",1)[-1]
    for prior in doc["results"]:
        prior["channel_name"]=name(prior)
    write_json_atomic(path,doc)
    from concurrent.futures import ThreadPoolExecutor
    remaining=selected[len(doc["results"]):]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        observed=list(pool.map(probe,remaining))
    for row,result in zip(remaining,observed):
        if identity(result)!=identity(row) or len(result.get("rounds",[]))!=3 or "url" in result:
            raise ValueError("Invalid probe result")
        # No identity or language evidence is fabricated from metadata.
        result.update(language_review=result.get("local_language_captures",[e["language_review"] for rnd in result["rounds"] for e in rnd.get("evidence",[]) if "language_review" in e]), reorder_eligible=False)
        result["channel_name"]=name(row)
        result["target_language_review"]=language_candidate(result)
        doc["results"].append(result)
        write_json_atomic(path,doc)
    doc["complete"]=True
    write_json_atomic(path,doc)
    return doc

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model-dir",type=Path,help="Verified local Whisper model directory")
    p.add_argument("--batch",type=int,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--resume",type=Path)
    p.add_argument("--history",type=Path,action="append",default=[])
    p.add_argument("--baseline",type=Path)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    from foreign_archive_checkpoint import load_baseline
    baseline=load_baseline(a.baseline) if a.baseline else raw
    exe=get_quality_decoder()
    if not exe:
        raise RuntimeError("System FFmpeg required")
    history=history_index(a.history)
    from faster_whisper import WhisperModel
    from foreign_language_sample import sample
    model=WhisperModel(str(a.model_dir) if a.model_dir else "tiny",device="cpu",compute_type="int8",local_files_only=True)
    language_probe=lambda data,fmt:sample(data,fmt,exe,model)
    def probe(row):
        captures=[]
        def observe(data,fmt):
            try:
                value=language_probe(data,fmt)
            except Exception as exc:
                value={"status":"SAMPLE_ERROR","error":type(exc).__name__}
            value["sample_sha256"]=digest(data)
            captures.append(value)
            return value
        result=quick_language_probe(row,exe,observe)
        # Separate HLS subtitle renditions are not embedded in captured video.
        if row["url"] and any(e.get("video") and e.get("audio") for rnd in result["rounds"] for e in rnd.get("evidence",[])):
            try:
                from v2.stage2_subtitle_rendition import observe_rendition
                value=observe_rendition(row["url"])
            except Exception as exc:
                value={"status":"READ_ERROR","error":type(exc).__name__}
            captures.append({"webvtt":value})
        result["local_language_captures"]=captures
        result["language_engine_version"]=2
        # Historical archive evidence may not cover this URL. Do not authorize red.
        result["red_eligible"]=False
        if result["classification"]=="CONFIRMED_UNAVAILABLE":
            result["classification"]="RECHECK_REQUIRED"
        return result
    batch(raw,a.batch,a.output,probe,a.resume,baseline=baseline,workers=4)
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Playlist changed")

if __name__=="__main__":
    main()
