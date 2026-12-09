"""Read a bounded, same-origin, unencrypted HLS WebVTT rendition."""
import hashlib
import re
from urllib.parse import urljoin, urlsplit

from v2.stage1_metadata_refresh import fetch, public_asset
from v2.turkish_webvtt_evidence import MAX_BYTES, review_decoded_cues

ATTRIBUTE = re.compile(r'([A-Z0-9-]+)=("[^"\r\n]*"|[^,"\s]+)(?:,|$)')


def attributes(line):
    fields = {}
    start = line.index(":") + 1
    while start < len(line):
        match = ATTRIBUTE.match(line, start)
        if not match or match[1] in fields:
            raise ValueError("Invalid HLS attributes")
        fields[match[1]] = match[2].strip('"')
        start = match.end()
    return fields


def reference(base, path, suffix):
    if (not re.fullmatch(r'[a-zA-Z0-9_./-]+', path) or path.startswith("//")
            or any(part in (".", "..") for part in path.split("/"))
            or not path.lower().endswith(suffix)):
        raise ValueError("Unsupported HLS reference")
    return urljoin(base, path)


def manifest(url, read):
    lines = read(url, 65536, 6).decode("utf-8-sig").splitlines()
    if not lines or lines[0] != "#EXTM3U":
        raise ValueError("Missing HLS header")
    return lines


def observe_rendition(url, read=fetch, *, classify=None):
    if not public_asset(url) or not urlsplit(url).path.lower().endswith(".m3u8"):
        return {"status": "UNSUPPORTED_URL"}
    master = manifest(url, read)
    from v2.clear_stream_policy import manifest_status
    if manifest_status("\n".join(master).encode())=="ENCRYPTED":
        return {"status":"UNSUPPORTED_RENDITION"}
    groups = {attributes(line).get("SUBTITLES") for line in master
              if line.startswith("#EXT-X-STREAM-INF:")}
    tracks = [attributes(line) for line in master if line.startswith("#EXT-X-MEDIA:")]
    tracks = [t for t in tracks if t.get("TYPE") == "SUBTITLES"
              and t.get("GROUP-ID") and t["GROUP-ID"] in groups and t.get("URI")]
    if not tracks:
        return {"status": "NO_RENDITION"}
    track = min(tracks, key=lambda t: t.get("LANGUAGE", "").lower() not in {"tr", "tur", "tr-tr"})
    child = reference(url, track["URI"], ".m3u8")
    lines = manifest(child, read)
    if any(line.startswith(("#EXT-X-KEY:", "#EXT-X-SESSION-KEY:", "#EXT-X-MAP:", "#EXT-X-BYTERANGE:")) for line in lines):
        return {"status": "UNSUPPORTED_RENDITION"}
    for previous, path in reversed(list(zip(lines, lines[1:]))):
        if not previous.startswith("#EXTINF:") or not path or path.startswith("#"):
            continue
        data = read(reference(child, path, ".vtt"), MAX_BYTES, 6)
        # Standalone HLS cues may use stream-relative timestamps beyond 60 s.
        cues = review_decoded_cues(data.decode("utf-8-sig"), track.get("LANGUAGE", "").lower(), float("inf"))
        result={**cues, "status": "CUES_OBSERVED" if cues["cue_count"] else "NO_CUES",
                "segment_sha256": hashlib.sha256(data).hexdigest()}
        if classify is not None:
            from v2.turkish_webvtt_evidence import independent_subtitle_review
            refs=list(dict.fromkeys(p for prev,p in zip(lines,lines[1:]) if prev.startswith("#EXTINF:") and p and not p.startswith("#")))[-4:]
            samples=[data.decode("utf-8-sig")]
            for ref in refs:
                if ref!=path:
                    samples.append(read(reference(child,ref,".vtt"),MAX_BYTES,6).decode("utf-8-sig"))
            result["independent_review"]=independent_subtitle_review(samples,classify)
        return result
    return {"status": "NO_SEGMENT"}


def observe_audio_renditions(url, *, read, analyze_audio):
    """Review bounded same-origin clear audio tracks through injected safe readers.
    Manifest tags are hints only; independent ASR evidence is required.
    """
    if not public_asset(url):
        return []
    master=manifest(url,read)
    from v2.clear_stream_policy import manifest_status
    if manifest_status("\n".join(master).encode())=="ENCRYPTED":
        return []
    groups={attributes(line).get("AUDIO") for line in master if line.startswith("#EXT-X-STREAM-INF:")}
    tracks=[attributes(line) for line in master if line.startswith("#EXT-X-MEDIA:")]
    out=[]
    for track in [t for t in tracks if t.get("TYPE")=="AUDIO" and t.get("GROUP-ID") in groups and t.get("URI")][:4]:
        try:
            child=reference(url,track["URI"],".m3u8")
            lines=manifest(child,read)
            if any(line.startswith(("#EXT-X-KEY:","#EXT-X-SESSION-KEY:","#EXT-X-MAP:","#EXT-X-BYTERANGE:")) for line in lines):
                continue
            segments=[p for prev,p in zip(lines,lines[1:]) if prev.startswith("#EXTINF:") and p and not p.startswith("#")]
            if not segments:
                continue
            path=segments[-1]
            if not path.lower().endswith((".ts",".aac")):
                continue
            payload=read(reference(child,path,(".ts",".aac")),3_000_000,6)
            if not 0<len(payload)<=3_000_000:
                continue
            evidence=analyze_audio(payload,"aac" if path.lower().endswith(".aac") else "mpegts")
            out.append(dict(declared_language=track.get("LANGUAGE",""),sample_sha256=hashlib.sha256(payload).hexdigest(),
                            speech=evidence,publication_authorized=False))
        except Exception:
            out.append(dict(status="UNVERIFIED",publication_authorized=False))
    return out
