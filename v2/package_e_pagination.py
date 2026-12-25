"""MAIN-only neutral metadata pagination; never fetch channel or result URLs."""
import json
import os
import re
import time
import hashlib
from datetime import datetime, date, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode, urlsplit, parse_qs
from urllib.error import HTTPError
from v2.private_source_clients import api_read, required
from v2.package_e_prior_checkpoint import CODEBERG_ORIGIN, prior_codeberg_cooldown, read_codeberg_row
from v2.package_a_credentials import codeberg_retry_fields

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
    matches = []
    for match in re.finditer(r"<([^>]+)>([^<]*)", link):
        rel = re.search(r'(?:^|;)\s*rel\s*=\s*(?:"([^"]+)"|([^;,\s]+))', match.group(2), re.I)
        if rel:
            matches.append((match.group(1), rel.group(1) or rel.group(2)))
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

def gitlab_rows(doc):
    """Same parser for live and fixture data; never accept API errors."""
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict) and "error" not in doc and "message" not in doc:
        candidates = [doc[k] for k in ("projects", "items", "data") if k in doc]
        if len(candidates) == 1 and isinstance(candidates[0], list):
            return candidates[0]
    raise ValueError("Invalid GitLab response")


def gitlab_next_page(headers, endpoint, params, page):
    # GitLab's numeric continuation is sufficient when present; independently
    # validate any Link origin, and reject conflicting next-page numbers.
    explicit = headers.get("x-next-page")
    if explicit is not None and explicit and not explicit.isdecimal():
        raise ValueError("Invalid GitLab next page")
    nxt = int(explicit) if explicit else None
    if headers.get("link"):
        try:
            linked = next_link_page(headers["link"], endpoint, params)
        except ValueError:
            # Do not follow server URLs. A valid numeric header can be used
            # to reconstruct the exact fixed query even if Link adds defaults.
            if explicit is None:
                raise
            links = re.findall(r"<([^>]+)>", headers["link"])
            if not links:
                raise
            for link in links:
                target, origin = urlsplit(link), urlsplit(endpoint)
                if (target.scheme,target.netloc,target.path,target.fragment) != (origin.scheme,origin.netloc,origin.path,""):
                    raise ValueError("Unapproved GitLab link")
            next_links = [u for u, attrs in re.findall(r"<([^>]+)>([^<]*)", headers["link"])
                          if re.search(r'\brel\s*=\s*(?:"next"|next\b)', attrs)]
            if nxt is None and next_links:
                raise ValueError("Conflicting terminal cursor")
            if nxt is not None:
                if len(next_links) != 1 or parse_qs(urlsplit(next_links[0]).query).get("page") != [str(nxt)]:
                    raise ValueError("Conflicting GitLab page")
            linked = nxt
        if explicit is not None and linked != nxt:
            raise ValueError("Conflicting GitLab cursors")
        if explicit is None:
            nxt = linked
    if nxt is not None and nxt != page+1:
        raise ValueError("Invalid GitLab continuation")
    return nxt


def pagination_receipt(provider, env, read=read_page, *, clock=time.monotonic, budget_seconds=180, query=QUERY, identities=None, sleep=time.sleep, wall_clock=time.time, codeberg_cooldown=0):
    if provider == "google-custom-search":
        return {"provider": provider, "status": "RETIRED", "pages": 0, "continuation_verified": False, "full_coverage_verified": False, "terminal_evidence": None, "rows_observed": 0}
    endpoint, key, header, prefix = SPECS[provider]
    out = {"provider": provider, "status": "MISSING_CONFIGURATION", "pages": 0,
           "continuation_verified": False, "full_coverage_verified": False,
           "terminal_evidence": None, "rows_observed": 0}
    if provider=="codeberg" and codeberg_cooldown>wall_clock():
        return dict(out,status="COOLDOWN_ACTIVE",terminal_evidence="PRIOR_COOLDOWN_ACTIVE",
                    origin=CODEBERG_ORIGIN,retry_not_before=codeberg_cooldown,rate_limit_encountered=False)
    if (not env.get(key) and provider != "codeberg") or (provider == "google-custom-search" and not env.get("GOOGLE_CUSTOM_SEARCH_ENGINE_ID")):
        if provider in {"brave-search", "google-custom-search"}:
            out["status"] = "OPTIONAL_KEY_NOT_CONFIGURED"
        return out
    try:
        token = required(env, key) if env.get(key) else ""
        if len(token) > 4096:
            raise ValueError("Invalid credential")
        auth = {header: prefix + token} if token else {}
        seen, cursors = set(), set()
        expected_total = None
        totals_seen = set()
        page = 1
        size = 50 if provider in {"github", "gitlab"} else 10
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
            if provider == "codeberg" and page > 1:
                if clock() + 3 >= start + budget_seconds:
                    break
                sleep(3)
            raw, response_headers = bounded_read(provider, read, endpoint + "?" + urlencode(params), auth, clock, start + budget_seconds, sleep, wall_clock=wall_clock)
            h = {k.lower(): str(v).strip() for k, v in response_headers.items() if v is not None}
            if not isinstance(raw, bytes) or len(raw) > 2_000_000:
                raise ValueError("Invalid response size")
            # An empty HTTP 200 body can be terminal only with independent
            # explicit server evidence and previously verified identities.
            # HTML, error messages and malformed JSON never prove coverage.
            if provider == "gitlab" and not raw.strip() and seen:
                nxt = gitlab_next_page(h, endpoint, params, page)
                total_header = h.get("x-total")
                page_header = h.get("x-total-pages")
                if total_header and (not total_header.isdecimal() or int(total_header) != len(seen)):
                    raise ValueError("Terminal total mismatch")
                if expected_total is not None and expected_total != len(seen):
                    raise ValueError("Unreconciled total")
                if nxt is None and h.get("x-next-page") == "" and (
                    (total_header and int(total_header) == len(seen)) or
                    (page_header and page_header.isdecimal() and int(page_header) == page-1)
                ):
                    out.update(status="NEUTRAL_PAGES_COMPLETE", full_coverage_verified=True,
                               exhaustive_complete=True, terminal_evidence="EMPTY_BODY_WITH_RECONCILED_HEADERS")
                    return out
                out.update(status="NEUTRAL_PAGES_PARTIAL", terminal_evidence="UNCONFIRMED_EMPTY_BODY")
                return out
            if not raw:
                raise ValueError("Empty response")
            doc = json.loads(raw)
            total = None
            if provider == "github":
                if doc.get("incomplete_results") is not False:
                    raise ValueError("Incomplete metadata")
                rows, total = doc["items"], doc.get("total_count")
                if type(total) is not int or total < 0:
                    raise ValueError("Missing total")
            elif provider == "gitlab":
                rows = gitlab_rows(doc)
                if h.get("x-total"):
                    total = int(h["x-total"])
            elif provider == "codeberg":
                if doc.get("ok") is not True:
                    raise ValueError("Incomplete metadata")
                rows = doc["data"]
                if h.get("x-total"):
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
                if total < 0 or (expected_total is not None and total != expected_total and provider != "github"):
                    raise ValueError("Changed total")
                totals_seen.add(total)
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
            if expected_total is not None and len(seen) > expected_total and provider != "github":
                raise ValueError("Count exceeds total")
            next_page, terminal = None, None
            if provider == "gitlab":
                next_page = gitlab_next_page(h, endpoint, params, page)
                if next_page is None:
                    if expected_total is not None and len(seen) == expected_total:
                        terminal = "STABLE_TOTAL_MATCH"
                    elif expected_total is None and ("x-next-page" in h or "link" in h):
                        terminal = "SERVER_CURSOR_EXHAUSTED"
                    elif expected_total is None and not rows:
                        terminal = "EMPTY_TERMINAL_PAGE"
                    elif expected_total is None:
                        next_page = page+1
            elif provider in {"github", "codeberg"}:
                if "link" in h:
                    next_page = next_link_page(h["link"], endpoint, params)
                if "x-next-page" in h:
                    value = h["x-next-page"].strip()
                    if value and not value.isdecimal():
                        raise ValueError("Invalid next page")
                    explicit = int(value) if value else None
                    if next_page is not None and explicit is not None and next_page != explicit:
                        raise ValueError("Conflicting cursors")
                    if explicit is not None:
                        next_page = explicit
                    elif next_page is not None:
                        raise ValueError("Conflicting terminal cursor")
                if next_page is None:
                    if expected_total is not None and len(seen) == expected_total:
                        terminal = "CURSOR_TERMINAL_UNIQUE_IDS" if provider == "github" and len(totals_seen) > 1 else "STABLE_TOTAL_MATCH"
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
                if provider == "gitlab":
                    out["exhaustive_complete"] = True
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
        if provider == "codeberg" and exc.code == 429:
            out.update(codeberg_retry_fields(exc,clock=wall_clock))
            out.update(rate_limited_complete=bool(out["pages"] and out["rows_observed"]),
                       rate_limit_encountered=True, full_coverage_verified=False)
            if out["rate_limited_complete"]:
                out["terminal_evidence"] = "VERIFIED_PREFIX_RATE_LIMITED"
    except Exception:
        out.update(status="UNVERIFIED_RESPONSE", continuation_verified=False, full_coverage_verified=False, terminal_evidence="INVALID_RESPONSE")
    return out


def bounded_read(provider, read, url, headers, clock, deadline, sleep, *, wall_clock=time.time):
    """Retry Codeberg throttling only; respect server delay and shared budget."""
    for attempt in range(5):
        try:
            return read(url, headers)
        except HTTPError as exc:
            if provider != "codeberg" or exc.code != 429 or attempt == 4:
                raise
            from v2.discovery_provider_requests import _retry_after_seconds
            values={k.lower():str(v).strip() for k,v in (exc.headers or {}).items()}
            raw=values.get("retry-after")
            delay=max(3, 2 ** (attempt + 1))
            now=wall_clock()
            if raw:
                wait=_retry_after_seconds(raw,now=now)
                if wait is None:
                    raise
                delay=max(delay,wait)
            reset=values.get("x-ratelimit-reset")
            if reset and (not raw or values.get("x-ratelimit-remaining")=="0"):
                if not reset.isascii() or not reset.isdecimal() or len(reset)>12:
                    raise
                # Reset is a wall-clock epoch; budget is monotonic.
                delay=max(delay,max(0,int(reset)-int(now)))
            if clock() + delay >= deadline:
                raise
            exc.close()
            sleep(delay)


def identity_digest(value):
    return hashlib.sha256(("github-repository-id:"+str(value)).encode()).hexdigest()

def make_checkpoint(first,last,pending,seen,slices):
    # No credentials, names, URLs or raw repository IDs in artifact.
    return {"version":1,"query":QUERY,"first":first.isoformat(),"last":last.isoformat(),
            "pending":[[a.isoformat(),b.isoformat()] for a,b in pending],
            "completed":list(slices),"identity_hashes":sorted(seen)}

def restore_checkpoint(cp,first,latest):
    if not isinstance(cp,dict) or cp.get("version") != 1 or cp.get("query") != QUERY or cp.get("first") != first.isoformat():
        raise ValueError("Checkpoint scope mismatch")
    last = date.fromisoformat(cp["last"])
    if not first <= last <= latest:
        raise ValueError("Checkpoint horizon mismatch")
    completed = cp["completed"]
    pending = [(date.fromisoformat(a),date.fromisoformat(b)) for a,b in cp["pending"]]
    hashes = cp["identity_hashes"]
    if not isinstance(completed,list) or not isinstance(hashes,list) or any(not isinstance(x,str) or not re.fullmatch(r"[0-9a-f]{64}",x) for x in hashes) or len(set(hashes)) != len(hashes):
        raise ValueError("Invalid checkpoint")
    spans = list(pending)
    total = 0
    for row in completed:
        if row["terminal_evidence"] not in {"STABLE_TOTAL_MATCH", "CURSOR_TERMINAL_UNIQUE_IDS"} or type(row["expected_total"]) is not int or not 0 <= row["expected_total"] <= 1000 or row["rows_observed"] != row["expected_total"] or type(row["pages"]) is not int or row["pages"] < 1:
            raise ValueError("Unverified completed slice")
        total += row["rows_observed"]
        spans.append((date.fromisoformat(row["created_from"]),date.fromisoformat(row["created_to"])))
    cursor = first
    for lo,hi in sorted(spans):
        if lo != cursor or hi < lo or hi > last:
            raise ValueError("Checkpoint gap or overlap")
        cursor = hi+timedelta(days=1)
    if cursor != last+timedelta(days=1) or total != len(hashes):
        raise ValueError("Checkpoint count or horizon mismatch")
    return last,pending,set(hashes),completed

def github_exhaustive_receipt(env, read=read_page, *, clock=time.monotonic,
                              budget_seconds=180, today=None, checkpoint=None, first_date=None):
    """Partition a fixed created-date horizon; never claim an atomic snapshot."""
    start = clock()
    first = first_date or date(2008, 1, 1)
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
    current = None
    try:
        if checkpoint is not None:
            latest = last
            last, pending, seen, completed = restore_checkpoint(checkpoint, first, latest)
            if last < latest:
                pending.insert(0,(last+timedelta(days=1),latest))
                last = latest
            result["slices"] = completed
            result["pages"] = sum(x["pages"] for x in completed)
            result["rows_observed"] = len(seen)
            result["continuation_verified"] = any(x["pages"] > 1 for x in completed)
        while pending:
            remaining = budget_seconds - (clock()-start)
            if remaining <= 0:
                result["terminal_evidence"] = "TIME_BUDGET_EXHAUSTED"
                result["checkpoint"] = make_checkpoint(first,last,pending,seen,result["slices"])
                return result
            lo,hi = pending.pop()
            current = (lo,hi)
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
                current = None
                continue
            slice_ids = set()
            receipt = pagination_receipt("github",env,read,clock=clock,
                        budget_seconds=max(0,budget_seconds-(clock()-start)),
                        query=query,identities=slice_ids)
            if not receipt["full_coverage_verified"] or receipt["rows_observed"] > 1000:
                result["terminal_evidence"] = ("TIME_BUDGET_EXHAUSTED" if receipt["terminal_evidence"] == "TIME_BUDGET_EXHAUSTED" else "SLICE_INCOMPLETE_OR_CHANGED")
                result["checkpoint"] = make_checkpoint(first,last,pending+[current],seen,result["slices"])
                return result
            slice_ids = {identity_digest(x) for x in slice_ids}
            if seen.intersection(slice_ids):
                raise ValueError("Repeated identities across slices")
            seen.update(slice_ids)
            result["pages"] += receipt["pages"]
            result["continuation_verified"] |= receipt["continuation_verified"]
            result["rows_observed"] = len(seen)
            result["slices"].append({"created_from":lo.isoformat(),"created_to":hi.isoformat(),
                "expected_total":receipt["rows_observed"],"probe_total":total,"pages":receipt["pages"],"rows_observed":receipt["rows_observed"],
                "terminal_evidence":receipt["terminal_evidence"]})
            current = None
        result.update(status="NEUTRAL_PAGES_COMPLETE",exhaustive_complete=True,
                      full_coverage_verified=True,terminal_evidence="ALL_CREATED_SLICES_TERMINAL",
                      checkpoint=make_checkpoint(first,last,[],seen,result["slices"]))
    except HTTPError as exc:
        result.update(status="HTTP_"+str(exc.code),terminal_evidence="HTTP_FAILURE")
        result["checkpoint"] = make_checkpoint(first,last,pending+([current] if current else []),seen,result["slices"])
    except Exception:
        result.update(status="UNVERIFIED_RESPONSE",terminal_evidence="INVALID_RESPONSE")
    return result

def codeberg_live_receipt(env, read=read_page, *, clock=time.monotonic, sleep=time.sleep, wall_clock=time.time, cooldown=0, preflight=None):
    # Same origin preflight is an independently scoped API availability receipt,
    # not proof of search coverage. Never re-query during trusted cooldown.
    if cooldown>wall_clock():
        return pagination_receipt("codeberg",env,read,clock=clock,sleep=sleep,wall_clock=wall_clock,codeberg_cooldown=cooldown)
    from v2.package_a_credentials import credential_receipt
    probe = preflight if preflight is not None else credential_receipt("codeberg",env,
        read=lambda url,headers:bounded_read("codeberg",read,url,headers,clock,clock()+90,sleep,wall_clock=wall_clock)[0],clock=wall_clock)
    if probe["status"] not in {"PUBLIC_ENDPOINT_VERIFIED","ACCESS_VERIFIED"}:
        return {"provider":"codeberg","status":probe["status"],"pages":0,
                "rows_observed":0,"full_coverage_verified":False,"continuation_verified":False,
                "terminal_evidence":"API_PREFLIGHT_FAILED",
                **{k:probe[k] for k in ("origin","retry_not_before") if k in probe}}
    sleep(3)
    result = pagination_receipt("codeberg",env,read,clock=clock,sleep=sleep,budget_seconds=300,wall_clock=wall_clock)
    result["api_preflight"] = probe["status"]
    if result["status"] == "HTTP_429":
        # OWNER accepts a controlled stop after verified API availability;
        # this is explicitly not search coverage or a successful search page.
        result["rate_limited_graceful_complete"] = True
        result["acceptance_status"] = "OWNER_ACCEPTED_RATE_LIMIT_EXCEPTION"
    return result


def incremental_github_receipt(env, baseline, read=read_page, *, today=None, clock=time.monotonic):
    """Preserve verified historical scope, read only subsequent creation dates.

    A historical count-only receipt is not a global ID index. Report the two
    scopes separately; do not claim atomic current coverage or combine counts.
    """
    latest = today or datetime.now(timezone.utc).date()
    if (baseline.get("provider") != "github" or
        baseline.get("exhaustive_complete") is not True or
        baseline.get("full_coverage_verified") is not True or
        baseline.get("terminal_evidence") != "ALL_CREATED_SLICES_TERMINAL"):
        raise ValueError("Baseline not terminal")
    slices = baseline["slices"]
    cursor = date(2008,1,1)
    count = pages = 0
    for row in sorted(slices, key=lambda r:r["created_from"]):
        lo,hi = date.fromisoformat(row["created_from"]),date.fromisoformat(row["created_to"])
        if lo != cursor or hi < lo or row["terminal_evidence"] not in {"STABLE_TOTAL_MATCH","CURSOR_TERMINAL_UNIQUE_IDS"}:
            raise ValueError("Invalid baseline ranges")
        if type(row["rows_observed"]) is not int or not 0 <= row["rows_observed"] <= 1000 or row["rows_observed"] != row["expected_total"] or type(row["pages"]) is not int or row["pages"] < 1:
            raise ValueError("Invalid baseline totals")
        count += row["rows_observed"]
        pages += row["pages"]
        cursor = hi+timedelta(days=1)
    if count != baseline["rows_observed"] or pages != baseline["pages"] or cursor > latest+timedelta(days=1):
        raise ValueError("Baseline totals or horizon mismatch")
    out = {"provider":"github","historical_baseline_rows":count,"historical_baseline_pages":pages,
           "historical_through":(cursor-timedelta(days=1)).isoformat(),
           "baseline_verified":True,"incremental_from":cursor.isoformat(),
           "incremental_through":latest.isoformat(),"atomic_snapshot":False,
           "full_coverage_verified":False,"exhaustive_complete":False}
    if cursor > latest:
        out.update(status="NEUTRAL_PAGES_COMPLETE",pages=0,rows_observed=0,
                   exhaustive_complete=True,full_coverage_verified=True,
                   terminal_evidence="NO_NEW_CREATED_DATE_WINDOW")
        return out
    # Reuse the same partitioning logic with the new date range only.
    delta = github_exhaustive_receipt(env,read,clock=clock,budget_seconds=420,today=latest,first_date=cursor)
    out.update(delta)
    out["historical_baseline_rows"] = count
    out["historical_baseline_pages"] = pages
    out["baseline_verified"] = True
    out["historical_through"] = (cursor-timedelta(days=1)).isoformat()
    out["incremental_from"] = cursor.isoformat()
    out["incremental_through"] = latest.isoformat()
    out["atomic_snapshot"] = False
    return out


def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted MAIN push required")
    # Work within one trusted MAIN job; the same existing JSON artifact carries
    # the checkpoint for explicit subsequent trusted invocations. No new workflow permissions.
    prior = Path(os.environ["RUNNER_TEMP"], "package-e-prior", "package-e-pagination.json")
    checkpoint = None
    if prior.is_file():
        previous = json.loads(prior.read_text())
        checkpoint = next((r.get("checkpoint") for r in previous["providers"] if r.get("provider") == "github"), None)
    baseline_file = Path(os.environ["RUNNER_TEMP"], "package-e-baseline", "package-e-pagination.json")
    if baseline_file.is_file():
        baseline_doc = json.loads(baseline_file.read_text())
        baseline = next(r for r in baseline_doc["providers"] if r.get("provider") == "github")
        github = incremental_github_receipt(os.environ,baseline)
        github["baseline_head"] = baseline_doc["head"]
    else:
        github = github_exhaustive_receipt(os.environ, checkpoint=checkpoint, budget_seconds=420)
    # Retry only resumable work within the existing 30-minute MAIN budget.
    if not baseline_file.is_file() and github.get("terminal_evidence") == "TIME_BUDGET_EXHAUSTED" and github.get("checkpoint"):
        github = github_exhaustive_receipt(os.environ, checkpoint=github["checkpoint"], budget_seconds=180)
    temp=Path(os.environ["RUNNER_TEMP"])
    cooldown=prior_codeberg_cooldown(temp)
    preflight=None
    credential=temp/"package-a-credentials.json"
    if credential.is_file():
        preflight=read_codeberg_row(credential,"credentials",os.environ["GITHUB_SHA"])
        cooldown=max(cooldown,preflight.get("retry_not_before",0))
    report = {"head": os.environ.get("GITHUB_SHA"), "providers": [github if p == "github" else codeberg_live_receipt(os.environ,cooldown=cooldown,preflight=preflight) if p == "codeberg" else pagination_receipt(p, os.environ) for p in SPECS if p != "google-custom-search"],
              "channel_discovery": False, "playlist_modified": False, "publication_authorized": False}
    Path(os.environ["RUNNER_TEMP"], "package-e-pagination.json").write_text(json.dumps(report, indent=2))
    print("Neutral pagination receipts saved; full coverage requires terminal evidence.")

if __name__ == "__main__":
    main()
