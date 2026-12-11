"""MAIN-only neutral metadata pagination; never fetch channel or result URLs."""
import json
import os
import re
import time
from datetime import datetime, date, timedelta, timezone
from email.utils import parsedate_to_datetime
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
    if origin.netloc == "gitlab.com":
        for k, default in {"pagination":"offset", "order_by":"created_at", "sort":"desc"}.items():
            if k in q and q[k] != [default]:
                raise ValueError("Changed GitLab pagination defaults")
    elif set(q) != set(params):
        raise ValueError("Unexpected cursor parameters")
    for k, v in params.items():
        if k != "page" and q.get(k) != [str(v)]:
            raise ValueError("Changed query")
    if set(q) - set(params) - {"pagination", "order_by", "sort"} or len(q.get("page", [])) != 1 or not q["page"][0].isdecimal():
        raise ValueError("Invalid cursor")
    return int(q["page"][0])

def pagination_receipt(provider, env, read=read_page, *, clock=time.monotonic, budget_seconds=180, query=QUERY, identities=None, sleep=time.sleep):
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
            params = {"q": query, "page": page, "per_page": size}
            if provider == "gitlab":
                params = {"search": QUERY, "page": page, "per_page": size, "visibility": "public"}
            elif provider == "codeberg":
                params = {"q": QUERY, "page": page, "limit": size}
            elif provider == "brave-search":
                params = {"q": QUERY, "count": size, "offset": page - 1}
            elif provider == "google-custom-search":
                params = {"q": QUERY, "cx": required(env, "GOOGLE_CUSTOM_SEARCH_ENGINE_ID"), "num": size, "start": 1 + (page - 1)*size}
            raw, response_headers = bounded_read(provider, read, endpoint + "?" + urlencode(params), auth, clock, start + budget_seconds, sleep)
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
                if h.get("x-total", "").strip():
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
                    value = h["x-next-page"].strip()
                    if value and not value.isdecimal():
                        raise ValueError("Invalid next page")
                    explicit = int(value) if value else None
                    if next_page is not None and next_page != explicit:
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
                if identities is not None:
                    if identities.intersection(seen):
                        raise ValueError("Repeated identities across slices")
                    identities.update(seen)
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


def bounded_read(provider, read, url, headers, clock, deadline, sleep):
    """Retry Codeberg throttling only; respect server delay and shared budget."""
    for attempt in range(4):
        try:
            return read(url, headers)
        except HTTPError as exc:
            if provider != "codeberg" or exc.code != 429 or attempt == 3:
                raise
            raw = next((str(v).strip() for k,v in (exc.headers or {}).items()
                        if k.lower() == "retry-after"), "")
            delay = 2 ** attempt
            if raw.isdecimal():
                delay = max(delay, int(raw))
            elif raw:
                try:
                    delay = max(delay, (parsedate_to_datetime(raw) -
                               datetime.now(timezone.utc)).total_seconds())
                except (ValueError, TypeError, OverflowError):
                    raise exc
            if clock() + delay >= deadline:
                raise
            sleep(delay)

def github_exhaustive_receipt(env, read=read_page, *, clock=time.monotonic,
                              budget_seconds=180, today=None):
    """Partition a fixed created-date horizon; never claim an atomic snapshot."""
    start = clock()
    first = date(2008, 1, 1)
    last = today or datetime.now(timezone.utc).date()
    result = {"provider":"github", "status":"NEUTRAL_PAGES_PARTIAL",
              "pages":0, "rows_observed":0, "full_coverage_verified":False,
              "continuation_verified":False, "exhaustive_complete":False,
              "terminal_evidence":None, "slices":[]}
    if not env.get("GITHUB_READ_API_TOKEN"):
        result["status"] = "MISSING_CONFIGURATION"
        return result
    seen = set()
    pending = [(first,last)]
    try:
        while pending:
            remaining = budget_seconds - (clock()-start)
            if remaining <= 0:
                result["terminal_evidence"] = "TIME_BUDGET_EXHAUSTED"
                return result
            lo,hi = pending.pop()
            query = QUERY + " created:" + lo.isoformat() + ".." + hi.isoformat()
            # Probe the exact slice before paging, so capped parents are not counted.
            endpoint,key,header,prefix = SPECS["github"]
            raw,_ = read(endpoint+"?"+urlencode({"q":query,"page":1,"per_page":50}),
                         {header:prefix+required(env,key)})
            doc = json.loads(raw)
            total = doc.get("total_count")
            if doc.get("incomplete_results") is not False or type(total) is not int or total < 0:
                raise ValueError("Unverified slice total")
            if total > 1000:
                if lo == hi:
                    result["terminal_evidence"] = "UNSPLITTABLE_DAY_CAP"
                    return result
                mid = lo + timedelta(days=(hi-lo).days//2)
                pending.extend([(mid+timedelta(days=1),hi),(lo,mid)])
                continue
            receipt = pagination_receipt("github",env,read,clock=clock,
                        budget_seconds=max(0,budget_seconds-(clock()-start)),
                        query=query,identities=seen)
            result["pages"] += receipt["pages"]
            result["continuation_verified"] |= receipt["continuation_verified"]
            result["rows_observed"] = len(seen)
            result["slices"].append({"created_from":lo.isoformat(),"created_to":hi.isoformat(),
                "expected_total":total,"pages":receipt["pages"],"rows_observed":receipt["rows_observed"],
                "terminal_evidence":receipt["terminal_evidence"]})
            if not receipt["full_coverage_verified"] or receipt["rows_observed"] != total:
                result["terminal_evidence"] = "SLICE_INCOMPLETE_OR_CHANGED"
                return result
        result.update(status="NEUTRAL_PAGES_COMPLETE",exhaustive_complete=True,
                      full_coverage_verified=True,terminal_evidence="ALL_CREATED_SLICES_TERMINAL")
    except HTTPError as exc:
        result.update(status="HTTP_"+str(exc.code),terminal_evidence="HTTP_FAILURE")
    except Exception:
        result.update(status="UNVERIFIED_RESPONSE",terminal_evidence="INVALID_RESPONSE")
    return result

def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted MAIN push required")
    report = {"head": os.environ.get("GITHUB_SHA"), "providers": [github_exhaustive_receipt(os.environ) if p == "github" else pagination_receipt(p, os.environ) for p in SPECS],
              "channel_discovery": False, "playlist_modified": False, "publication_authorized": False}
    Path(os.environ["RUNNER_TEMP"], "package-e-pagination.json").write_text(json.dumps(report, indent=2))
    print("Neutral pagination receipts saved; full coverage requires terminal evidence.")

if __name__ == "__main__":
    main()
