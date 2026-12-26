"""Test source adapters with fixed non-TV fixtures; never search for channels."""
import argparse
import concurrent.futures
import datetime as dt
import json
import re
import urllib.error
import urllib.request
import http.client
import os
from urllib.parse import urlsplit, urljoin
from v2.shared_url_safe_probe import SafeFetchError
from v2.private_source_clients import decode_metadata_json

if __package__:
    from .configured_source_access import NoRedirect
else:
    from configured_source_access import NoRedirect


MAX_BYTES = 192_000
# Fixed public setup endpoints, not provider search routes or channel pages.
FIXTURES = {
    "bitbucket-connection": ("https://bitbucket.org/robots.txt", "text-marker", "", "Disallow: /api/"),
    "framagit-connection": ("https://framagit.org/public/projects", "html-title", "", "Explore projects"),
    "dpaste-connection": ("https://dpaste.org/", "html-title", "", "dpaste"),
    "statically-connection": ("https://cdn.statically.io/gh/github/gitignore@main/Global/macOS.gitignore", "text-marker", "", ".DS_Store"),
    "notabug-connection": ("https://notabug.org/robots.txt", "text-marker", "", "User-agent: SemrushBot"),
    "gitverse-connection": ("https://gitverse.ru/docs/", "html-title", "", "GitVerse"),
    "githubusercontent-connection": ("https://avatars.githubusercontent.com/u/9919?v=4", "png-signature", "", ""),
    "sourceforge-public-page": ("https://sourceforge.net/projects/sevenzip/", "html-title", "", "7-Zip download"),
    "pagure-public-page": ("https://pagure.io/pagure/", "html-title", "", "Overview - pagure - Pagure.io"),
    "codefloe-public-page": ("https://codefloe.com/", "html-title", "", "CodeFloe"),
    "gitflic-public-page": ("https://gitflic.ru/", "html-title", "", "GitFlic"),
    "gitgud-public-page": ("https://about.gitgud.io/", "html-title", "", "GitGud.io"),
    "gitlab-snippets-docs": ("https://docs.gitlab.com/api/snippets/", "html-title", "", "Snippets API | GitLab Docs"),
    "disroot-forgejo-version": ("https://git.disroot.org/api/v1/version", "version", "version", ""),
    "launchpad-ubuntu-identity": ("https://api.launchpad.net/1.0/ubuntu", "identity", "self_link", "https://api.launchpad.net/1.0/ubuntu"),
    "sourcehut-scdoc": ("https://git.sr.ht/~sircmpwn/scdoc", "html-title", "", "~sircmpwn/scdoc"),
    "github-api": ("https://api.github.com/repos/github/gitignore", "identity", "full_name", "github/gitignore"),
    "github-gist-api": ("https://api.github.com/gists/public?per_page=1", "gist-shape", "", ""),
    "gitlab-api": ("https://gitlab.com/api/v4/projects/gitlab-org%2Fgitlab", "identity", "path_with_namespace", "gitlab-org/gitlab"),
    "codeberg-repository": ("https://codeberg.org/api/v1/repos/forgejo/forgejo", "identity", "full_name", "forgejo/forgejo"),
    "gitea-repository": ("https://gitea.com/api/v1/repos/gitea/helm-chart", "identity", "full_name", "gitea/helm-chart"),
    "gitea-current-repository": ("https://gitea.com/api/v1/repos/gitea/helm-gitea", "identity", "full_name", "gitea/helm-gitea"),
    "codeberg-api": ("https://codeberg.org/api/v1/version", "version", "version", ""),
    "gitea-api": ("https://gitea.com/api/v1/version", "version", "version", ""),
    "hugging-face-api": ("https://huggingface.co/api/models/openai-community/gpt2", "identity", "id", "openai-community/gpt2"),
    "github-raw": ("https://raw.githubusercontent.com/github/gitignore/main/Global/macOS.gitignore", "text-marker", "", ".DS_Store"),
    "jsdelivr": ("https://cdn.jsdelivr.net/gh/github/gitignore@main/Global/macOS.gitignore", "text-marker", "", ".DS_Store"),
    "statically": ("https://cdn.statically.io/gh/github/gitignore/main/Global/macOS.gitignore", "text-marker", "", ".DS_Store"),
    "github-pages": ("https://pages.github.com/", "html-title", "", "GitHub Pages"),
    "bitbucket": ("https://api.bitbucket.org/2.0/repositories/tutorials/tutorials.bitbucket.org", "identity", "full_name", "tutorials/tutorials.bitbucket.org"),
    "internet-archive": ("https://archive.org/metadata/opensource", "archive-item", "identifier", "opensource"),
    "gitlab-pages": ("https://pages.gitlab.io/plain-html/", "html-title", "", "Plain HTML site using GitLab Pages"),
    "cloudflare-pages": ("https://submit.pages.dev/", "html-title", "", "Cloudflare Pages"),
    "gitee": ("https://gitee.com/api/v5/repos/openharmony/docs", "identity", "full_name", "openharmony/docs"),
    "framagit": ("https://framagit.org/api/v4/version", "version", "version", ""),
    "dpaste": ("https://dpaste.org/api/", "html-title", "", "dpaste"),
    "rentry": ("https://rentry.co/", "html-title", "", "Markdown Paste Service"),
    "pastebin": ("https://pastebin.com/doc_api", "html-title", "", "Developers API"),
    "codeberg-pages": ("https://forgejo.codeberg.page/docs/v17.0/user/api/versions/", "html-title", "", "Forgejo"),
}


# Only the fixed Gitea API identity can follow an explicitly reviewed redirect.
GITEA_REDIRECT_HOSTS = frozenset({"gitea.com", "gitea.cn"})
GITEA_OWNER_SETUP_QUERY = "q=awesome-gitea&uid=3&exclusive=true&private=false&archived=false&limit=5"

def approved_redirect(original, location):
    if not isinstance(location,str) or any(c.isspace() or ord(c)<32 or ord(c)==127 or c=="\\" for c in location):
        raise ValueError("Unapproved setup redirect")
    target = urljoin(original, location)
    old, new = urlsplit(original), urlsplit(target)
    if (old.scheme != "https" or new.scheme != "https"
            or old.hostname not in GITEA_REDIRECT_HOSTS
            or new.hostname not in GITEA_REDIRECT_HOSTS
            or old.port not in (None,443) or new.port not in (None,443)
            or old.username or old.password or new.username or new.password
            or new.fragment or old.fragment or old.path != new.path):
        raise ValueError("Unapproved setup redirect")
    if old.path=="/api/v1/repos/search":
        if old.query!=GITEA_OWNER_SETUP_QUERY or new.query!=old.query:
            raise ValueError("Unapproved setup search redirect")
    elif (old.path not in ("/api/v1/repos/gitea/helm-chart","/api/v1/repos/gitea/helm-gitea","/api/v1/version")
          or old.query or new.query):
        raise ValueError("Unapproved setup redirect")
    return target

# Exact public repository metadata paths only. Never send credentials to a redirect.
GITHUB_SETUP_PATHS=frozenset(("/repos/github/gitignore","/repos/iptv-org/iptv",
    "/repos/Free-TV/IPTV","/repos/UzunMuhalefet/Legal-IPTV","/repos/SphinxRoot/IPTV"))

def setup_metadata_token(host,path,hop):
    if host=="api.github.com" and path in GITHUB_SETUP_PATHS and hop==0:
        return os.environ.get("V2_SETUP_GITHUB_METADATA_TOKEN","")
    return ""

def read_fixture(url, *, max_bytes=MAX_BYTES, observation=None):
    # DNS/IP pinning also applies to every redirect hop. No credentials follow it.
    from v2.shared_url_safe_probe import vetted_target, PinnedHTTPS
    import email.message
    for hop in range(3):
        scheme, host, port, ip, path = vetted_target(url, prefer_ipv4=True)
        if scheme != "https" or port != 443:
            raise ValueError("HTTPS required")
        connection = PinnedHTTPS(host,port,ip,10)
        try:
            token = setup_metadata_token(host,path,hop)
            connection.request("GET",path,headers={
                "User-Agent":"MADSC55-TV-V2/2.0 (read-only metadata client)",
                "Accept":("application/vnd.github+json" if host=="api.github.com" else
                          "application/x-git-upload-pack-advertisement"
                          if ((host=="git.sr.ht" and path.endswith("/info/refs?service=git-upload-pack"))
                              or (host,path) in {
                                  ("gitflic.ru","/project/gitflic/documentation.git/info/refs?service=git-upload-pack"),
                                  ("gitverse.ru","/gitverse/rest-api-description.git/info/refs?service=git-upload-pack")}) else
                          "application/vnd.apple.mpegurl, application/x-mpegURL, audio/x-mpegurl, text/plain, application/octet-stream" if host=="onureroz.com" else
                          "application/json, text/plain, text/html, image/png"),
                "Accept-Encoding":"identity",
                **({"Authorization":"Bearer "+token} if token else {}),
                **({"X-GitHub-Api-Version":"2022-11-28"} if host=="api.github.com" else {}),
            })
            response=connection.getresponse()
            if response.status in (301,302,307,308):
                location=response.getheader("Location")
                if not location or hop==2:
                    raise ValueError("Redirect limit or missing location")
                url=approved_redirect(url,location)
                continue
            if observation is not None:
                observation.update(http_status=response.status, host=host, date=response.getheader("Date"), last_modified=response.getheader("Last-Modified"), etag=response.getheader("ETag"))
            if response.status != 200:
                raise urllib.error.HTTPError(url,response.status,"Metadata request failed",response.headers,None)
            if response.getheader("Content-Range") is not None:
                raise ValueError("Partial setup response")
            if response.getheader("Content-Encoding","identity").lower()!="identity":
                raise ValueError("Unsupported encoding")
            length=response.getheader("Content-Length")
            if length is not None and (not length.isdecimal() or int(length)>max_bytes):
                raise ValueError("Response exceeds bound")
            body=response.read(max_bytes+1)
            if length is not None and len(body)!=int(length):
                raise ValueError("Incomplete metadata")
            headers=email.message.Message()
            headers["Content-Type"]=response.getheader("Content-Type","application/octet-stream")
            return headers.get_content_type(),body
        finally:
            connection.close()
    raise ValueError("Redirect limit")


def valid_forge_version(value):
    # Version metadata must be bounded semver-like text, not an HTML/error payload.
    return isinstance(value,str) and len(value)<=128 and re.fullmatch(
        r"[vV]?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:-[A-Za-z0-9.-]+)?(?:\+[A-Za-z0-9.-]+)?",value) is not None


def response_matches(mode, key, expected, kind, body):
    if mode in {"identity", "version", "gist-shape", "archive-item"}:
        if kind != "application/json" and not kind.endswith("+json"):
            return False
        doc = decode_metadata_json(body)
        if mode == "gist-shape":
            return (isinstance(doc, list) and 0 < len(doc) <= 1
                    and all(isinstance(row, dict) and isinstance(row.get("files"), dict)
                            and bool(row["files"]) and row.get("public") is True
                            and isinstance(row.get("id"), str)
                            and re.fullmatch(r"[0-9a-fA-F]{1,64}", row["id"])
                            and all(isinstance(name, str) and bool(name)
                                    and isinstance(file, dict)
                                    for name, file in row["files"].items())
                            for row in doc))
        if not isinstance(doc, dict):
            return False
        if mode == "archive-item":
            metadata = doc.get("metadata")
            return isinstance(metadata, dict) and metadata.get(key) == expected
        if mode == "version":
            return valid_forge_version(doc.get(key))
        return doc.get(key) == expected
    if mode == "png-signature":
        return kind == "image/png" and body.startswith(b"\x89PNG\r\n\x1a\n")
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
        if not isinstance(body, bytes) or not body:
            return dict(result, status="UNEXPECTED_RESPONSE")
        if len(body) > MAX_BYTES:
            return dict(result, status="SIZE_LIMIT")
        if not response_matches(mode, key, expected, kind, body):
            return dict(result, status="UNEXPECTED_RESPONSE")
        return dict(result, status="SETUP_FIXTURE_OK")
    except urllib.error.HTTPError as error:
        error.close()
        return dict(result, status=f"HTTP_{error.code}")
    except (OSError, UnicodeError, ValueError, http.client.HTTPException, SafeFetchError):
        return dict(result, status="READ_OR_DECODE_ERROR")


def observe(providers=None):
    names = tuple(FIXTURES) if providers is None else tuple(dict.fromkeys(providers))
    if not names or any(name not in FIXTURES for name in names):
        raise ValueError("Unregistered source setup fixture")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(check_provider, names))
    return {"schema": 1, "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "scope": "NON_TV_PROVIDER_SETUP_ONLY", "results": results, "channel_search_ran": False,
            "stream_requested": False, "distribution_rights_checked": False,
            "channel_discovery_coverage_verified": False}


def provider_access_plan():
    """Offline access inventory; public setup fixtures do not prove API access."""
    from pathlib import Path
    from v2.package2_provider_routing import REQUIRED_KEYS, PAGINATED_PROVIDERS, INSTANCE
    platform_rows = json.loads((Path(__file__).parent / "config/source_platforms.json").read_text(encoding="utf-8"))["platforms"]
    result = {}
    for row in platform_rows:
        name = row["id"]
        keys = REQUIRED_KEYS.get(name, ())
        limit = row.get("setup_limit")
        if limit == "RETIRED":
            access = "RETIRED"
        elif limit == "CLOSED_TO_NEW_CUSTOMERS":
            access = "LEGACY_API_ACCESS_REQUIRED"
        elif keys or limit in {"API_KEY_REQUIRED", "REPOSITORY_READ_TOKEN_REQUIRED"}:
            access = "EXTERNAL_API_AUTH_REQUIRED"
        elif name in INSTANCE or limit == "NO_APPROVED_INSTANCE":
            access = "REVIEWED_ENDPOINT_REQUIRED"
        else:
            access = "PUBLIC_SETUP_OR_REVIEWED_CATALOGUE"
        result[name] = {"access": access, "required_configuration": list(keys),
                        "pagination_adapter_registered": name in PAGINATED_PROVIDERS,
                        "live_verified": False}
    return result


def reviewed_metadata_pages(provider, query, env, state, *, cooldowns, read, clock):
    """Reuse the owner-gated common engine; never enable discovery here."""
    from v2.package3_common_engine import reviewed_metadata
    return reviewed_metadata(provider, query, env, state, cooldowns=cooldowns,
                             read=read, clock=clock, complete_pages=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", action="append", choices=sorted(FIXTURES))
    report = observe(parser.parse_args().provider)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if all(row["status"] == "SETUP_FIXTURE_OK" for row in report["results"]) else 2)
