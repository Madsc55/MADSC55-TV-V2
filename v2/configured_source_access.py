"""One-off metadata access audit for configured target and diaspora catalogues. No playback."""
import concurrent.futures
import datetime as dt
import json
import socket
import urllib.error
import urllib.request

if __package__:
    from .discover import HLS_MANIFEST, SOURCES, entries, excluded_claim
    from .source_metadata_checkpoint import AUDIT_SCOPES, digest, select_sources
else:
    from discover import HLS_MANIFEST, SOURCES, entries, excluded_claim
    from source_metadata_checkpoint import AUDIT_SCOPES, digest, select_sources


MAX_BYTES = 2_000_000


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_catalogue(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "MADSC55-TV-V2 metadata source audit",
                      "Accept": "text/plain, application/vnd.apple.mpegurl, application/x-mpegURL, application/octet-stream"},
    )
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=12) as response:
        return response.headers.get_content_type(), response.read(MAX_BYTES + 1)


def inspect_source(source, read=read_catalogue):
    info = {"source": source["id"], "scope": source["scope"]}
    try:
        kind, data = read(source["url"])
        if kind in {"text/html", "application/xhtml+xml"}:
            return dict(info, status="NOT_CHANNEL_LIST")
        if len(data) > MAX_BYTES:
            return dict(info, status="SIZE_LIMIT")
        text = data.decode("utf-8-sig")
        if HLS_MANIFEST.search(text) or not text.lstrip().startswith("#EXTM3U"):
            return dict(info, status="NOT_CHANNEL_LIST")
        parsed = list(entries(text))
        if not parsed:
            return dict(info, status="EMPTY_OR_NO_RECORDS")
        return dict(info, status="METADATA_PARSED", rows=len(parsed),
                    distinct_urls=len({row["url"] for row in parsed}),
                    explicit_exclusions=sum(excluded_claim(row) for row in parsed))
    except urllib.error.HTTPError as error:
        error.close()
        return dict(info, status=f"HTTP_{error.code}")
    except urllib.error.URLError as error:
        if isinstance(error.reason, TimeoutError):
            return dict(info, status="TIMEOUT")
        return dict(info, status="DNS_ERROR" if isinstance(error.reason, socket.gaierror) else "CONNECTION_ERROR")
    except TimeoutError:
        return dict(info, status="TIMEOUT")
    except (UnicodeError, OSError):
        return dict(info, status="READ_ERROR")


def observe(config, read=read_catalogue):
    selected = select_sources(config, [row["id"] for row in config["sources"]
                                       if row.get("scope") in AUDIT_SCOPES and row.get("kind") == "m3u"])
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda row: inspect_source(row, read), selected))
    return {
        "version": 1, "observed_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "scope": "CONFIGURED_TARGET_DIASPORA_CATALOGUE_METADATA_ONLY", "configuration_sha256": digest(selected),
        "sources": results, "playback_tested": False, "redistribution_authorization_verified": False,
    }


def main():
    report = observe(json.loads(SOURCES.read_text(encoding="utf-8")))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if all(row["status"] == "METADATA_PARSED" for row in report["sources"]) else 2


if __name__ == "__main__":
    raise SystemExit(main())
