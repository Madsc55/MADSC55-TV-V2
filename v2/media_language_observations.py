"""Pure, read-only summaries of decoded language observations."""
import math
import re
from collections import defaultdict

from v2.owner_metadata_filter import TURKISH_LANGUAGES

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
        "turkish_subtitle_cue_hint_samples": len(subtitle_samples),
        "turkish_subtitle_language_verified": False,
        "publication_authorized": False,
    }


