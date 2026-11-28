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


def observe_rendition(url, read=fetch):
    if not public_asset(url) or not urlsplit(url).path.lower().endswith(".m3u8"):
        return {"status": "UNSUPPORTED_URL"}
    master = manifest(url, read)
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
    if any(line.startswith(("#EXT-X-KEY:", "#EXT-X-MAP:", "#EXT-X-BYTERANGE:")) for line in lines):
        return {"status": "UNSUPPORTED_RENDITION"}
    for previous, path in reversed(list(zip(lines, lines[1:]))):
        if not previous.startswith("#EXTINF:") or not path or path.startswith("#"):
            continue
        data = read(reference(child, path, ".vtt"), MAX_BYTES, 6)
        # Standalone HLS cues may use stream-relative timestamps beyond 60 s.
        cues = review_decoded_cues(data.decode("utf-8-sig"), track.get("LANGUAGE", "").lower(), float("inf"))
        return {**cues, "status": "CUES_OBSERVED" if cues["cue_count"] else "NO_CUES",
                "segment_sha256": hashlib.sha256(data).hexdigest()}
    return {"status": "NO_SEGMENT"}
