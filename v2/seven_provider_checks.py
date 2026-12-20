"""Fixed public setup checks for seven providers; no searches or writes."""

import argparse
import json
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener, getproxies

from v2.configured_source_access import NoRedirect
from v2.shared_url_safe_probe import vetted_target, SafeFetchError
from v2.source_live_readonly import PUBLIC_DIAGNOSTICS, public_diagnostic
from v2.source_metadata_adapters import verify
from v2.source_provider_setup import FIXTURES, check_provider, read_fixture

CHECKS = (
    ("gitea", "gitea-current-repository", "identity"),
    ("notabug", "notabug-connection", "fixture"),
    ("sourcehut", "sourcehut-scdoc", "fixture"),
    ("hugging-face", "hugging-face-api", "identity"),
    ("gitlab-pages", "gitlab-pages", "fixture"),
    ("forgejo", "forgejo", "diagnostic"),
    ("searxng", "searxng", "diagnostic"),
)
APPROVED_INSTANCE_PENDING = frozenset({"forgejo", "searxng"})


def fixed_proxy_read(url, *, max_bytes=192_000, observation=None):
    allowed = {
        (PUBLIC_DIAGNOSTICS if mode == "diagnostic" else FIXTURES)[fixture][0]
        for _, fixture, mode in CHECKS
    }
    if url not in allowed:
        raise ValueError("Unregistered fixed provider endpoint")
    proxy = getproxies().get("https")
    if not proxy:
        raise ValueError("Configured HTTPS proxy required")
    scheme, host, port, _, _ = vetted_target(url)
    if (scheme, port) != ("https", 443):
        raise ValueError("HTTPS required")
    opener = build_opener(ProxyHandler({"https": proxy}), NoRedirect())
    request = Request(url, headers={
        "Accept": "application/json, text/plain, text/html",
        "Accept-Encoding": "identity",
        "User-Agent": "MADSC55-TV-V2 fixed provider setup check",
    })
    with opener.open(request, timeout=10) as response:
        if response.status != 200 or response.headers.get("Content-Range") is not None:
            raise ValueError("Incomplete fixed provider response")
        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("Unsupported fixed provider encoding")
        length = response.headers.get("Content-Length")
        if length is not None and (not length.isdecimal() or not 0 < int(length) <= max_bytes):
            raise ValueError("Invalid fixed provider response length")
        body = response.read(max_bytes + 1)
        if not 0 < len(body) <= max_bytes or (length is not None and len(body) != int(length)):
            raise ValueError("Incomplete fixed provider response")
        if observation is not None:
            observation.update(host=host, http_status=response.status)
        return response.headers.get_content_type(), body


def observe(reader=read_fixture):
    results = []
    for provider, fixture, mode in CHECKS:
        endpoint = (PUBLIC_DIAGNOSTICS if mode == "diagnostic" else FIXTURES)[fixture][0]
        if mode == "identity":
            status = verify(fixture, read=reader)["status"]
        elif mode == "fixture":
            status = check_provider(fixture, read=reader)["status"]
        else:
            try:
                status = public_diagnostic(provider, reader=reader)
            except HTTPError as error:
                error.close()
                status = f"HTTP_{error.code}"
            except (OSError, ValueError, HTTPException, SafeFetchError):
                status = "READ_OR_DECODE_ERROR"
        results.append({
            "provider": provider,
            "endpoint": endpoint,
            "status": status,
            "configured_access": ("APPROVED_INSTANCE_PENDING" if provider in APPROVED_INSTANCE_PENDING
                                  else "FIXED_ENDPOINT_ONLY"),
        })
    return {
        "scope": "SEVEN_FIXED_PUBLIC_PROVIDER_CHECKS",
        "transport": "CONFIGURED_HTTPS_PROXY" if reader is fixed_proxy_read else "DIRECT_PINNED_HTTPS",
        "results": results,
        "channel_search_ran": False,
        "full_api_accepted": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--configured-proxy", action="store_true", help="Use the configured proxy for fixed URLs only")
    args = parser.parse_args()
    print(json.dumps(observe(fixed_proxy_read if args.configured_proxy else read_fixture), indent=2))


if __name__ == "__main__":
    main()
