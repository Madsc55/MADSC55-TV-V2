"""Check an existing publisher roster without discovering channels or reading page bodies."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import socket
import http.client
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import ProxyHandler, Request, build_opener, getproxies

from .configured_source_access import NoRedirect

from .official_youtube_links import PUBLISHERS
from .package2_evidence import https_asset
from .shared_url_safe_probe import PinnedHTTPS, SafeFetchError, vetted_target

FIXED_PAGES = tuple(page for _, page, _ in PUBLISHERS)
MAX_PAGES = 200
REDIRECTS = {301, 302, 303, 307, 308}
PAGE_TYPES = {"text/html", "application/xhtml+xml"}
MEDIA_PATH = re.compile(r"\.(?:m3u8?|mpd|ts|mp4|mkv|aac|mp3)(?:$|/)", re.I)


def publisher_host(url):
    if not https_asset(url):
        raise ValueError("UNSAFE_PUBLISHER_PAGE")
    parsed = urlsplit(url)
    if parsed.query or any(char in url for char in '"<>\\') or MEDIA_PATH.search(unquote(parsed.path)):
        raise ValueError("UNSAFE_PUBLISHER_PAGE")
    return parsed.hostname.removeprefix("www.")


def page_headers(url):
    scheme, host, port, ip, path = vetted_target(url)
    if scheme != "https" or port != 443:
        raise ValueError("UNSAFE_PUBLISHER_TRANSPORT")
    connection = PinnedHTTPS(host, port, ip, 6)
    try:
        connection.request("GET", path, headers={
            "Accept": "text/html, application/xhtml+xml",
            "Accept-Encoding": "identity",
            "User-Agent": "MADSC55-TV-V2-Metadata/1.0",
        })
        response = connection.getresponse()
        kind = response.getheader("Content-Type", "").split(";", 1)[0].strip().lower()
        return response.status, kind, response.getheader("Location")
    finally:
        connection.close()


def fixed_proxy_headers(url):
    if url not in FIXED_PAGES:
        raise ValueError("UNREGISTERED_PROXY_PUBLISHER_PAGE")
    proxy = getproxies().get("https")
    if not proxy:
        raise ValueError("HTTPS_PROXY_NOT_CONFIGURED")
    request = Request(url, headers={
        "Accept": "text/html, application/xhtml+xml",
        "User-Agent": "MADSC55-TV-V2-Metadata/1.0",
    })
    opener = build_opener(ProxyHandler({"https": proxy}), NoRedirect())
    try:
        with opener.open(request, timeout=10) as response:
            return response.status, response.headers.get_content_type(), response.headers.get("Location")
    except HTTPError as error:
        with error:
            # The proxy path is only for fixed exact URLs and never follows redirects.
            return error.code, error.headers.get_content_type(), None


def check(page, headers=page_headers):
    host = publisher_host(page)
    result = {"host": host, "page_sha256": sha256(page.encode()).hexdigest()}
    current = page
    for hop in range(4):
        try:
            status, kind, location = headers(current)
        except HTTPError as error:
            code=error.code
            error.close()
            return dict(result,status=f"HTTP_{code}" if type(code) is int and 100<=code<=599 else "PUBLISHER_TRANSPORT_FAILED")
        except socket.gaierror:
            return dict(result,status="DNS_UNVERIFIED")
        except SafeFetchError as error:
            return dict(result,status="DNS_UNVERIFIED" if error.args==("DNS_UNVERIFIED",) else "PUBLISHER_TRANSPORT_FAILED")
        except URLError as error:
            cause=error.reason
            if isinstance(cause,socket.gaierror):
                return dict(result,status="DNS_UNVERIFIED")
            if isinstance(cause,TimeoutError):
                return dict(result,status="PUBLISHER_TIMEOUT")
            if isinstance(cause,ConnectionRefusedError):
                return dict(result,status="PUBLISHER_CONNECTION_REFUSED")
            return dict(result,status="PUBLISHER_TRANSPORT_FAILED")
        except ConnectionRefusedError:
            return dict(result, status="PUBLISHER_CONNECTION_REFUSED")
        except TimeoutError:
            return dict(result, status="PUBLISHER_TIMEOUT")
        except (OSError, ValueError, http.client.HTTPException):
            return dict(result, status="PUBLISHER_TRANSPORT_FAILED")
        if type(status) is not int or not 100<=status<=599:
            return dict(result,status="PUBLISHER_TRANSPORT_FAILED")
        if status not in REDIRECTS:
            if status != 200:
                return dict(result, status=f"HTTP_{status}")
            return dict(result, status="PUBLISHER_HTML_REACHABLE" if kind in PAGE_TYPES else "NOT_HTML")
        if not location or hop == 3:
            return dict(result, status="PUBLISHER_REDIRECT_LIMIT")
        try:
            candidate = urljoin(current, location)
            candidate_host = publisher_host(candidate)
        except (TypeError, ValueError):
            return dict(result, status="UNSAFE_PUBLISHER_REDIRECT")
        if candidate_host != host:
            return dict(result, status="PUBLISHER_CROSS_HOST_REDIRECT")
        current = candidate


def observe(pages, headers=page_headers):
    if not isinstance(pages, (list, tuple)) or not 1 <= len(pages) <= MAX_PAGES:
        raise ValueError("Expected 1 to 200 existing publisher pages")
    # Validate the entire roster before sending the first request.
    for page in pages:
        publisher_host(page)
    unique_pages = tuple(dict.fromkeys(pages))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda page: check(page, headers), unique_pages))
    return {
        "schema": 1,
        "scope": "EXISTING_PUBLISHER_PAGE_HEADERS_ONLY",
        "transport": ("CONFIGURED_HTTPS_PROXY" if headers is fixed_proxy_headers else "DIRECT_PINNED_HTTPS"),
        "results": results,
        "page_bodies_read": False,
        "channel_search_ran": False,
        "stream_requested": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roster", type=Path, help="Local JSON array of existing publisher page URLs")
    parser.add_argument("--fixed-https-proxy", action="store_true",
                        help="Use the configured HTTPS proxy for the built-in exact URLs only")
    args = parser.parse_args()
    if args.fixed_https_proxy and args.roster:
        parser.error("--fixed-https-proxy requires the built-in publisher roster")
    pages = json.loads(args.roster.read_text(encoding="utf-8")) if args.roster else FIXED_PAGES
    result = observe(pages, headers=fixed_proxy_headers if args.fixed_https_proxy else page_headers)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if all(row["status"] == "PUBLISHER_HTML_REACHABLE" for row in result["results"]) else 2


if __name__ == "__main__":
    raise SystemExit(main())
