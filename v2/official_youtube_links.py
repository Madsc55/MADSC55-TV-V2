"""Read-only proof of publisher links to exact YouTube channel pages.

Never requests YouTube, a watch page, a media manifest or playback. It does
not change distribution rights, admit a channel or publish a playlist.
"""
import concurrent.futures
import datetime as dt
from html.parser import HTMLParser
import json
import hashlib
import http.client
import re
import urllib.error
import urllib.request
from urllib.parse import urlsplit

if __package__:
    from .configured_source_access import NoRedirect
else:
    from configured_source_access import NoRedirect


PUBLISHERS = (
    ("TRT Haber", "https://www.trthaber.com/takip-edin/", "https://www.youtube.com/@trthaber"),
    ("TRT Avaz", "https://www.trtavaz.com.tr/", "https://www.youtube.com/user/trtavaz"),
    ("TRT Türk", "https://www.trtturk.com.tr/", "https://www.youtube.com/user/trtturktv"),
    ("Diyanet TV", "https://www.diyanet.tv/", "https://www.youtube.com/user/diyanettv"),
    ("A Haber", "https://www.ahaber.com.tr/", "https://www.youtube.com/c/aHaber"),
    ("TGRT Haber", "https://www.tgrthaber.com/", "https://www.youtube.com/channel/UCzgrZ-CndOoylh2_e72nSBQ"),
    ("ATV", "https://www.atv.com.tr/", "https://www.youtube.com/channel/UCUVZ7T_kwkxDOGFcDlFI-hg"),
    ("SÖZCÜ TV", "https://www.sozcu.com.tr/sozcu-tv-youtube-da-2-milyonu-asti-p193177",
     "https://www.youtube.com/@Sozcutelevizyonu"),
)
CHANNEL_PATH = re.compile(r"/(?:@[A-Za-z0-9._-]+|channel/UC[A-Za-z0-9_-]{22}|(?:c|user)/[A-Za-z0-9._-]+)(?=/|$)")
CHANNEL_TABS = {"", "/", "/featured", "/videos", "/streams", "/live", "/shorts"}
MAX_BYTES = 2_000_000


def channel_url(value):
    """Match only known channel routes; discard tracking parameters, not identity."""
    try:
        split = urlsplit(value)
        if (split.scheme != "https" or split.netloc.lower() not in {"www.youtube.com", "youtube.com", "m.youtube.com"}
                or split.fragment):
            return None
    except (TypeError, ValueError):
        return None
    match = CHANNEL_PATH.match(split.path)
    if not match or split.path[match.end():] not in CHANNEL_TABS:
        return None
    path = match[0]
    if not path.startswith("/channel/"):
        path = path.casefold()
    return "https://www.youtube.com" + path


class ChannelLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        href = dict(attrs).get("href")
        if href:
            found = channel_url(href)
            if found:
                self.links.add(found)


def read_page(page):
    request = urllib.request.Request(page, headers={
        "User-Agent": "MADSC55-TV-V2 metadata source audit", "Accept": "text/html, application/xhtml+xml",
    })
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=12) as response:
        if response.status != 200:
            raise ValueError("UNEXPECTED_HTTP_STATUS")
        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("UNSUPPORTED_CONTENT_ENCODING")
        length = response.headers.get("Content-Length")
        if length is not None and (not length.isascii() or not length.isdecimal()
                                   or len(length) > 10 or int(length) > MAX_BYTES):
            raise ValueError("INVALID_CONTENT_LENGTH")
        body = response.read(MAX_BYTES + 1)
        if not body or len(body) > MAX_BYTES:
            raise ValueError("EMPTY_OR_OVERSIZED_BODY")
        if length is not None and len(body) != int(length):
            raise ValueError("INCOMPLETE_BODY")
        return (response.headers.get_content_type(), response.headers.get_content_charset() or "utf-8", body)


def inspect(row, read=read_page):
    label, publisher, expected = row
    if row not in PUBLISHERS:
        raise ValueError("Unregistered broadcaster-page observation")
    result = {"channel": label, "publisher_page": publisher, "youtube_channel_page": expected}
    try:
        kind, charset, body = read(publisher)
        if kind not in {"text/html", "application/xhtml+xml"}:
            return dict(result, status="NOT_HTML")
        if len(body) > MAX_BYTES:
            return dict(result, status="SIZE_LIMIT")
        if not body:
            return dict(result, status="EMPTY_BODY")
        parser = ChannelLinks()
        parser.feed(body.decode(charset))
        parser.close()
        return dict(result, body_sha256=hashlib.sha256(body).hexdigest(), status=("PUBLISHER_LINK_CONFIRMED" if channel_url(expected) in parser.links
                                    else "EXPECTED_LINK_NOT_FOUND"))
    except urllib.error.HTTPError as error:
        error.close()
        return dict(result, status=f"HTTP_{error.code}")
    except (OSError, UnicodeError, LookupError, http.client.HTTPException, ValueError):
        return dict(result, status="READ_ERROR")


def observe():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(inspect, PUBLISHERS))
    return {"schema": 1, "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "scope": "FIRST_PARTY_CHANNEL_LINK_METADATA_ONLY", "results": results,
            "youtube_pages_requested": False, "live_status_verified": False,
            "device_playback_tested": False, "redistribution_authorization_verified": False}


if __name__ == "__main__":
    report = observe()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if all(row["status"] == "PUBLISHER_LINK_CONFIRMED" for row in report["results"]) else 2)
