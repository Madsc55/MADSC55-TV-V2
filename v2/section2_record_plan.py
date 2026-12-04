"""Dormant Section 2 record-level planning. No network or playlist writes."""
import hashlib
import math
import re
from collections import defaultdict

def require_enabled(state, section1_complete, owner_order):
    if (state.get("permanent_memory_constitution", {}).get("section2_enabled") is not True
            or section1_complete is not True or owner_order != "START_SECTION_2"):
        raise PermissionError("SECTION_2_LOCKED")

def record_key(position, record):
    if type(position) is not int or position < 1:
        raise ValueError("Invalid record position")
    return position, hashlib.sha256(record).hexdigest()

def resolution(width, height):
    if type(width) is not int or type(height) is not int:
        return None
    return {(3840,2160):"4K UHD",(1920,1080):"1080P FHD",(1280,720):"720P HD",
            (720,576):"576P SD",(704,576):"576P SD",(768,576):"576P SD"}.get((width,height))

def backup_id(record, position, occupied):
    pos, digest = record_key(position, record)
    base = "madsc-backup-" + digest[:24] + "-" + str(pos)
    candidate = base
    n = 0
    while candidate in occupied:
        n += 1
        candidate = base + "-" + str(n)
    occupied.add(candidate)
    return candidate

def plan(rows):
    """Rank verified alternatives by independent record, never by URL/domain.
    Return proposals only; uncertain records remain untouched.
    """
    seen = set()
    groups = defaultdict(list)
    decisions = []
    for row in rows:
        key = (row["position"], row["record_sha256"])
        if key in seen or type(key[0]) is not int or key[0] < 1 or not re.fullmatch(r"[a-f0-9]{64}",key[1]):
            raise ValueError("Invalid or repeated record identity")
        seen.add(key)
        if row.get("scope_verified") is not True:
            continue
        decision = dict(position=key[0],record_sha256=key[1],action="KEEP_REVIEW")
        decisions.append(decision)
        if row.get("red_eligible") is True and row.get("healthy_rounds")==0:
            # Existing three-round hard failure evidence is mandatory at apply time.
            decision["action"]="REVIEW_ARCHIVE_SINGLE_RECORD"
            continue
        if row.get("decoded_video") is True and row.get("decoded_audio") is not True:
            decision["action"]="MARK_VIDEO_ONLY"
        elif row.get("decoded_audio") is True and row.get("decoded_video") is not True:
            decision["action"]="MARK_AUDIO_ONLY_REVIEW"
        if not (row.get("identity_evidence_verified") is True and row.get("channel_id")
                and row.get("channel_id")==row.get("observed_channel_id")
                and row.get("healthy_rounds")==3 and row.get("decoded_video") is True
                and row.get("decoded_audio") is True):
            continue
        label=resolution(row.get("width"),row.get("height"))
        bitrate=row.get("video_bitrate")
        startup=row.get("startup_seconds")
        if not label or type(bitrate) is not int or bitrate<=0 or type(startup) not in (int,float) or not math.isfinite(startup) or startup<0:
            continue
        decision.update(action="KEEP_WORKING",quality=label)
        groups[row["channel_id"]].append((row,decision))
    for group in groups.values():
        winner=min(group,key=lambda pair:(-pair[0]["height"],-pair[0]["width"],
                  pair[0]["startup_seconds"],-pair[0]["video_bitrate"],pair[0]["position"]))
        for row,decision in group:
            decision["action"]="PROPOSE_PRIMARY" if decision is winner[1] else "PROPOSE_BACKUP"
    return decisions
