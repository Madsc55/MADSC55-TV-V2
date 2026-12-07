"""Verify fixed non-TV Pages deployments without link discovery or playback."""
import argparse
import concurrent.futures
import datetime as dt
import json
import urllib.error
from html.parser import HTMLParser
from urllib.parse import urlsplit

from .source_provider_setup import read_fixture

MAX_PAGE_BYTES = 1_000_000
FIXTURES = {
    "github-pages": ("github.io", "https://github.github.io/gfm/", "GitHub Flavored Markdown Spec"),
    "gitlab-pages": ("gitlab.io", "https://pages.gitlab.io/plain-html/", "Plain HTML site using GitLab Pages"),
    "codeberg-pages": ("codeberg.page", "https://forgejo.codeberg.page/docs/v17.0/user/api/versions/",
                       "Forgejo numbering scheme | Forgejo – Beyond coding. We forge."),
    "cloudflare-pages": ("pages.dev", "https://submit.pages.dev/", "Cloudflare Pages | Form Demo"),
}


class HeadTitle(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_head = False
        self.title_parts = None
        self.titles = []

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        elif tag == "title" and self.in_head:
            self.title_parts = []

    def handle_data(self, data):
        if self.title_parts is not None:
            self.title_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
            self.title_parts = None
        elif tag == "title" and self.title_parts is not None:
            self.titles.append(" ".join("".join(self.title_parts).split()))
            self.title_parts = None


def read_page(url):
    return read_fixture(url, max_bytes=MAX_PAGE_BYTES)


def check(provider, read=read_page):
    suffix, endpoint, expected = FIXTURES[provider]
    parts = urlsplit(endpoint)
    if (parts.scheme != "https" or not parts.hostname or parts.netloc != parts.hostname
            or not parts.hostname.endswith("." + suffix) or parts.query or parts.fragment):
        raise ValueError("Invalid fixed Pages deployment URL")
    row = {"provider": provider, "host": parts.hostname, "endpoint": endpoint}
    try:
        kind, body = read(endpoint)
        if len(body) > MAX_PAGE_BYTES:
            return dict(row, status="SIZE_LIMIT")
        if kind != "text/html":
            return dict(row, status="UNEXPECTED_TYPE")
        parser = HeadTitle()
        parser.feed(body.decode("utf-8-sig"))
        parser.close()
        if parser.titles != [expected]:
            return dict(row, status="UNEXPECTED_PAGE")
        return dict(row, status="PAGES_DEPLOYMENT_OK", title=expected)
    except urllib.error.HTTPError as error:
        error.close()
        return dict(row, status=f"HTTP_{error.code}")
    except (OSError, ValueError):
        return dict(row, status="READ_OR_DECODE_ERROR")


def observe(providers):
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(check, providers))
    return {"schema": 1, "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "scope": "NON_TV_PAGES_DEPLOYMENT_ONLY", "results": results, "channel_search_ran": False,
            "stream_requested": False, "search_adapter_acceptance_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", action="append", choices=sorted(FIXTURES))
    args = parser.parse_args()
    report = observe(tuple(dict.fromkeys(args.provider or FIXTURES)))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if all(row["status"] == "PAGES_DEPLOYMENT_OK" for row in report["results"]) else 2


if __name__ == "__main__":
    raise SystemExit(main())
