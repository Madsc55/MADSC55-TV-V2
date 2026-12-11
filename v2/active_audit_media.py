"""Read-only local observations from exact bounded MPEG-TS bytes."""
import subprocess
from v2.yedekler_quality_review import quality
from v2.stage2_unified_runner import local_measurement, language_tracks
from v2.turkish_webvtt_evidence import independent_subtitle_review
from v2.package8_media_quality import language_observations
from v2.playlist_parts_manager import checksum

def observe_sample(data, programs, exe, model, classifier, *, runner=subprocess.run,
                   measure=local_measurement, languages=language_tracks, quality_probe=quality):
    if not 0 < len(data) <= 3_000_000:
        raise ValueError("Invalid bounded sample")
    def local(sample):
        out = {"sample_sha256":checksum(sample), "measurements":{}, "speech":{},
               "subtitle":{}, "subtitle_independent_review":{"subtitle_language_verified":False}}
        try:
            out["measurements"]=measure(sample,"mpegts")
        except Exception:
            out["measurement_status"]="UNAVAILABLE"
        try:
            out["sample_quality"] = quality_probe(sample, "mpegts", exe)
        except (OSError, ValueError, subprocess.SubprocessError):
            out["sample_quality"] = {"status": "UNAVAILABLE"}
        try:
            tracks=languages(sample,"mpegts",exe,model)
            capture=dict(capture_status="CAPTURED",sample_sha256=checksum(sample),
                         asr_tracks=tracks.get("asr_tracks",[]),webvtt_tracks=tracks.get("webvtt_tracks",[]))
            out["speech"]=language_observations([capture])
            out["asr_tracks"]=capture["asr_tracks"]
            out["subtitle"]=capture["webvtt_tracks"]
        except Exception:
            out["language_status"]="UNAVAILABLE"
        # Independent classification uses decoded cues; retain verdicts, never raw text.
        if classifier is not None:
            reviews=[]
            for index in range(4):
                try:
                    p=runner([str(exe),"-nostdin","-hide_banner","-loglevel","error",
                              "-protocol_whitelist","pipe","-f","mpegts","-i","pipe:0",
                              "-map",f"0:s:{index}","-t","60","-c:s","webvtt","-f","webvtt","pipe:1"],
                             input=sample,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30,check=False)
                    if p.returncode or not 0<len(p.stdout)<=262144:
                        continue
                    verdict=independent_subtitle_review([p.stdout.decode("utf-8")],classifier)
                    reviews.append(dict(track_index=index,**verdict))
                except Exception:
                    continue
            out["subtitle_independent_review"]={"tracks":reviews,"subtitle_language_verified":False,
                "status":"SINGLE_CAPTURE_REVIEW_ONLY"}
        return out
    if len(programs)>1:
        observations=[]
        for program in programs[:16]:
            n=program["program_number"]
            try:
                if type(n) is not int or not 1<=n<=65535:
                    continue
                p=runner([str(exe),"-nostdin","-hide_banner","-loglevel","error",
                          "-protocol_whitelist","pipe","-f","mpegts","-i","pipe:0",
                          "-map",f"0:p:{n}","-c","copy","-f","mpegts","pipe:1"],
                         input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30,check=False)
                if p.returncode or not 0<len(p.stdout)<=6_000_000:
                    continue
                observations.append(dict(program_number=n,**local(p.stdout)))
            except Exception:
                continue
        return {"status":"PROGRAM_SCOPED","programs":observations}
    return {"status":"SAMPLE_OBSERVED","sample":local(data)}
