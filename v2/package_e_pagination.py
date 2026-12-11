"""MAIN-only neutral metadata pagination; never fetch channel or result URLs."""
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urlencode, urlsplit, parse_qs
from urllib.error import HTTPError
from v2.private_source_clients import api_read, required

SPECS = {
    "github": ("https://api.github.com/search/repositories", "GITHUB_READ_API_TOKEN", "Authorization", "Bearer "),
    "gitlab": ("https://gitlab.com/api/v4/projects", "GITLAB_READ_API_TOKEN", "PRIVATE-TOKEN", ""),
    "codeberg": ("https://codeberg.org/api/v1/repos/search", "CODEBERG_READ_API_TOKEN", "Authorization", "token "),
    "brave-search": ("https://api.search.brave.com/res/v1/web/search", "BRAVE_SEARCH_API_KEY", "X-Subscription-Token", ""),
    "google-custom-search": ("https://customsearch.googleapis.com/customsearch/v1", "GOOGLE_CUSTOM_SEARCH_API_KEY", "X-Goog-Api-Key", ""),
}
QUERY = "python documentation"

def read_page(url, headers):
    return api_read(url, headers, with_headers=True)

def next_link_page(link, endpoint, params):
    """Only inspect the cursor; never request a URL supplied by a response."""
    matches = re.findall(r'<([^>]+)>\s*;\s*rel="([^"]+)"', link)
    nexts = [url for url, rel in matches if "next" in rel.split()]
    if not nexts:
        if re.search(r'\bnext\b', link, re.I):
            raise ValueError("Malformed continuation")
        return None
    if len(nexts) != 1:
        raise ValueError("Ambiguous continuation")
    target, origin = urlsplit(nexts[0]), urlsplit(endpoint)
    if (target.scheme, target.netloc, target.path, target.fragment) != (origin.scheme, origin.netloc, origin.path, ""):
        raise ValueError("Unapproved cursor origin")
    q = parse_qs(target.query, keep_blank_values=True)
    for k, v in params.items():
        if k != "page" and q.get(k) != [str(v)]:
            raise ValueError("Changed query")
    if set(q) != set(params) or len(q.get("page", [])) != 1 or not q["page"][0].isdecimal():
        raise ValueError("Invalid cursor")
    return int(q["page"][0])

def pagination_receipt(provider, env, read=read_page, *, clock=time.monotonic, budget_seconds=180):
    endpoint, key, header, prefix = SPECS[provider]
    out = {"provider": provider, "status": "MISSING_CONFIGURATION", "pages": 0,
           "continuation_verified": False, "full_coverage_verified": False,
           "terminal_evidence": None, "rows_observed": 0}
    if (not env.get(key) and provider != "codeberg") or (provider == "google-custom-search" and not env.get("GOOGLE_CUSTOM_SEARCH_ENGINE_ID")):
        return out
    try:
        token = required(env, key) if env.get(key) else ""
        if len(token) > 4096:
            raise ValueError("Invalid credential")
        auth = {header: prefix + token} if token else {}
        seen, cursors = set(), set()
        expected_total = None
        page = 1
        size = 50 if provider in {"github", "gitlab", "codeberg"} else 10
        start = clock()
        while clock() - start < budget_seconds:
            if page in cursors:
                raise ValueError("Repeated cursor")
            cursors.add(page)
            params = {"q": QUERY, "page": page, "per_page": size}
            if provider == "gitlab":
                params = {"search": QUERY, "page": page, "per_page": size, "visibility": "public"}
            elif provider == "codeberg":
                params = {"q": QUERY, "page": page, "limit": size}
            elif provider == "brave-search":
                params = {"q": QUERY, "count": size, "offset": page - 1}
            elif provider == "google-custom-search":
                params = {"q": QUERY, "cx": required(env, "GOOGLE_CUSTOM_SEARCH_ENGINE_ID"), "num": size, "start": 1 + (page - 1)*size}
            raw, response_headers = read(endpoint + "?" + urlencode(params), auth)
            h = {k.lower(): v for k, v in response_headers.items()}
            if not isinstance(raw, bytes) or not 0 < len(raw) <= 2_000_000:
                raise ValueError("Invalid response size")
            doc = json.loads(raw)
            total = None
            if provider == "github":
                if doc.get("incomplete_results") is not False:
                    raise ValueError("Incomplete metadata")
                rows, total = doc["items"], doc.get("total_count")
                if type(total) is not int or total < 0:
                    raise ValueError("Missing total")
            elif provider == "gitlab":
                rows = doc
                if "x-total" in h:
                    total = int(h["x-total"])
            elif provider == "codeberg":
                if doc.get("ok") is not True:
                    raise ValueError("Incomplete metadata")
                rows = doc["data"]
                if "x-total" in h:
                    total = int(h["x-total"])
            elif provider == "brave-search":
                rows = doc["web"]["results"]
            else:
                rows = doc.get("items", [])
                value = doc.get("searchInformation", {}).get("totalResults")
                if not isinstance(value, str) or not value.isdecimal():
                    raise ValueError("Missing search total")
                total = int(value)
            if total is not None:
                if total < 0 or (expected_total is not None and total != expected_total):
                    raise ValueError("Changed total")
                expected_total = total
            elif expected_total is not None:
                raise ValueError("Disappearing total")
            if not isinstance(rows, list) or len(rows) > size or any(not isinstance(r, dict) for r in rows):
                raise ValueError("Invalid page")
            field = "url" if provider == "brave-search" else "link" if provider == "google-custom-search" else "id"
            ids = [r.get(field) for r in rows]
            if any(type(x) not in (int, str) or not x for x in ids) or len(set(ids)) != len(ids) or seen.intersection(ids):
                raise ValueError("Repeated or invalid page identities")
            seen.update(ids)
            out["pages"] += 1
            out["rows_observed"] = len(seen)
            if page > 1 and ids:
                out["continuation_verified"] = True
            if expected_total is not None and len(seen) > expected_total:
                raise ValueError("Count exceeds total")
            next_page, terminal = None, None
            if provider in {"github", "gitlab", "codeberg"}:
                if "link" in h:
                    next_page = next_link_page(h["link"], endpoint, params)
                if "x-next-page" in h:
                    value = h["x-next-page"]
                    if value and not value.isdecimal():
                        raise ValueError("Invalid next page")
                    explicit = int(value) if value else None
                    if "link" in h and next_page != explicit:
                        raise ValueError("Conflicting cursors")
                    next_page = explicit
                if next_page is None:
                    if expected_total is not None and len(seen) == expected_total:
                        terminal = "STABLE_TOTAL_MATCH"
                    elif expected_total is None and ("x-next-page" in h or "link" in h):
                        terminal = "SERVER_CURSOR_EXHAUSTED"
                    elif expected_total is None and not rows:
                        terminal = "EMPTY_TERMINAL_PAGE"
                    elif expected_total is None:
                        next_page = page + 1
            elif provider == "brave-search":
                more = doc.get("query", {}).get("more_results_available")
                if more is True:
                    next_page = page + 1
                elif more is False:
                    terminal = "SERVER_MORE_RESULTS_FALSE"
            else:
                queries = doc.get("queries")
                if not isinstance(queries, dict):
                    raise ValueError("Missing continuation metadata")
                if "nextPage" in queries:
                    nxt = queries["nextPage"]
                    if not isinstance(nxt, list) or len(nxt) != 1 or nxt[0].get("startIndex") != 1 + page * size:
                        raise ValueError("Invalid search cursor")
                    next_page = page + 1
                elif len(seen) == expected_total:
                    terminal = "STABLE_TOTAL_MATCH"
            if terminal:
                out.update(status="NEUTRAL_PAGES_COMPLETE", full_coverage_verified=True, terminal_evidence=terminal)
                return out
            if next_page is None:
                out.update(status="NEUTRAL_PAGES_PARTIAL", terminal_evidence="MISSING_OR_TRUNCATED_CONTINUATION")
                return out
            if next_page != page + 1 or not rows:
                raise ValueError("Invalid continuation")
            page = next_page
        out.update(status="NEUTRAL_PAGES_PARTIAL", terminal_evidence="TIME_BUDGET_EXHAUSTED")
    except HTTPError as exc:
        out.update(status="HTTP_" + str(exc.code), terminal_evidence="HTTP_FAILURE")
    except Exception:
        out.update(status="UNVERIFIED_RESPONSE", continuation_verified=False, full_coverage_verified=False, terminal_evidence="INVALID_RESPONSE")
    return out

def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted MAIN push required")
    report = {"head": os.environ.get("GITHUB_SHA"), "providers": [pagination_receipt(p, os.environ) for p in SPECS],
              "channel_discovery": False, "playlist_modified": False, "publication_authorized": False}
    Path(os.environ["RUNNER_TEMP"], "package-e-pagination.json").write_text(json.dumps(report, indent=2))
    print("Neutral pagination receipts saved; full coverage requires terminal evidence.")

if __name__ == "__main__":
    main()
