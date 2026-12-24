#!/usr/bin/env python3
"""Read-only bounded Stage 2 orchestration. Evidence is not automatic acceptance."""
import argparse
import os
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import re
import time
import urllib.error

from v2.playlist_parts_manager import PLAYLIST, ROOT
from v2.discovery_34_live_contract import probe_queries
from v2.federated_m3u_source_discovery import discover_provider
from v2.official_sites_discovery import discover_target_sites
from v2.stage1_metadata_refresh import fetch
from v2.nonforeign_fresh_full import inventory, review
from v2.yedekler_quality_review import get_quality_decoder
from v2.stream_quality_decision import decide
from v2.stage2_subtitle_rendition import observe_rendition

TASKS = ("B01","B03","B04","B05","B06","B07","B10","B11","B19","B24",
         "B25","B26","B27","B28","B29","B30")
PIN = "68fcad6bdcde53fffb25de32cefbecb7758986dfd3fd866b9928084012ba5d92"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def result(status, **details):
    return {"status":status, **details}

def command(module, relative, timeout, args=()):
    """Run existing adapter in a disposable checkout copy, not the live tree."""
    import shutil
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        shutil.copytree(ROOT/"v2",root/"v2",ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(PLAYLIST,root/PLAYLIST.name)
        target=root/relative
        target.unlink(missing_ok=True)
        run=subprocess.run([sys.executable,str(root/"v2"/module),*args],cwd=root,
                           stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                           timeout=timeout,check=False)
        if not target.is_file() or target.stat().st_size>30_000_000:
            return result("INCOMPLETE",exit_code=run.returncode)
        doc=json.loads(target.read_text())
        # Never publish raw candidate stream addresses, credentials or provider stderr.
        counts={k:v for k,v in doc.items() if type(v) in (int,bool)}
        return result("OBSERVED" if run.returncode==0 else "INCOMPLETE",
                      exit_code=run.returncode,counts=counts,report_sha256=digest(target.read_bytes()))

def gist_first():
    from v2.github_source_discovery import discover_gists
    found, errors, checked = discover_gists()
    return result("OBSERVED" if checked and not errors else "INCOMPLETE",
                  gists_checked=checked, gist_sources_found=len(found),
                  gist_errors=len(errors),
                  github_api_rate_limited=any(e.get("error") == "RATE_LIMITED" and "gist_page" in e
                                             for e in errors),
                  failure_reasons=dict(Counter(e.get("error", "UNKNOWN") for e in errors)))

def youtube_live(search=None, verify=None):
    from v2.youtube_discovery import search as default_search, verify_detailed
    search, verify = search or default_search, verify or verify_detailed
    candidates, errors = {}, 0
    for term in ("TRT haber canlı yayın resmi", "Azərbaycan TV canlı yayım rəsmi",
                 "Türkmenistan Kazakistan Özbekistan Kırgızistan canlı TV"):
        rows, error = search(term)
        errors += bool(error)
        for row in rows:
            candidates[row["video_id"]] = row
    statuses, reasons = Counter(), Counter()
    for row in list(candidates.values())[:30]:
        status, reason = verify(row)
        # Do not retry sign-in, access denial or throttling with alternative endpoints.
        statuses[status] += 1
        if reason:
            reasons[reason]+=1
        if reason == "UPSTREAM_RATE_LIMITED":
            break
    live = statuses["LIVE_METADATA_VERIFIED"]
    return result("OBSERVED" if live else "INCOMPLETE", candidates=len(candidates),
                  checked=sum(statuses.values()), live_verified=live,
                  search_errors=errors, statuses=dict(statuses), failure_reasons=dict(reasons),
                  official_identity_verified=0)

def codeberg_raw_fallback(read=fetch, discovered=()):
    """Only configured public raw sources, no guessed URLs or rate-limit bypass."""
    from urllib.parse import urlsplit
    from v2.discover import entries
    config=json.loads((ROOT/"v2/config/sources.json").read_text())
    urls=[]
    for row in [*config.get("sources",[]), *discovered]:
        url=row.get("url","")
        p=urlsplit(url)
        if p.scheme=="https" and p.hostname=="codeberg.org" and "/raw/branch/" in p.path:
            urls.append(url)
    found=0
    checks=[]
    for url in list(dict.fromkeys(urls))[:8]:
        try:
            data=read(url,2_000_000)
            count=len(list(entries(data.decode("utf-8-sig"))))
            if count:
                found+=1
                checks.append({"source_sha256":digest(url.encode()),"content_sha256":digest(data),"entries":count})
        except Exception:
            continue
    return {"configured_raw_sources":len(urls),"parsed_raw_sources":found,"evidence":checks}

def github_evidence(token):
    """Scope the read-only credential to GitHub discovery, not media or other providers."""
    previous=os.environ.get("GITHUB_TOKEN")
    os.environ["GITHUB_TOKEN"]=token
    try:
        evidence=guard(gist_first)
        if evidence.get("github_api_rate_limited"):
            evidence["repository_search"] = result("DEFERRED_PROVIDER_CIRCUIT_OPEN")
            evidence["repository_fallback_observed"] = False
            return evidence
        repo=guard(lambda:command("github_source_discovery.py","v2/reports/github-source-discovery.json",360,("--skip-gists",)))
        evidence["repository_search"]=repo
        evidence["repository_fallback_observed"]=repo.get("counts",{}).get("sources_found",0)>0
        if repo["status"]!="OBSERVED" or evidence.get("status")!="OBSERVED":
            evidence["status"]="INCOMPLETE"
        return evidence
    finally:
        if previous is None:
            os.environ.pop("GITHUB_TOKEN", None)
        else:
            os.environ["GITHUB_TOKEN"]=previous

def sources(candidate_sink=None):
    token=os.environ.pop("STAGE2_GITHUB_READ_TOKEN", "")
    out={}
    if candidate_sink is None:
        out["B01"]=guard(lambda:command("public_source_audit.py","v2/reports/public-source-audit.json",240))
    else:
        def collect():
            from v2.public_source_audit import inspect
            config=json.loads((ROOT/"v2/config/sources.json").read_text())["sources"]
            with ThreadPoolExecutor(max_workers=10) as pool:
                rows=list(pool.map(inspect,config))
            from v2.stage1_metadata_refresh import playlist_rows
            urls=set().union(*(set(x["candidate_urls"]) for x in rows if x["status"]=="ok"))
            candidate_sink(urls)
            main_urls={r["url"] for r in playlist_rows(PLAYLIST.read_bytes()) if r.get("url")}
            if not main_urls:
                raise ValueError("Protected playlist reference empty")
            ok=sum(x["status"]=="ok" for x in rows)
            return result("OBSERVED" if ok else "INCOMPLETE",counts={"sources_ok":ok,"sources_configured":len(rows),
                "sources_failed":len(rows)-ok,"unique_candidate_urls_across_sources":len(urls),
                "candidate_urls_already_in_main":len(urls & main_urls),
                "new_candidate_urls_not_in_main_unverified":len(urls-main_urls)})
        out["B01"]=guard(collect)
    out["B03"]=github_evidence(token)
    codeberg_discovered=[]
    for task,provider in (("B04","gitlab"),("B05","codeberg")):
        def federated(p=provider):
            d=discover_provider(p,queries=("turkish-iptv","azerbaijan iptv","turkmenistan iptv","kazakhstan iptv","uzbekistan iptv","kyrgyzstan iptv","kktc iptv"))
            if p=="codeberg":
                codeberg_discovered.extend(d.get("sources",[]))
            # Existing adapter applies Retry-After, bounded exponential delay
            # and provider-wide circuit breaker; do not retry an open circuit.
            
            return result("OBSERVED" if d["status"]=="ok" else "INCOMPLETE",
                          projects=d["projects_discovered"],sources=d["sources_found"],
                          rate_limited=bool(d.get("rate_limited")),
                          queries_checked=d.get("queries_checked",0), queries_skipped=d.get("queries_skipped",0),
                          failure_reasons=dict(Counter(
                              [row["reason"] for row in d.get("query_results",[]) if row["status"]!="ok"]
                              + [row["error"] for row in d.get("errors",[])])))
        out[task]=guard(federated)
        if provider=="codeberg":
            if not out[task].get("rate_limited"):
                out[task]["raw_fallback"]=guard(lambda:codeberg_raw_fallback(discovered=codeberg_discovered))
            else:
                out[task]["raw_fallback"]={"status":"DEFERRED_PROVIDER_CIRCUIT_OPEN"}
            out[task]["alternative_discovery"]= {"provider":"configured_public_sources",
                "status":"UNVERIFIED_CANDIDATES_ONLY",
                "candidate_count":out["B01"].get("counts",{}).get("new_candidate_urls_not_in_main_unverified",0)}
    out["B06"]=guard(youtube_live)
    def directory():
        rows=discover_target_sites(read=fetch)
        return result("DIRECTORY_ONLY",worldwide=len(rows),
                      country_counts=dict(Counter(r["country"] for r in rows)))
    out["B07"]=guard(directory)
    out["B11"]=dict(out["B07"])
    def archive():
        # Fixed endpoint and query, metadata only; no archive stream extraction.
        import urllib.request
        from v2.discovery_34 import _NoRedirect, fetch_with_retry
        url="https://archive.org/advancedsearch.php?"+urlencode(
            {"q":"mediatype:movies AND (Turkish television OR Azerbaijan television)",
             "fl[]":"identifier","rows":20,"page":1,"output":"json"})
        def get(u):
            with urllib.request.build_opener(_NoRedirect).open(u,timeout=15) as res:
                data=res.read(1_000_001)
            if len(data)>1_000_000:
                raise ValueError("archive limit")
            return json.loads(data)
        d=fetch_with_retry(url,fetch=get)["response"]
        return result("DIRECTORY_ONLY",records=len(d["docs"]),total=d["numFound"])
    out["B10"]=guard(archive)
    return out

def guard(fn):
    try:
        return fn()
    except Exception as exc:
        return result("INCOMPLETE",error=type(exc).__name__)

HISTORY_SHA="dbdbdc6d1d19d343bdb1b7693649c83537d8ba40e9a6da7ad13e8374102ad99d"
HISTORY_PLAYLIST="265f368758e75c5b18bc1b936a9792fef36528ba486288ddb35e4e7e23775ecf"

def verify_history_digest(data, expected_sha=HISTORY_SHA):
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha):
        raise ValueError("invalid historical checksum format")
    if digest(data)!=expected_sha:
        raise ValueError("unreviewed historical report")

def history_urls(data, expected_sha=HISTORY_SHA):
    verify_history_digest(data, expected_sha)
    doc=json.loads(data)
    if not doc.get("complete") or doc.get("playlist_sha256")!=HISTORY_PLAYLIST or doc.get("total")!=1562 or len(doc["results"])!=1562:
        raise ValueError("incomplete historical coverage")
    return {r["url_sha256"] for r in doc["results"]
            if r.get("classification") in ("AV_60S_VERIFIED","AV_60S_LATE_START_VERIFIED")
            and len(r.get("rounds",[]))==3
            and all(x.get("healthy_60s") is True for x in r["rounds"])}

def select_media(raw, historical, limit):
    from v2.playlist_parts_manager import split_records
    from v2.nonforeign_fresh_full import turkic_hint
    blocks=split_records(raw)[1]
    pool=[]
    for row in inventory(raw,"nonforeign"):
        if "YEDEKLER" in row["category"].upper() or "ARŞİV" in row["category"].upper() or not row["url"]:
            continue
        block=blocks[row["position"]-1]
        if row["url_sha256"] not in historical:
            continue
        head=block.splitlines()[0].decode("utf-8",errors="replace")
        priority=(turkic_hint(block)=="Belirsiz/diğer",
                  not bool(re.search(r"(?i)QHD|1440P|ALTYAZ|SUBTITLE|WEBVTT",head)),
                  row["position"])
        pool.append((priority,row))
    # Prefer different channel names, not repeated favorite copies of a URL.
    selected=[]; seen=set()
    for _,row in sorted(pool,key=lambda p:p[0]):
        if row["url_sha256"] not in seen:
            selected.append(row); seen.add(row["url_sha256"])
        if len(selected)>=limit:
            break
    return selected

def packet_video_bitrate(packets):
    """Elementary video packet bytes over observed DTS span, not container bitrate."""
    import math
    valid=[]
    for p in packets:
        try:
            t=float(p["dts_time"]); size=int(p["size"]); duration=float(p.get("duration_time",0))
            if math.isfinite(t) and math.isfinite(duration) and size>0 and 0<=duration<=2:
                valid.append((t,size,duration))
        except (ValueError,TypeError,KeyError):
            continue
    if len(valid)<2:
        return 0
    span=max(t+d for t,s,d in valid)-min(t for t,s,d in valid)
    if not 10<=span<=120:
        return 0
    return int(sum(s for t,s,d in valid)*8/span)

def local_measurement(data,fmt):
    """Measure only bytes already retrieved by the existing safe decoder."""
    proc=subprocess.run(["/usr/bin/ffprobe","-v","error","-protocol_whitelist","pipe",
        "-f",fmt,"-show_streams","-of","json","pipe:0"],input=data,
        stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30,check=False)
    if proc.returncode or len(proc.stdout)>1_000_000:
        return {}
    streams=json.loads(proc.stdout).get("streams",[])
    v=next((x for x in streams if x.get("codec_type")=="video"),{})
    def positive(value):
        try:
            return max(0,int(value))
        except (ValueError,TypeError):
            return 0
    bitrate=positive(v.get("bit_rate"))
    method="stream_reported" if bitrate else "unavailable"
    if not bitrate and v:
        packet=subprocess.run(["/usr/bin/ffprobe","-v","error","-protocol_whitelist","pipe",
            "-f",fmt,"-select_streams","v:0","-show_packets","-show_entries",
            "packet=dts_time,duration_time,size","-of","json","pipe:0"],input=data,
            stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30,check=False)
        if packet.returncode==0 and len(packet.stdout)<=8_000_000:
            bitrate=packet_video_bitrate(json.loads(packet.stdout).get("packets",[]))
            if bitrate:
                method="video_packet_bytes_per_observed_second"
    from fractions import Fraction
    try:
        fps = float(Fraction(v.get("avg_frame_rate", "0/1")))
        if not 0 < fps <= 240:
            fps = 0
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        fps = 0
    return {"width":positive(v.get("width")),"height":positive(v.get("height")),"fps":fps,
            "video_bitrate":bitrate,"bitrate_method":method,
            "subtitle_tracks":sum(x.get("codec_type")=="subtitle" for x in streams)}

def language_tracks(data,fmt,exe,model,runner=None,transcriber=None):
    """Independent local track analysis; one engine failure cannot erase others."""
    from v2.spoken_language_sample_review import transcribe_sample
    from v2.backup_text_evidence import inspect_text_observations
    from v2.turkish_webvtt_evidence import review_decoded_cues
    runner=runner or subprocess.run
    transcriber=transcriber or transcribe_sample
    def decode(args):
        return runner([str(exe),"-nostdin","-hide_banner","-loglevel","error",
            "-threads","1","-protocol_whitelist","pipe","-f",fmt,"-i","pipe:0",*args],
            input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=45,check=False)
    def asr(index=0):
        p=decode(["-map",f"0:a:{index}","-t","20","-ac","1","-ar","16000","-c:a","pcm_s16le","-f","s16le","pipe:1"])
        if p.returncode or not 16000<len(p.stdout)<=20*16000*2 or len(p.stdout)%2:
            return {"status":"AUDIO_UNAVAILABLE"}
        with tempfile.TemporaryDirectory() as work:
            wav=Path(work)/"sample.wav"
            # A non-seekable FFmpeg WAV pipe advertises unknown RIFF/data sizes.
            # Write bounded raw PCM into a seekable WAV with exact frame count.
            import wave
            with wave.open(str(wav),"wb") as audio:
                audio.setparams((1,2,16000,0,"NONE","not compressed"))
                audio.writeframes(p.stdout)
            return transcriber(wav,model)
    def ocr():
        p=decode(["-map","0:v:0","-frames:v","1","-vf","scale=640:-2","-f","image2pipe","-vcodec","png","pipe:1"])
        if p.returncode or not 0<len(p.stdout)<4000000:
            return {"status":"FRAME_UNAVAILABLE"}
        q=runner(["tesseract","stdin","stdout","-l","tur+eng"],input=p.stdout,
                 stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=25,check=False)
        text=q.stdout.decode("utf-8",errors="replace")[:4096].strip()
        if q.returncode or not any(c.isalpha() for c in text):
            return {"status":"NO_TEXT"}
        # Keep only matched catalogue labels, not the raw captured text.
        return {"status":"OCR_HINT",**inspect_text_observations([{"kind":"OCR","text":text}]),
                "_identity_text":text}
    def webvtt(index=0):
        p=decode(["-map",f"0:s:{index}","-t","60","-c:s","webvtt","-f","webvtt","pipe:1"])
        if p.returncode or not 0<len(p.stdout)<=262144:
            return {"status":"SUBTITLE_UNAVAILABLE"}
        return {"status":"DECODED_CUES",**review_decoded_cues(p.stdout.decode("utf-8",errors="replace"),"",60000)}
    out={}
    for key,fn in (("asr",asr),("ocr",ocr),("webvtt",webvtt)):
        try:
            out[key]=fn()
        except Exception as exc:
            # No exception messages: they may contain media identifiers.
            import traceback
            frames=traceback.extract_tb(exc.__traceback__)
            out[key]={"status":"SAMPLE_ERROR","error":type(exc).__name__,
                      "location":Path(frames[-1].filename).name+":"+str(frames[-1].lineno)}
    # Preserve the legacy primary observation and independently inspect a
    # bounded number of extra local tracks. Never pass a media URL to FFmpeg.
    for kind,fn in (("asr",asr),("webvtt",webvtt)):
        tracks=[dict(out[kind],track_index=0)]
        for index in range(1,4):
            try:
                observation=fn(index)
                tracks.append(dict(observation,track_index=index))
                if observation.get("status") in {"AUDIO_UNAVAILABLE","SUBTITLE_UNAVAILABLE"}:
                    break
            except Exception:
                tracks.append(dict(status="SAMPLE_ERROR",track_index=index))
        out[kind+"_tracks"]=tracks
    return out

def observe_local(data, fmt, exe, model, sampler=None, measure=None, identity_labels=()):
    """Analyze the exact bytes from the safe AV collector; never publish media."""
    if fmt not in ("mov","mpegts") or not 0<len(data)<=72*1024*1024:
        return {"capture_status":"INVALID_SAMPLE"}
    sampler,measure=sampler or language_tracks,measure or local_measurement
    with tempfile.TemporaryDirectory(prefix="stage2-media-") as work:
        path=Path(work)/("sample.mp4" if fmt=="mov" else "sample.ts")
        path.write_bytes(data)
        captured=path.read_bytes()
        value={"capture_status":"CAPTURED","sample_sha256":digest(captured),"sample_bytes":len(captured)}
        try:
            observation=sampler(captured,fmt,exe,model)
            if isinstance(observation,dict):
                value.update({k:dict(observation[k]) for k in ("asr","ocr","webvtt") if isinstance(observation.get(k),dict)})
                for k in ("asr_tracks","webvtt_tracks"):
                    if isinstance(observation.get(k),list):
                        value[k]=[dict(r) for r in observation[k][:4] if isinstance(r,dict)]
                if "ocr" in value:
                    text=value["ocr"].pop("_identity_text","")
                    value["ocr"]["catalogue_label_observed"]=broadcast_label_match(text,identity_labels)
        except Exception as exc:
            value["language_error"]=type(exc).__name__
        try:
            value["measurements"]=measure(captured,fmt)
        except Exception as exc:
            value["measurement_error"]=type(exc).__name__
        return value

def broadcast_label_match(text, labels):
    """Match a distinctive complete OCR line; never infer identity from language."""
    from v2.stream_quality_decision import normalize
    keys={normalize(x) for x in labels}
    keys={x for x in keys if len(x.replace(" ",""))>=5 and x not in {"haber","sport","canli","news","music","turkey"}}
    return bool(keys & {normalize(line) for line in text.splitlines()})


def catalogue_identity(row,index):
    from v2.stage1_metadata_refresh import directory_match,target_directory_channel
    match=directory_match({"url":row["url"],"tvg_id":row.get("tvg_id","")},index)
    if not match:
        return None
    cid,_,labels,_=match
    channels=index[0].get(cid.split("@",1)[0],[])
    if len(channels)!=1 or not target_directory_channel(channels[0]):
        return None
    # Reject ambiguous labels shared by other catalogue channels.
    from v2.stream_quality_decision import normalize
    other={normalize(label) for key,items in index[0].items() if key!=cid.split("@",1)[0]
           for item in items for label in [item.get("name"),*(item.get("alt_names") or [])] if isinstance(label,str)}
    return cid,{label for label in labels if normalize(label) not in other}


def corroborated_identity(row,catalogue):
    from v2.discovery_metadata_queue import positive_av
    if not catalogue or row.get("url_sha256") not in positive_av([row]):
        return {}
    cid,_=catalogue
    captures=[c for c in row.get("local_captures",[]) if isinstance(c,dict)
              and c.get("capture_status")=="CAPTURED"
              and isinstance(c.get("sample_sha256"),str)
              and re.fullmatch(r"[a-f0-9]{64}",c["sample_sha256"])]
    # Require two distinct decoded samples with observed exact station branding,
    # and positive target-language speech in at least one of those samples.
    branded={c["sample_sha256"] for c in captures if isinstance(c.get("ocr"),dict)
             and c["ocr"].get("catalogue_label_observed") is True}
    def valid_speech(c):
        a=c.get("asr")
        if not isinstance(a,dict):
            return False
        probability=a.get("language_probability")
        return (a.get("speech_detected") is True and
                a.get("detected_language") in {"tr","az","tk","kk","uz","ky","tur","aze","tuk","kaz","uzb","kir"}
                and type(probability) in (int,float) and math.isfinite(probability)
                and .8<=probability<=1)
    speech=any(c["sample_sha256"] in branded and valid_speech(c) for c in captures)
    if len(branded)<2 or not speech:
        return {}
    return {"channel_id":cid,"observed_channel_id":cid,"identity_evidence_verified":True,
            "identity_basis":"EXACT_CATALOGUE_URL_AND_REPEATED_DECODED_BRANDING_AND_ASR",
            "publisher_url_confirmed":False,"branding_samples":len(branded)}


def bounded_acceptance(report,metadata_complete):
    """Accept bounded observation, not provider access or production publication."""
    tasks=report["tasks"]
    counts=tasks["B01"].get("counts",{})
    sources_ok=counts.get("sources_ok",0)
    optional=set()
    if sources_ok>0 and counts.get("unique_candidate_urls_across_sources",0)>0:
        if tasks["B03"].get("failure_reasons",{}).get("HTTP_403",0)>0:
            optional.add("B03")
        if tasks["B05"].get("rate_limited") is True:
            optional.add("B05")
        reasons=tasks["B06"].get("failure_reasons",{})
        if reasons and set(reasons)<={"SIGN_IN_REQUIRED","METADATA_TIMEOUT","UPSTREAM_RATE_LIMITED"}:
            optional.add("B06")
    if report["fallback_evidence"]["webvtt_optional_for_media_observation"]:
        optional.add("B28")
    blocked=[k for k,v in tasks.items() if v["status"]=="INCOMPLETE" and k not in optional]
    return {"deferred_provider_tasks":sorted(optional & {"B03","B05","B06"}),
            "blocking_tasks":blocked,"metadata_complete":metadata_complete,
            "bounded_observation_accepted":not blocked and not report["media_error"] and metadata_complete,
            "production_accepted":False}


def publisher_identity(row,index,read=fetch):
    """Exact directory URL and independent HTTPS publisher page corroboration."""
    from v2.stage1_metadata_refresh import directory_match,PublisherPage,normalized_label
    match=directory_match({"url":row["url"],"tvg_id":row.get("tvg_id","")},index)
    if not match:
        return {}
    expected,site,labels,_=match
    payload=read(site,2_000_000,6)
    page=PublisherPage(site)
    page.feed(payload.decode("utf-8",errors="strict"))
    if not {normalized_label(x) for x in labels}.intersection(normalized_label(x) for x in page.labels) or row["url"] not in page.streams:
        return {}
    return {"channel_id":expected,"observed_channel_id":expected,
            "publisher_page_sha256":digest(payload),"publisher_url_confirmed":True,
            "publisher_domain":__import__("urllib.parse",fromlist=["urlsplit"]).urlsplit(site).hostname,
            "identity_basis":"EXACT_DIRECTORY_URL_AND_PUBLISHER_PAGE",
            "identity_evidence_verified":False}

def subtitle_candidates(raw,historical,limit=24,observe=observe_rendition):
    """Probe only existing historically healthy, nonarchive channels; no synthetic cues."""
    from v2.discovery_metadata_queue import sha
    candidates=select_media(raw,historical,limit)
    for row in candidates:
        try:
            evidence=observe(row["url"])
        except Exception:
            continue
        if evidence.get("status")=="CUES_OBSERVED" and evidence.get("cue_count",0)>0:
            return {"url_sha256":sha(row["url"]),"subtitle_rendition":evidence,"rounds":[]}
    return None

def media(raw, model_dir, limit, historical):
    selected=select_media(raw,historical,limit)
    if not selected:
        raise ValueError("no previously verified eligible stream in current main categories")
    exe=get_quality_decoder()
    if not exe or model_dir is None:
        raise ValueError("decoder and pinned model required")
    from faster_whisper import WhisperModel
    from v2.stage1_metadata_refresh import directory_index
    model=WhisperModel(str(model_dir),device="cpu",compute_type="int8",local_files_only=True)
    try:
        index=directory_index(json.loads(fetch("https://iptv-org.github.io/api/channels.json",25_000_000)),
                              json.loads(fetch("https://iptv-org.github.io/api/streams.json",25_000_000)),[])
    except Exception:
        index=None
    # Prefer independently corroborated official HLS already present in the
    # reviewed AV inventory. Never turn directory hints into admission evidence.
    if index is not None:
        from urllib.parse import urlsplit
        from v2.stage1_metadata_refresh import directory_match,target_directory_channel
        preferred=[]
        for row in select_media(raw,historical,24)[:12]:
            try:
                if not urlsplit(row["url"]).path.lower().endswith(".m3u8"):
                    continue
                match=directory_match({"url":row["url"],"tvg_id":row.get("tvg_id","")},index)
                if not match:
                    continue
                channels=index[0].get(match[0].split("@",1)[0],[])
                if len(channels)!=1 or not target_directory_channel(channels[0]):
                    continue
                if publisher_identity(row,index).get("publisher_url_confirmed") is True:
                    preferred.append(row)
                    if len(preferred)>=limit:
                        break
            except Exception:
                continue
        seen={row["url_sha256"] for row in preferred}
        selected=(preferred+[row for row in selected if row["url_sha256"] not in seen])[:limit]
    records=[]
    # Keep every failed attempt in the receipt. Try a bounded reserve pool
    # instead of treating a transiently inaccessible first choice as coverage.
    reserve=select_media(raw,historical,min(24,limit*3))
    seen={r["url_sha256"] for r in selected}
    selected=selected+[r for r in reserve if r["url_sha256"] not in seen]
    for row in selected:
        if sum(r.get("healthy_rounds")==3 for r in records)>=limit:
            break
        captures=[]
        catalogue=catalogue_identity(row,index) if index is not None else None
        def observe(data,fmt):
            value=observe_local(data,fmt,exe,model,identity_labels=catalogue[1] if catalogue else ())
            captures.append(value)
            return value
        observed=review(row,exe,historical,observe)
        observed["red_eligible"]=False
        observed["local_captures"]=captures
        if index is not None:
            try:
                observed["publisher_identity"]=publisher_identity(row,index)
            except Exception as exc:
                observed["publisher_identity"]={"error":type(exc).__name__}
        identity=corroborated_identity(observed,catalogue)
        if identity:
            observed["publisher_identity"]={**observed.get("publisher_identity",{}),**identity}
        try:
            observed["subtitle_rendition"] = observe_rendition(row["url"])
        except Exception as exc:
            observed["subtitle_rendition"] = {"status": "READ_ERROR", "error": type(exc).__name__}
        records.append(observed)
    if not any(r.get("subtitle_rendition",{}).get("cue_count",0)>0 for r in records):
        extra=subtitle_candidates(raw,historical)
        if extra is not None:
            records.append(extra)
    return records

def summarize_media(records):
    attempts=[e for r in records for rnd in r.get("rounds",[]) for e in rnd.get("evidence",[])]
    lang=[]
    for r in records:
        # Keep callback observations even when a downstream evidence adapter drops fields.
        if "local_captures" in r:
            lang.extend(r["local_captures"])
        else:
            lang.extend(e["language_review"] for rnd in r.get("rounds",[])
                        for e in rnd.get("evidence",[]) if isinstance(e.get("language_review"),dict))
    lang.extend({"webvtt": r["subtitle_rendition"]} for r in records if "subtitle_rendition" in r)
    av=sum(r.get("healthy_rounds")==3 for r in records)
    out={"B19":result("OBSERVED" if av else "INCOMPLETE",samples=sum(bool(r.get("rounds")) for r in records),three_round_av=av),
         "B24":result("OBSERVED" if attempts else "INCOMPLETE",attempts=len(attempts),
                     full_media=sum(e.get("full_sample") is True for e in attempts),
                     attempt_statuses=dict(Counter(str(e.get("status","UNSPECIFIED")) for e in attempts)),
                     quality_flags=dict(Counter(flag for e in attempts for flag in e.get("quality_flags",[]))),
                     captured_samples=sum(x.get("capture_status")=="CAPTURED" for x in lang),
                     language_errors=dict(Counter(x["language_error"] for x in lang if "language_error" in x))),
         "B25":result("PRESERVED",backup_scope_excluded=True),
         "B29":result("INDEPENDENT_IDENTITY_REQUIRED",verified=sum(r.get("publisher_identity",{}).get("identity_evidence_verified") is True for r in records),
                      publisher_corroborated=sum(r.get("publisher_identity",{}).get("publisher_url_confirmed") is True for r in records))}
    for task,key in (("B26","asr"),("B27","ocr"),("B28","webvtt")):
        values=[x[key] for x in lang if isinstance(x.get(key),dict)]
        if key=="asr":
            values=[v for v in values if v.get("speech_detected") is True]
        elif key=="ocr":
            values=[v for v in values if v.get("observations")]
        else:
            values=[v for v in values if v.get("cue_count",0)>0]
        out[task]=result("OBSERVED" if values else "INCOMPLETE",observations=len(values),
                         status_counts=dict(Counter(str(x.get("status","UNSPECIFIED")) for x in values)),
                         attempted_statuses=dict(Counter(str(x[key].get("status","UNSPECIFIED")) for x in lang if isinstance(x.get(key),dict))))
        diagnostics = Counter(
            (track["error"], track["location"])
            for capture in lang
            if isinstance(track := capture.get(key), dict)
            and track.get("status") == "SAMPLE_ERROR"
            and isinstance(track.get("error"), str)
            and isinstance(track.get("location"), str)
        )
        if diagnostics:
            out[task]["sample_errors"] = [
                {"error": error, "location": location, "count": count}
                for (error, location), count in sorted(diagnostics.items())
            ]
    # Publisher page corroboration alone is not decoded broadcast identity.
    # Preserve the verified-identity gate and provide non-production rankings.
    rows=[]
    for r in records:
        identity=r.get("publisher_identity",{})
        for rnd in r.get("rounds",[]):
            for e in rnd.get("evidence",[]):
                m=e.get("language_review",{}).get("measurements",{})
                if not isinstance(m,dict):
                    continue
                rows.append({**m,**identity,"url_sha256":r.get("url_sha256"),
                    "decoded_video":e.get("video") is True and e.get("full_sample") is True,
                    "decoded_audio":e.get("audio") is True and e.get("full_sample") is True,
                    "startup_seconds":e.get("startup_seconds")})
    ranked=decide(rows)
    candidates=[x for x in rows if x.get("decoded_video") and x.get("decoded_audio")
                and x.get("height",0)>0 and x.get("width",0)>0 and x.get("video_bitrate",0)>0
                and isinstance(x.get("startup_seconds"),(int,float))]
    candidates.sort(key=lambda x:(-x["height"],-x["width"],-x["video_bitrate"],x["startup_seconds"]))
    quality_preview=[{k:x[k] for k in ("height","width","video_bitrate","startup_seconds")} for x in candidates]
    out["B30"]=result("INDEPENDENT_IDENTITY_AND_MEASUREMENTS_REQUIRED",
                      selected=sum(x["selected"] for x in ranked["decisions"]),
                      selected_candidate=[x for x in ranked["decisions"] if x["selected"]],
                      unverified_quality_preview=quality_preview,
                      measured_samples=sum(bool(x.get("measurements",{}).get("height")) for x in lang),
                      measurements=[x["measurements"] for x in lang if x.get("measurements",{}).get("height")],
                      startup_seconds=[e["startup_seconds"] for e in attempts if e.get("startup_seconds") is not None])
    return out

def fallback_evidence(records, tasks):
    """Report alternatives independently; a blocked provider never becomes verified."""
    from v2.discovery_metadata_queue import positive_av
    healthy=positive_av(records)
    official=0
    language_av=0
    for row in records:
        if row.get("url_sha256") not in healthy:
            continue
        if row.get("publisher_identity",{}).get("publisher_url_confirmed") is True:
            official+=1
        captures=row.get("local_captures",[])
        if any(c.get("asr",{}).get("speech_detected") is True for c in captures) and any(c.get("ocr",{}).get("observations") for c in captures):
            language_av+=1
    return {"official_direct_av_observed":official,
            "same_stream_av_asr_ocr_observed":language_av,
            "webvtt_optional_for_media_observation":language_av>0 and tasks["B28"]["observations"]==0,
            "provider_acceptance_unchanged":True,
            "production_accepted":False}

def run(raw, source_fn, media_fn, output, mode, av_sink=None):
    if mode=="live":
        from v2.current_playlist_checkpoint import verify
        verify(raw)
    results=source_fn()
    media_error=None
    try:
        records=media_fn()
    except Exception as exc:
        records=[]
        media_error=type(exc).__name__
    if av_sink is not None:
        av_sink(records)
    results.update(summarize_media(records))
    if set(results)!=set(TASKS):
        raise ValueError("missing task evidence")
    report={"schema":1,"mode":mode,"created_utc":datetime.now(timezone.utc).isoformat(),
            "playlist_sha256":digest(raw),"tasks":results,"media_error":media_error,
            "playlist_modified":False,"production_accepted":False,
            "fallback_evidence":fallback_evidence(records,results)}
    output.mkdir(parents=True,exist_ok=False)
    (output/"stage2.json").write_text(json.dumps(report,indent=2)+"\n")
    md=["# Stage 2 evidence", "", "Mode: "+mode,"","| Task | Result |","|---|---|"]
    md.extend("| "+t+" | "+results[t]["status"]+" |" for t in TASKS)
    (output/"stage2.md").write_text("\n".join(md)+"\n")
    return report

def record_metadata_result(report, output, refresh):
    """Preserve independent evidence even when current EPG is unavailable; fail closed."""
    try:
        metadata=refresh()
        count=metadata["programmes"]
        complete=type(count) is int and count>0
        value={"status":"OBSERVED" if complete else "INCOMPLETE",
               "programmes":count,"feed_diagnostics":metadata.get("feed_diagnostics",{}),
               "guide_only_accepted_records":metadata.get("guide_only_accepted_records",0),
               "guide_only_accepted_ids":metadata.get("guide_only_accepted_ids",0),
               "publisher_verified_tvg_id_records":metadata.get("proposed_tvg_id_records",0),
               "published":metadata.get("published",False)}
    except Exception as exc:
        complete=False
        value={"status":"INCOMPLETE","error":type(exc).__name__}
    report["metadata_refresh"]=value
    (output/"stage2.json").write_text(json.dumps(report,indent=2)+"\n")
    with (output/"stage2.md").open("a") as md:
        md.write("\nMetadata refresh: "+value["status"]+"\n")
    return complete

def main():
    from v2.setup_scope_guard import require_setup_release
    require_setup_release("discovery")
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--model-dir",type=Path,required=True)
    p.add_argument("--limit",type=int,default=4,choices=range(1,7))
    p.add_argument("--history",type=Path,required=True)
    p.add_argument("--decision-bundle",type=Path)
    p.add_argument("--decision-playlist",type=Path)
    p.add_argument("--queue-output",type=Path)
    p.add_argument("--previous-queue",type=Path)
    p.add_argument("--metadata-output",type=Path)
    p.add_argument("--dedup-archive",type=Path)
    p.add_argument("--deleted-broken-archive",type=Path)
    a=p.parse_args()
    secret=os.environ.pop("V2_ARCHIVE_PASSPHRASE","")
    raw=PLAYLIST.read_bytes()
    historical=history_urls(a.history.read_bytes())
    candidates=set()
    fresh=[]
    if a.decision_bundle:
        from v2.discovery_metadata_queue import authenticated_history,queue_candidates,read_queue,write_queue
        from v2.stage1_metadata_refresh import playlist_rows
        if not (a.decision_playlist and a.queue_output and secret):
            raise ValueError("Authenticated queue inputs required")
        checkpoint,observations=authenticated_history(a.decision_bundle,a.decision_playlist.read_bytes(),secret)
        from v2.package_a_transaction import authenticated_blocks
        if not (a.deleted_broken_archive and a.dedup_archive):
            p.error("Both authenticated exclusion archives are required for an admission queue")
        archived=authenticated_blocks(a.deleted_broken_archive.read_bytes(), a.dedup_archive.read_bytes(), secret)
        previous=read_queue(a.previous_queue,secret) if a.previous_queue else []
        playlist_urls={r["url"] for r in playlist_rows(raw) if r.get("url")}
        def collect_and_save():
            results=sources(candidates.update)
            if results["B01"]["status"]!="OBSERVED":
                raise ValueError("Discovery incomplete; prior queue preserved")
            write_queue(a.queue_output,queue_candidates(candidates,playlist_urls,checkpoint,observations,previous,archived=archived),secret)
            return results
        source_fn=collect_and_save
    else:
        source_fn=sources
    report=run(raw,source_fn,lambda:media(raw,a.model_dir,a.limit,historical),a.output,"live",av_sink=fresh.extend)
    metadata_complete=True
    if a.metadata_output:
        from v2.stage1_metadata_refresh import run as refresh
        metadata_complete=record_metadata_result(report, a.output, lambda: refresh(
            a.metadata_output,10,a.history,fresh_av=fresh,require_programmes=False,
            match_display_names=True))
    if PLAYLIST.read_bytes()!=raw:
        raise RuntimeError("playlist changed")
    report["bounded_acceptance"]=bounded_acceptance(report,metadata_complete)
    (a.output/"stage2.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))
    if not report["bounded_acceptance"]["bounded_observation_accepted"]:
        raise SystemExit(1)

if __name__=="__main__":
    main()
