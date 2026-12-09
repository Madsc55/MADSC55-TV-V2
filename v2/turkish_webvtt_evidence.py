#!/usr/bin/env python3
"""Offline WebVTT language-evidence extraction for Turkish review.

Only explicit WebVTT LANGUAGE metadata counts. Subtitle text is not
speech recognition, OCR, or proof of channel/device playback.
"""
import re
from v2.turkish_evidence_ingest import evaluate_record

LANGUAGE = re.compile(r"^Language:\s*([A-Za-z]{2,3}(?:-[A-Za-z]{2,8})?)\s*$", re.I)
MAX_BYTES = 256 * 1024

def extract_webvtt(name, content):
    if not isinstance(content, str) or len(content.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Invalid or oversized subtitle data")
    lines = content.lstrip("\ufeff").splitlines()
    if not lines or not re.match(r"^WEBVTT(?:[ \t].*)?$", lines[0]):
        raise ValueError("Not WebVTT")
    # Header ends at first blank line; cue text is never parsed as metadata.
    header = []
    for line in lines[1:]:
        if not line.strip():
            break
        header.append(line)
    languages = [m.group(1).lower() for line in header if (m := LANGUAGE.fullmatch(line.strip()))]
    if len(languages) != 1:
        raise ValueError("WebVTT requires exactly one explicit header language")
    result = evaluate_record({"name": name, "subtitle_language": languages[0],
                              "evidence_sources": ["webvtt"]})
    result["subtitle_evidence_type"] = "webvtt_header_language"
    return result

# FFmpeg emits plain, timestamped WebVTT cues when it decodes a text track.
_CUE_TIME = r"(?:(?:[0-9]{2,}):)?[0-5][0-9]:[0-5][0-9]\.[0-9]{3}"
_TIMING = re.compile(rf"^({_CUE_TIME})[ \t]+-->[ \t]+({_CUE_TIME})(?:[ \t].*)?$")


def _milliseconds(timestamp):
    hours, minutes, seconds = ("0:" + timestamp).split(":")[-3:]
    whole, fraction = seconds.split(".")
    return ((int(hours) * 60 + int(minutes)) * 60 + int(whole)) * 1000 + int(fraction)


def review_decoded_cues(content, language, duration_ms):
    """Review timed text belonging to a decoded track in this sample."""
    from v2.backup_text_evidence import inspect_text_observations
    from v2.turkish_channel_triage import TR_LANGUAGE

    if not isinstance(content, str) or len(content.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Invalid or oversized WebVTT")
    blocks = re.split(r"\n[ \t]*\n", content.replace("\r\n", "\n").lstrip("\ufeff"))
    if not blocks or not re.fullmatch(r"WEBVTT(?:[ \t].*)?", blocks[0].split("\n")[0]):
        raise ValueError("Missing WebVTT header")
    count = 0
    text_hint = False
    for block in blocks[1:]:
        lines = block.strip().splitlines()
        if not lines or lines[0].split(maxsplit=1)[0] in {"NOTE", "STYLE", "REGION"}:
            continue
        if "-->" not in lines[0]:
            lines = lines[1:]  # Optional cue identifier.
        match = _TIMING.fullmatch(lines[0]) if lines else None
        if not match:
            continue
        start, stop = map(_milliseconds, match.groups())
        text = re.sub(r"<[^>]*>", "", " ".join(lines[1:])).strip()
        if start >= min(stop, duration_ms) or not any(c.isalpha() for c in text):
            continue
        count += 1
        review = inspect_text_observations([{"kind": "SUBTITLE", "text": text[:4096]}])
        text_hint |= review["observations"][0]["turkish_review_hint"]
    return {"cue_count": count, "turkish_text_hint": text_hint,
            "tag_and_text_turkish_hint": language in TR_LANGUAGE and text_hint}


def independent_subtitle_review(samples, classify):
    """Classify actual timed cue text, never manifest language tags.
    A trusted independent classifier is required; absent evidence fails closed.
    """
    import hashlib
    seen=set()
    verdicts=[]
    for content in samples:
        if not isinstance(content,str) or len(content.encode())>MAX_BYTES:
            continue
        try:
            if not review_decoded_cues(content,"",float("inf"))["cue_count"]:
                continue
        except ValueError:
            continue
        texts=[]
        for block in re.split(r"\n[ \t]*\n",content.replace("\r\n","\n"))[1:]:
            lines=block.splitlines()
            if lines and "-->" not in lines[0]:
                if lines[0].split(maxsplit=1)[0] in {"NOTE","STYLE","REGION"}:
                    continue
                lines=lines[1:]
            if not lines or not _TIMING.fullmatch(lines[0]):
                continue
            start,stop=map(_milliseconds,_TIMING.fullmatch(lines[0]).groups())
            if start>=stop:
                continue
            texts.append(re.sub(r"<[^>]*>",""," ".join(lines[1:])))
        text=" ".join(texts).strip()
        if len(text)<80:
            continue
        key=hashlib.sha256(text.encode()).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        try:
            result=classify(text[:4096])
            confidence=result.get("confidence")
            verdicts.append(result.get("language") in {"tr","tur"} and type(confidence) in (float,int) and .95<=confidence<=1)
        except Exception:
            verdicts.append(False)
    return dict(subtitle_language_verified=len(verdicts)>=2 and all(verdicts),
                independent_text_samples=len(verdicts),publication_authorized=False)


def _subtitle_model_digest(path, limit=256*1024*1024):
    """Hash a bounded local model without loading archive/crypto dependencies."""
    import hashlib
    import os
    import stat

    digest = hashlib.sha256()
    remaining = limit
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= limit:
            raise ValueError("Invalid local language model file")
        while chunk := source.read(min(1024*1024, remaining+1)):
            remaining -= len(chunk)
            if remaining < 0:
                raise ValueError("Local language model exceeds size limit")
            digest.update(chunk)
        if limit - remaining != info.st_size:
            raise ValueError("Local language model size changed")
    return digest.hexdigest()


def local_subtitle_classifier(model_path, expected_sha256, *, loader=None):
    """Load an independently provisioned fastText language model; never download.
    A pinned local model and installed runtime are deployment prerequisites.
    """
    from pathlib import Path
    path=Path(model_path)
    if not path.is_absolute() or any(p.is_symlink() for p in (path,*path.parents)):
        raise ValueError("Unsafe local language model path")
    if not isinstance(expected_sha256,str) or not re.fullmatch(r"[a-f0-9]{64}",expected_sha256):
        raise ValueError("Pinned language model digest required")
    if _subtitle_model_digest(path)!=expected_sha256:
        raise ValueError("Language model digest mismatch")
    if loader is None:
        import fasttext
        loader=fasttext.load_model
    model=loader(str(path))
    def classify(text):
        labels,probabilities=model.predict(" ".join(text.split())[:4096],k=1)
        if len(labels)!=1 or len(probabilities)!=1 or not labels[0].startswith("__label__"):
            raise ValueError("Invalid language model prediction")
        return {"language":labels[0][9:],"confidence":float(probabilities[0])}
    return classify


def configured_subtitle_classifier(env):
    path=env.get("V2_SUBTITLE_MODEL_PATH")
    digest=env.get("V2_SUBTITLE_MODEL_SHA256")
    if not path and not digest:
        return None
    if not path or not digest:
        raise ValueError("Incomplete subtitle model configuration")
    return local_subtitle_classifier(path,digest)
