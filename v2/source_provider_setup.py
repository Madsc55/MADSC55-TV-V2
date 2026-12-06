"""Test source adapters with fixed non-TV fixtures; never search for channels."""
import concurrent.futures
import datetime as dt
import json
import re
import urllib.error
import urllib.request

if __package__:
    from .configured_source_access import NoRedirect
else:
    from configured_source_access import NoRedirect


MAX_BYTES = 192_000
# Fixed public setup endpoints, not provider search routes or channel pages.
FIXTURES = {
    "github-api": ("https://api.github.com/repos/github/gitignore", "identity", "full_name", "github/gitignore"),
    "github-gist-api": ("https://api.github.com/gists/public?per_page=1", "gist-shape", "", ""),
    "gitlab-api": ("https://gitlab.com/api/v4/projects/gitlab-org%2Fgitlab", "identity", "path_with_namespace", "gitlab-org/gitlab"),
    "codeberg-api": ("https://codeberg.org/api/v1/version", "version", "version", ""),
    "gitea-api": ("https://gitea.com/api/v1/version", "version", "version", ""),
    "hugging-face-api": ("https://huggingface.co/api/models/openai-community/gpt2", "identity", "id", "openai-community/gpt2"),
    "github-raw": ("https://raw.githubusercontent.com/github/gitignore/main/Global/macOS.gitignore", "text-marker", "", ".DS_Store"),
    "jsdelivr": ("https://cdn.jsdelivr.net/gh/github/gitignore@main/Global/macOS.gitignore", "text-marker", "", ".DS_Store"),
    "statically": ("https://cdn.statically.io/gh/github/gitignore/main/Global/macOS.gitignore", "text-marker", "", ".DS_Store"),
    "github-pages": ("https://pages.github.com/", "html-title", "", "GitHub Pages"),
    "codeberg-pages": ("https://forgejo.codeberg.page/docs/v17.0/user/api/versions/", "html-title", "", "Forgejo"),
}


def read_fixture(url):
    request = urllib.request.Request(url, headers={
        "User-Agent": "MADSC55-TV-V2 source setup check",
        "Accept": "application/json, text/plain, text/html",
    })
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=10) as response:
        return response.headers.get_content_type(), response.read(MAX_BYTES + 1)


def response_matches(mode, key, expected, kind, body):
    if mode in {"identity", "version", "gist-shape"}:
        if kind != "application/json" and not kind.endswith("+json"):
            return False
        doc = json.loads(body)
        if mode == "gist-shape":
            return (isinstance(doc, list) and 0 < len(doc) <= 1
                    and all(isinstance(row, dict) and isinstance(row.get("files"), dict)
                            and isinstance(row.get("id"), str) for row in doc))
        if not isinstance(doc, dict):
            return False
        if mode == "version":
            return isinstance(doc.get(key), str) and re.fullmatch(r"[vV]?\d+\.\d+[^\s]*", doc[key]) is not None
        return doc.get(key) == expected
    text = body.decode("utf-8")
    if mode == "text-marker":
        return kind in {"text/plain", "application/octet-stream"} and expected in text.splitlines()
    title = re.search(r"<title\b[^>]*>\s*([^<]+)</title\s*>", text, re.I)
    return mode == "html-title" and kind == "text/html" and title is not None and expected.casefold() in title[1].casefold()


def check_provider(name, read=read_fixture):
    if name not in FIXTURES:
        raise ValueError("Unregistered source setup fixture")
    endpoint, mode, key, expected = FIXTURES[name]
    result = {"provider": name, "endpoint": endpoint, "check": mode}
    try:
        kind, body = read(endpoint)
        if len(body) > MAX_BYTES:
            return dict(result, status="SIZE_LIMIT")
        if not response_matches(mode, key, expected, kind, body):
            return dict(result, status="UNEXPECTED_RESPONSE")
        return dict(result, status="SETUP_FIXTURE_OK")
    except urllib.error.HTTPError as error:
        error.close()
        return dict(result, status=f"HTTP_{error.code}")
    except (OSError, UnicodeError, ValueError):
        return dict(result, status="READ_OR_DECODE_ERROR")


def observe():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(check_provider, FIXTURES))
    return {"schema": 1, "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "scope": "NON_TV_PROVIDER_SETUP_ONLY", "results": results, "channel_search_ran": False,
            "stream_requested": False, "distribution_rights_checked": False,
            "channel_discovery_coverage_verified": False}


if __name__ == "__main__":
    report = observe()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if all(row["status"] == "SETUP_FIXTURE_OK" for row in report["results"]) else 2)
