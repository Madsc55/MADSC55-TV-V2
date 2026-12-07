"""Confirm specific diaspora broadcaster pages using HTML identity metadata only."""
import concurrent.futures
import datetime as dt
from html.parser import HTMLParser
import json
import re
import urllib.error

if __package__:
    from .official_youtube_links import MAX_BYTES, read_page
    from .owner_metadata_filter import normalized
else:
    from official_youtube_links import MAX_BYTES, read_page
    from owner_metadata_filter import normalized


PAGES = (
    ("EURO D", "https://eurod.kanald.com.tr/euro-d-yayin-akisi", ("euro d",)),
    ("EUROSTAR", "https://www.eurostartv.com.tr/", ("eurostar", "euro star")),
    ("SHOW TÜRK", "https://www.showturk.com.tr/yayin-akisi", ("showtürk", "show türk")),
    ("ATV AVRUPA", "https://www.atvavrupa.tv/", ("atv avrupa", "atvavrupa")),
    ("KANAL 7 AVRUPA", "https://www.kanal7avrupa.com/iletisim-avrupa", ("kanal 7 avrupa", "kanal7 avrupa")),
    ("TV8 INT", "https://www.tv8.com.tr/sayfa-tv8-international", ("tv8 international", "tv8 int")),
    ("TRT TÜRK", "https://www.trtturk.com.tr/frekans", ("trt türk",)),
    ("TRT AVAZ", "https://www.trtavaz.com.tr/hakkimizda/", ("trt avaz",)),
)


def words(value):
    return " ".join(re.findall(r"[^\W_]+", normalized(value)))


class IdentityFields(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = []
        self.title = None

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.title = []
        elif tag == "meta":
            meta = dict(attrs)
            if meta.get("property") == "og:title" and meta.get("content"):
                self.fields.append(("og:title", meta["content"]))

    def handle_endtag(self, tag):
        if tag == "title" and self.title is not None:
            self.fields.append(("title", "".join(self.title)))
            self.title = None

    def handle_data(self, data):
        if self.title is not None:
            self.title.append(data)


def inspect(row, read=read_page):
    if row not in PAGES:
        raise ValueError("Unregistered broadcaster page")
    channel, page, aliases = row
    result = {"channel": channel, "publisher_page": page}
    try:
        kind, charset, body = read(page)
        if kind not in {"text/html", "application/xhtml+xml"}:
            return dict(result, status="NOT_HTML")
        if len(body) > MAX_BYTES:
            return dict(result, status="SIZE_LIMIT")
        parser = IdentityFields()
        parser.feed(body.decode(charset))
        for field, raw in parser.fields:
            text = " " + words(raw) + " "
            if any(" " + words(alias) + " " in text for alias in aliases):
                return dict(result, status="PUBLISHER_PAGE_IDENTITY_MATCH", matched_field=field)
        return dict(result, status="IDENTITY_NOT_CONFIRMED")
    except urllib.error.HTTPError as error:
        error.close()
        return dict(result, status=f"HTTP_{error.code}")
    except (OSError, UnicodeError, LookupError):
        return dict(result, status="READ_ERROR")


def observe():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(inspect, PAGES))
    return {"schema": 1, "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "scope": "FIRST_PARTY_PAGE_TITLE_ONLY", "results": results,
            "stream_requested": False, "language_from_playback_verified": False,
            "redistribution_authorization_verified": False}


if __name__ == "__main__":
    report = observe()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if all(row["status"] == "PUBLISHER_PAGE_IDENTITY_MATCH" for row in report["results"]) else 2)
