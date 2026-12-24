"""Package 8 bounded media review and lossless quality proposal planning.

No scheduler, relay deployment, archive deletion or automatic publication.
The caller supplies independently reviewed source/identity evidence and archives.
"""
import math
import re
from collections import defaultdict
from v2.playlist_parts_manager import checksum, split_records, category
from v2.channel_command_engine import record_url
from v2.shared_url_identity import normalized_url, url_hashes
from v2.owner_metadata_filter import target_channel, excluded_metadata, TURKISH_LANGUAGES, TARGET_LANGUAGES, TARGET
from v2.package_a_transaction import authenticated_blocks
from shared_url_safe_probe import owner_iptv_scope
from v2.owner_prefix_live import clear_hls_tree
from v2.nonforeign_fresh_full import review, red_eligible, RETRY_GAP
from v2.stage2_unified_runner import observe_local, corroborated_identity
from v2.stage2_subtitle_rendition import observe_rendition
from v2.stream_quality_decision import measured_resolution_label

HASH = re.compile(r"[a-f0-9]{64}")


def number(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def language_observations(captures, rendition=None):
    """Distinguish decoded speech, subtitle cues and unverified language hints.

    Evidence is observational only: never grants publisher identity, rights,
    playlist admission or deletion authority. Repeated samples count once.
    """
    speech = defaultdict(set)
    subtitle_samples = set()
    decoded_subtitle_samples=set()
    subtitle_text_hint_samples=set()
    decoded_subtitle_tracks=0
    decoded_subtitle_cues=0
    seen = set()
    for capture in captures:
        if not isinstance(capture, dict) or capture.get("capture_status") != "CAPTURED":
            continue
        digest = capture.get("sample_sha256")
        if not isinstance(digest, str) or not HASH.fullmatch(digest) or digest in seen:
            continue
        seen.add(digest)
        tracks = capture.get("asr_tracks")
        if not isinstance(tracks,list) or not tracks:
            tracks = [capture.get("asr")]
        for asr in tracks[:4]:
            if not isinstance(asr,dict):
                continue
            lang = asr.get("detected_language")
            probability = asr.get("language_probability")
            if (isinstance(lang, str) and lang.strip() and
                    asr.get("speech_detected") is True and number(probability)
                    and .8 <= probability <= 1):
                lang = lang.strip().casefold()
                if lang in TURKISH_LANGUAGES or lang == "tr-tr":
                    lang = "tr"
                speech[lang].add(digest)
        cues_tracks=capture.get("webvtt_tracks")
        if not isinstance(cues_tracks,list) or not cues_tracks:
            cues_tracks=[capture.get("webvtt")]
        for cues in cues_tracks[:4]:
            if (isinstance(cues,dict) and cues.get("status")=="DECODED_CUES"
                    and type(cues.get("cue_count")) is int and cues["cue_count"]>=0):
                decoded_subtitle_tracks+=1
                decoded_subtitle_cues+=cues["cue_count"]
                if cues["cue_count"]>0:
                    decoded_subtitle_samples.add(digest)
                    if cues.get("turkish_text_hint") is True:
                        subtitle_text_hint_samples.add(digest)
            if isinstance(cues,dict) and type(cues.get("cue_count")) is int and cues["cue_count"] > 0 and cues.get("tag_and_text_turkish_hint") is True:
                subtitle_samples.add(digest)
    if isinstance(rendition, dict):
        digest = rendition.get("segment_sha256")
        if (isinstance(digest, str) and HASH.fullmatch(digest)
                and rendition.get("status") == "CUES_OBSERVED"
                and type(rendition.get("cue_count")) is int and rendition["cue_count"] > 0
                and rendition.get("tag_and_text_turkish_hint") is True):
            subtitle_samples.add(digest)
    return {
        "speech_sample_counts": {lang: len(samples) for lang, samples in sorted(speech.items())},
        "turkish_speech_observed": bool(speech.get("tr")),
        "mixed_speech_observed": len(speech) > 1,
        "decoded_subtitle_track_observations":decoded_subtitle_tracks,
        "decoded_subtitle_cue_count":decoded_subtitle_cues,
        "decoded_subtitle_cue_samples":len(decoded_subtitle_samples),
        "turkish_decoded_subtitle_text_hint_samples":len(subtitle_text_hint_samples),
        "turkish_subtitle_cue_hint_samples": len(subtitle_samples),
        "turkish_subtitle_language_verified": False,
        "publication_authorized": False,
    }


def assess(row, captures, catalogue, *, historical_playable):
    """Only independent observations, never a resolution name or declared language."""
    rounds = row.get("rounds", [])
    result = {"url_sha256": row["url_sha256"], "status": "REVIEW_REQUIRED",
              "archive_eligible": False, "quality_label": None}
    if not isinstance(rounds, list) or len(rounds) != 3:
        return result
    # Reject incomplete or overlapping timing evidence before evaluating either
    # stable playback or irreversible archive eligibility.
    if not all(isinstance(r, dict) and number(r.get("started"))
               and number(r.get("finished")) and r["finished"] >= r["started"]
               and isinstance(r.get("evidence"), list)
               and all(isinstance(e, dict) and isinstance(e.get("status"), str)
                       and e["status"] for e in r["evidence"]) for r in rounds):
        return result
    if any(b["started"] - a["finished"] < RETRY_GAP for a,b in zip(rounds, rounds[1:])):
        return result
    if red_eligible(rounds, historical_playable):
        return dict(result, status="ARCHIVE_REVIEW_REQUIRED", archive_eligible=True)
    if not all(r.get("healthy_60s") is True and number(r.get("startup_seconds"))
               and r["startup_seconds"] <= 15 for r in rounds):
        return result
    if not all(any(e.get("full_sample") is True and e.get("video") is True
                   and e.get("audio") is True and e.get("decoder_returncode") == 0
                   and e.get("quality_flags") == [] and e.get("contiguous_timestamps") is True
                   and isinstance(e.get("av_timestamp_evidence"),dict)
                   and e["av_timestamp_evidence"].get("status")=="AV_TIMESTAMP_ALIGNED"
                   and number(e.get("video_seconds"))
                   and number(e.get("audio_seconds"))
                   and abs(e["video_seconds"] - e["audio_seconds"]) <= 1
                   for e in r.get("evidence", [])) for r in rounds):
        return result
    identity = corroborated_identity(dict(row, local_captures=captures), catalogue)
    if not identity.get("identity_evidence_verified"):
        return result
    languages = TARGET_LANGUAGES if row.get("country") in TARGET else TURKISH_LANGUAGES
    samples = [c for c in captures if isinstance(c,dict) and c.get("capture_status") == "CAPTURED"
               and isinstance(c.get("sample_sha256"), str) and HASH.fullmatch(c["sample_sha256"])]
    speech=[c.get("asr",{}) for c in samples]
    spoken=[a for a in speech if isinstance(a,dict) and a.get("speech_detected") is True
            and number(a.get("language_probability")) and .8<=a["language_probability"]<=1]
    if not spoken or any(a.get("detected_language") not in languages for a in spoken):
        return result
    if len({c["sample_sha256"] for c in samples}) < 3:
        return result
    metrics = [c.get("measurements", {}) for c in samples]
    if not all(all(number(m.get(k)) and m[k] > 0 for k in ("width","height","video_bitrate","fps"))
               and type(m["width"]) is int and type(m["height"]) is int for m in metrics):
        return result
    rasters = {(m["width"],m["height"]) for m in metrics}
    if len(rasters) != 1:
        return result
    width,height = next(iter(rasters))
    label = measured_resolution_label(width,height)
    if label is None:
        return result
    return dict(result,status="STABLE_REVIEWED",quality_label=label,width=width,height=height,
                fps=min(m["fps"] for m in metrics),
                video_bitrate=min(m["video_bitrate"] for m in metrics),
                startup_seconds=max(r["startup_seconds"] for r in rounds),
                observed_channel_id=identity["observed_channel_id"])


def _review_stream(row, catalogue, exe, model, history, blocked, *, reviewer=review,
                  clear=clear_hls_tree, observer=observe_local, subtitle=observe_rendition, dash_reviewer=None, subtitle_classifier=None, personal_observation=False):
    """One bounded target-only HLS path. Unsupported DASH remains unverified."""
    url = row.get("url")
    if (blocked is None or not normalized_url(url) or url_hashes(url) & blocked
            or not target_channel(row) or excluded_metadata(row)
            or (not personal_observation and row.get("distribution_rights_verified") is not True)
            or row.get("publisher_url_confirmed") is not True
            or row.get("url_sha256") != checksum(url.encode()) or not catalogue):
        raise ValueError("Unreviewed target or protected URL")
    from urllib.parse import urlsplit
    if urlsplit(url).path.lower().endswith(".mpd"):
        from v2.safe_dash_review import review_dash
        observation=(dash_reviewer or review_dash)(url,blocked)
        return {"url_sha256":row["url_sha256"],"status":"REVIEW_REQUIRED",
                "dash_observation":observation,"archive_eligible":False,"quality_label":None,
                "playlist_modified":False,"scheduler_enabled":False}
    if subtitle_classifier is None:
        import os
        from v2.turkish_webvtt_evidence import configured_subtitle_classifier
        try:
            subtitle_classifier=configured_subtitle_classifier(os.environ)
        except (ValueError,OSError,ImportError):
            subtitle_classifier=None
    captures = []
    program_observations = []
    program_identities = []
    alternate_audio = []
    def collect(data, fmt):
        if fmt == "mpegts":
            from v2.shared_url_safe_probe import program_table
            from v2.mpts_program_evidence import observe_program
            programs=program_table(data)
            if len(programs)>1 or row.get("program_number") is not None:
                for p in programs[:16]:
                    try:
                        observation=observe_program(data,p["program_number"],exe,model)
                        program_observations.append(observation)
                    except Exception:
                        program_observations.append(dict(program_number=p["program_number"],status="PROGRAM_UNVERIFIED"))
                # Never feed aggregate multiplex AV into the single-channel admission gate.
                return {"capture_status":"MULTIPROGRAM_REQUIRES_SELECTION"}
        sample = observer(data, fmt, exe, model, identity_labels=catalogue[1])
        captures.append(sample)
        return sample
    with owner_iptv_scope(url, blocked, {url}):
        clear(url)
        observed = reviewer(row, exe, history, collect)
        clear(url)
        # Keep subtitle observations separate from speech and identity.
        try:
            subtitles = subtitle(url) if subtitle_classifier is None else subtitle(url,classify=subtitle_classifier)
        except Exception:
            subtitles = {"status":"UNVERIFIED"}
        if urlsplit(url).path.lower().endswith(".m3u8") and not program_observations and row.get("program_number") is None:
            from v2.stage2_subtitle_rendition import observe_audio_renditions
            from v2.stage2_unified_runner import language_tracks
            from v2.stage1_metadata_refresh import fetch
            try:
                alternate_audio=observe_audio_renditions(url,read=fetch,
                    analyze_audio=lambda data,fmt: language_tracks(data,fmt,exe,model).get("asr",{}))
            except Exception:
                alternate_audio=[]
    if program_observations or row.get("program_number") is not None:
        from v2.mpts_program_evidence import verify_name_logo
        # Independently supplied publisher evidence must bind the exact service.
        # URL-only catalogue identity never suffices.
        publishers=row.get("program_publishers",{})
        if isinstance(publishers,dict):
            for n in sorted({p["program_number"] for p in program_observations}):
                publisher=publishers.get(str(n))
                if isinstance(publisher,dict):
                    logo=publisher.get("logo_bytes")
                    program_identities.append(verify_name_logo(url,n,program_observations,publisher,logo if isinstance(logo,bytes) else None))
        for observation in program_observations:
            observation.pop("branding_text",None)
        return dict(url_sha256=row["url_sha256"],status="REVIEW_REQUIRED",
                    program_observations=program_observations,program_identities=program_identities,archive_eligible=False,
                    quality_label=None,playlist_modified=False,scheduler_enabled=False)
    decision = assess(observed,captures,catalogue,
                      historical_playable=row["url_sha256"] in history)
    return dict(decision, language_observations=language_observations(captures, subtitles),
                subtitle_status=subtitles.get("status","UNVERIFIED"),
                independent_subtitle_review=subtitles.get("independent_review",{"subtitle_language_verified":False}),alternate_audio=alternate_audio,
                playlist_modified=False, scheduler_enabled=False)


def review_stream(row, catalogue, exe, model, history, blocked, **kwargs):
    """Distribution-approved review; never accept the separate personal mode."""
    if "personal_observation" in kwargs:
        raise ValueError("Personal observation is a separate entry point")
    return _review_stream(row, catalogue, exe, model, history, blocked, **kwargs)


def personal_playback_review(row, catalogue, exe, model, history, blocked, *, publisher_proof):
    """Read-only observation of exact publicly published clear HLS, never admission."""
    from urllib.parse import urlsplit
    url = row.get("url")
    parsed = urlsplit(url or "")
    if (parsed.scheme != "https" or not parsed.path.lower().endswith(".m3u8")
            or parsed.username or parsed.password or row.get("distribution_rights_verified") is not False
            or publisher_proof.get("publisher_url_confirmed") is not True
            or publisher_proof.get("channel_id") != row.get("channel_id")
            or not HASH.fullmatch(publisher_proof.get("publisher_page_sha256", ""))):
        raise ValueError("Unconfirmed public publisher playback")
    observation = _review_stream(row, catalogue, exe, model, history, blocked, personal_observation=True)
    # No status or fields that can feed plan_quality or production publication.
    return {"personal_playback_observed": observation.get("status") == "STABLE_REVIEWED",
            "publication_authorized": False, "distribution_rights_verified": False,
            "archive_eligible": False, "playlist_modified": False}


def plan_quality(raw, reviewed_rows, *, deleted, dedup, secret, expected_sha):
    """Bind the plan to current records and both authenticated exclusion ledgers."""
    if checksum(raw) != expected_sha:
        raise ValueError("Stale playlist")
    blocked = authenticated_blocks(deleted,dedup,secret)
    groups = defaultdict(list)
    existing = defaultdict(list)
    for record in split_records(raw)[1]:
        existing[normalized_url(record_url(record))].append(record)
    seen=set()
    for row in reviewed_rows:
        url=row.get("url")
        identity=normalized_url(url)
        if (identity is None or identity in seen or len(existing[identity]) != 1
                or url_hashes(url) & blocked or not target_channel(row)
                or excluded_metadata(row) or row.get("distribution_rights_verified") is not True
                or row.get("url_sha256") != checksum(url.encode())):
            raise ValueError("Unbound or excluded quality row")
        seen.add(identity)
        if row.get("status") != "STABLE_REVIEWED":
            continue
        if (not row.get("channel_id") or row["channel_id"] != row.get("observed_channel_id")
                or not row.get("region_identity") or not row.get("tvg_id")
                or not all(number(row.get(k)) and row[k]>0 for k in ("width","height","fps","video_bitrate"))
                or not number(row.get("startup_seconds"))
                or row.get("quality_label") != measured_resolution_label(row["width"],row["height"])
                or not row.get("quality_label")):
            raise ValueError("Incomplete measured identity")
        groups[(row["channel_id"],row["region_identity"])].append(row)
    plans=[]
    from v2.channel_command_engine import key
    from v2.stage1_metadata_refresh import attr
    used={attr(r.splitlines()[0].decode(),"tvg-id") for rs in existing.values() for r in rs}
    for group in groups.values():
        backup=key("YEDEKLER")
        main=[r for r in group if key(category(existing[normalized_url(r["url"])][0])) != backup]
        if len(main)!=1:
            continue
        primary=main[0]
        record=existing[normalized_url(primary["url"])][0]
        group_key=key(category(record))
        if "arşiv" in group_key.casefold() or group_key.startswith(key("FAVORİLER")):
            continue
        original=attr(record.splitlines()[0].decode(),"tvg-id")
        if not original or original != primary["tvg_id"]:
            continue
        ranked=sorted(group,key=lambda r:(-r["height"],-r["width"],-r["fps"],-r["video_bitrate"],r["startup_seconds"],r["url_sha256"]))
        alternatives=[]
        for r in ranked[1:]:
            alt=original+".alt."+checksum(normalized_url(r["url"]).encode())
            if alt in used and attr(existing[normalized_url(r["url"])][0].splitlines()[0].decode(),"tvg-id")!=alt:
                raise ValueError("Favorite ID collision")
            used.add(alt)
            alternatives.append({"url_sha256":r["url_sha256"],"tvg_id":alt,"quality_label":r["quality_label"]})
        plans.append({"primary_tvg_id":original,"winner_url_sha256":ranked[0]["url_sha256"],
                      "quality_label":ranked[0]["quality_label"],"alternatives":alternatives})
    return {"plans":plans,"base_sha256":expected_sha,"playlist_modified":False,
            "archive_written":False,"device_verified":False,"scheduler_enabled":False}


def relay_readiness(row, *, now):
    """Never infer redistribution permission from a YouTube channel link."""
    from v2.official_youtube_links import channel_url
    if (not target_channel(row) or excluded_metadata(row)
            or row.get("publisher_link_confirmed") is not True
            or row.get("redistribution_authorization_verified") is not True
            or not channel_url(row.get("youtube_channel_page",""))
            or not number(now) or not number(row.get("authorization_expires_at"))
            or row["authorization_expires_at"] <= now):
        return {"status":"BLOCKED","relay_started":False}
    return {"status":"AUTHORIZED_RELAY_REVIEW_REQUIRED","relay_started":False}
