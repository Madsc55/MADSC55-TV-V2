"""Read-only wave review; trusted connector applies exact authorized reorder via PR."""
import argparse
import json
from pathlib import Path
from foreign_archive_checkpoint import load_baseline,stable_inventory,validate_checkpoint,digest,key
from foreign_archive_reorder import prepare_wave,one_pass_av
from foreign_archive_batch import BATCH_SIZE,EXPECTED
from full_playlist_url_audit import write_json_atomic
from v2.stage1_metadata_refresh import (API,fetch,directory_index,directory_match,
    PublisherPage,normalized_label,tag_set)
from v2.playlist_parts_manager import split_records
from v2.stage1_metadata_refresh import playlist_rows

ORIGINS={"tr":"TR","az":"AZ","tm":"TM","kz":"KZ","uz":"UZ","kg":"KG"}

def av_seen(row):
    return any(e.get("video") is True and e.get("audio") is True
               for rnd in row.get("rounds",[]) for e in rnd.get("evidence",[]))

def needs_language_replay(row):
    if not av_seen(row):
        return False
    # A legacy result has no independently isolated language receipt.
    if row.get("language_engine_version")!=2:
        return True
    observations=row.get("language_review",[])
    return not any(x.get("sample_sha256") and all(isinstance(x.get(k),dict) for k in ("asr","ocr","webvtt")) for x in observations)

def independent_review(source,result,index,read=fetch):
    """Exact directory URL and independent publisher page, not name-only matching."""
    if not one_pass_av(result) and not (result.get("healthy_rounds")==3 and av_seen(result)):
        return None
    match=directory_match(source,index)
    if not match:
        return None
    cid,site,labels,_=match
    directory=index[0][cid.split("@",1)[0]][0]
    country=normalized_label(directory.get("country"))
    languages=tag_set(directory.get("languages"))
    speech=[x.get("asr",{}) for x in result.get("language_review",[]) if x.get("sample_sha256")]
    turkish=sum(x.get("speech_detected") is True and x.get("detected_language") in ("tr","tur")
                and float(x.get("language_probability") or 0)>=0.85 for x in speech)>=2
    origin=ORIGINS.get(country)
    # CY is not evidence of Northern Cyprus; Turkish speech still requires independent identity.
    if not origin and not turkish:
        return None
    payload=read(site,2_000_000,6)
    page=PublisherPage(site)
    page.feed(payload.decode("utf-8"))
    if source["url"] not in page.streams or not ({normalized_label(x) for x in labels}&{normalized_label(x) for x in page.labels}):
        return None
    return {"position":result["position"],"url_sha256":result["url_sha256"],
            "record_sha256":result["record_sha256"],"channel_id":cid,"observed_channel_id":cid,
            "identity_evidence_verified":True,"publisher_page_sha256":digest(payload),
            "publisher_page":site,"origin_review_verified":bool(origin),"broadcast_origin":origin,
            "speech_review_verified":turkish,"speech_language":"tr" if turkish else None}

def collect(raw,baseline,root):
    rows=stable_inventory(raw,baseline)
    if len(rows)!=EXPECTED:
        raise ValueError("Unexpected archive inventory")
    results=[]
    for n in range((len(rows)+BATCH_SIZE-1)//BATCH_SIZE):
        path=root/f"batch-{n}.json"
        if not path.exists():
            continue
        doc=json.loads(path.read_text())
        selected=rows[n*BATCH_SIZE:(n+1)*BATCH_SIZE]
        validated=validate_checkpoint(doc,selected,digest(baseline),n)
        if doc.get("complete") is True:
            results.extend(validated)
    return rows,results

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--playlist",type=Path,required=True)
    p.add_argument("--baseline",type=Path,required=True)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=a.playlist.read_bytes()
    baseline=load_baseline(a.baseline)
    rows,results=collect(raw,baseline,a.root)
    # Match exact stable identities using the immutable source's metadata.
    sources={x["position"]:x for x in playlist_rows(baseline) if not x.get("invalid")}
    pending=[r["position"] for r in results if needs_language_replay(r)]
    reviewed=[]
    failures=0
    index=directory_index(*(json.loads(fetch(API+n+".json",25_000_000)) for n in ("channels","streams","logos")))
    for result in results:
        if result["position"] in pending or not av_seen(result):
            continue
        source=sources.get(result["position"])
        if not source or digest(source["url"].encode())!=result["url_sha256"] or source["record_sha256"]!=result["record_sha256"]:
            continue
        try:
            proof=independent_review(source,result,index)
            if proof:
                reviewed.append(proof)
        except Exception:
            failures+=1
    request="USER_AUTHORIZED_CHANGE_MANIFEST: stable foreign archive verified Turkish/Turkic prefix only"
    proposed,manifest=prepare_wave(raw,baseline,results,reviewed,request)
    a.output.mkdir(parents=True,exist_ok=False)
    # Do not publish a playable playlist artifact or mutate repository.
    write_json_atomic(a.output/"wave-review.json",{"baseline_sha256":digest(baseline),
        "current_sha256":digest(raw),"completed_records":len(results),"language_replay_pending":pending,
        "reviewed":reviewed,"publisher_errors":failures,"manifest":manifest,
        "result_sha256":digest(proposed),"applied":False})
    if manifest:
        write_json_atomic(a.output/"USER_AUTHORIZED_CHANGE_MANIFEST.json",manifest)
    if a.playlist.read_bytes()!=raw:
        raise ValueError("Playlist changed during review")

if __name__=="__main__":
    main()
