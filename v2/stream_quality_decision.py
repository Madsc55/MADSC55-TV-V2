"""Rank independently verified streams without changing production playlists."""
import re
import math
import unicodedata
from collections import Counter, defaultdict


def normalize(value):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", str(value or "")).casefold()))


def positive_int(value):
    return value if type(value) is int and value > 0 else 0


def measured_resolution_label(width, height):
    """Recognize known measured rasters without guessing from a channel name."""
    if type(width) is not int or type(height) is not int:
        return None
    return {
        (3840, 2160): "4K UHD",
        (2560, 1440): "1440P QHD",
        (1920, 1080): "1080P FHD",
        (1280, 720): "720P HD",
        (720, 576): "576P SD",
        (704, 576): "576P SD",
        (768, 576): "576P SD",
        (640, 480): "480P SD",
        (704, 480): "480P SD",
        (720, 480): "480P SD",
        (854, 480): "480P SD",
    }.get((width, height))


def decide(rows):
    """Require verified decoded AV and independent observed identity.
    
    observed_channel_id must come from reviewed broadcast evidence, not the
    playlist name, EPG metadata, or the candidate's declared identity.
    Rank by measured height, width, then video bitrate in bits per second.
    """
    groups = defaultdict(list)
    decisions = []
    for row in rows:
        expected = normalize(row.get("channel_id"))
        observed = normalize(row.get("observed_channel_id"))
        verified = row.get("identity_evidence_verified") is True
        av = row.get("decoded_video") is True and row.get("decoded_audio") is True
        height = positive_int(row.get("height"))
        width = positive_int(row.get("width"))
        bitrate = positive_int(row.get("video_bitrate"))
        digest = row.get("url_sha256", "")
        valid_digest = isinstance(digest, str) and re.fullmatch(r"[a-f0-9]{64}", digest)
        status = "IDENTITY_REVIEW_REQUIRED"
        if verified and expected and observed and expected != observed:
            status = "IDENTITY_MISMATCH"
        elif verified and expected and expected == observed:
            status = "ELIGIBLE" if av and height and width and bitrate and valid_digest else "INSUFFICIENT_MEASUREMENTS"
        startup = row.get("startup_seconds")
        startup = float(startup) if type(startup) in (int,float) and math.isfinite(startup) and startup >= 0 else None
        result = {"startup_seconds": startup, "channel_id": row.get("channel_id"), "url_sha256": digest if valid_digest else None,
                  "height": height, "width": width, "video_bitrate": bitrate,
                  "resolution_label": measured_resolution_label(width, height) if status == "ELIGIBLE" else None,
                  "status": status, "selected": False}
        decisions.append(result)
        if status == "ELIGIBLE":
            groups[expected].append(result)
    for candidates in groups.values():
        best = min(candidates, key=lambda x: (-x["height"], -x["width"], -x["video_bitrate"], x["startup_seconds"] if x["startup_seconds"] is not None else float("inf"), x["url_sha256"]))
        best["selected"] = True
    return {"policy": "READ_ONLY_REVIEW_NO_PLAYLIST_MUTATION", "decisions": decisions}


def decide_package2(rows):
    """Strict, read-only ranking of independently reviewed, target-scope rows.

    Inputs must carry explicit evidence; absence is not a clean observation.
    An observed defect excludes a candidate, not its URL or archive record.
    No publication, deletion, or continuous-playback acceptance is implied.
    """
    defects = {"BLACK_INTERVAL", "FREEZE_INTERVAL", "SILENCE_INTERVAL"}
    output = []
    groups = defaultdict(list)
    for row in rows:
        expected = row.get("channel_id")
        observed = row.get("observed_channel_id")
        result = decide([row])["decisions"][0]
        result["selected"] = False
        flags = row.get("quality_flags")
        fps = row.get("fps")
        valid_fps = (type(fps) in (int, float) and math.isfinite(fps)
                     and 1 <= fps <= 240)
        if isinstance(flags, list) and any(isinstance(f, str) and f in defects for f in flags):
            result["status"] = "DEFECT_OBSERVED"
        elif row.get("target_scope_verified") is not True:
            result["status"] = "SCOPE_REVIEW_REQUIRED"
        elif (not isinstance(expected, str) or not expected.strip()
              or not isinstance(observed, str) or not observed.strip()):
            result["status"] = "IDENTITY_REVIEW_REQUIRED"
        elif row.get("identity_evidence_verified") is True and expected != observed:
            result["status"] = "IDENTITY_MISMATCH"
            result["resolution_label"] = None
        elif row.get("program_number") is not None or row.get("multiprogram") is True:
            result["status"] = "PROGRAM_OUT_OF_SCOPE"
        elif result["status"] != "ELIGIBLE":
            pass
        elif (flags != [] or row.get("two_distinct_full_quality_samples_verified") is not True
              or not valid_fps or not result["resolution_label"]
              or row.get("bitrate_method") != "video_packet_bytes_per_observed_second"):
            result["status"] = "QUALITY_REVIEW_REQUIRED"
        elif (row.get("turkish_audio_verified") is not True
              or row.get("turkish_subtitle_status") not in ("VERIFIED", "ABSENT_VERIFIED")
              or row.get("publisher_logo_match_verified") is not True):
            result["status"] = "LANGUAGE_OR_LOGO_REVIEW_REQUIRED"
        result["fps"] = fps if valid_fps else None
        output.append(result)
        if result["status"] == "ELIGIBLE":
            groups[expected].append(result)
    # A repeated URL is not an independent alternative. Any unresolved
    # program-level exception stays outside this single-program review.
    counts = Counter(row["url_sha256"] for group in groups.values() for row in group)
    for group in groups.values():
        for row in group:
            if counts[row["url_sha256"]] > 1:
                row["status"] = "URL_IDENTITY_REVIEW_REQUIRED"
        eligible = [row for row in group if row["status"] == "ELIGIBLE"]
        if not eligible:
            continue
        winner = min(eligible, key=lambda x: (-x["height"], -x["width"],
                     -x["video_bitrate"], -x["fps"],
                     x["startup_seconds"] if x["startup_seconds"] is not None else float("inf"),
                     x["url_sha256"]))
        winner["selected"] = True
    return {"policy": "PACKAGE2_READ_ONLY_REVIEW", "decisions": output,
            "publication_authorized": False, "playlist_modified": False,
            "continuous_playback_verified": False}


def quality_identity_plan(rows):
    """Read-only quality and display metadata plan from reviewed measurements.

    This consumes evidence, not raw AV; it never infers speech or defects from
    a title, absent measurements, a catalogue logo or a playback URL.
    """
    from urllib.parse import urlsplit
    prepared = []
    for row in rows:
        item = dict(row)
        samples = row.get("quality_samples")
        flags = row.get("quality_flags")
        verified = isinstance(samples,list) and len(samples)>=2
        derived = set()
        seen = set()
        if verified:
            for sample in samples:
                if not isinstance(sample,dict):
                    verified=False
                    break
                sample_id=sample.get("sample_sha256")
                if not isinstance(sample_id,str) or not re.fullmatch(r"[a-f0-9]{64}",sample_id) or sample_id in seen:
                    verified=False
                    break
                seen.add(sample_id)
                duration=sample.get("observed_seconds")
                if type(duration) not in (int,float) or not math.isfinite(duration) or duration<5:
                    verified=False
                    break
                for field,flag in (("black_seconds","BLACK_INTERVAL"),("freeze_seconds","FREEZE_INTERVAL"),("silence_seconds","SILENCE_INTERVAL")):
                    value=sample.get(field)
                    if type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=duration:
                        verified=False
                        break
                    if value>=2:
                        derived.add(flag)
        if isinstance(flags,list):
            derived.update(f for f in flags if isinstance(f,str))
        item["quality_flags"]=sorted(derived) if verified or derived else None
        item["two_distinct_full_quality_samples_verified"]=verified and row.get("two_distinct_full_quality_samples_verified") is True
        item["turkish_audio_verified"]=row.get("turkish_audio_verified") is True and row.get("decoded_speech_language")=="tr" and row.get("speech_language_evidence_verified") is True
        name=row.get("publisher_channel_name")
        logo=row.get("publisher_logo_url")
        parsed=urlsplit(logo) if isinstance(logo,str) else None
        logo_ok=bool(parsed and parsed.scheme=="https" and parsed.hostname and not parsed.username and not parsed.password and not any(c.isspace() for c in logo))
        name_ok=bool(isinstance(name,str) and name.strip() and not any(ord(c)<32 or c in '"<>' for c in name))
        digest=row.get("publisher_logo_sha256")
        item["publisher_logo_match_verified"]=bool(row.get("publisher_logo_match_verified") is True and row.get("publisher_identity_verified") is True and logo_ok and name_ok and isinstance(digest,str) and re.fullmatch(r"[a-f0-9]{64}",digest))
        prepared.append(item)
    result=decide_package2(prepared)
    # Resolution first, then FPS, bitrate and startup latency. Only eligible
    # candidates compete; preserve all other records, including alternatives.
    groups=defaultdict(list)
    for decision,item in zip(result["decisions"],prepared):
        decision["selected"]=False
        decision["display_name_proposal"]=None
        decision["logo_sha256_proposal"]=None
        decision["quality_rank"]=None
        if decision["status"]=="ELIGIBLE":
            name=item["publisher_channel_name"].strip().replace("i","İ").replace("ı","I").upper()
            height = decision["height"]
            label = "4K" if height >= 2160 else "FULL HD" if height >= 1080 else "HD" if height >= 720 else "SD"
            decision["display_name_proposal"]=name if name.endswith(" "+label) else name+" "+label
            decision["logo_sha256_proposal"]=item["publisher_logo_sha256"]
            groups[decision["channel_id"]].append(decision)
    for group in groups.values():
        ranked=sorted(group,key=lambda r:(-r["height"],-r["width"],-r["fps"],-r["video_bitrate"],r["startup_seconds"] if r["startup_seconds"] is not None else float("inf"),r["url_sha256"]))
        for index,row in enumerate(ranked,1):
            row["quality_rank"]=index
            row["selected"]=index==1
    result.update(policy="QUALITY_IDENTITY_READ_ONLY_PLAN",deleted=0,device_verified=False)
    return result
