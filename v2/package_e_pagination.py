"""MAIN-only neutral API pagination receipts, never channel search or result URL fetch."""
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError
from v2.private_source_clients import api_read, required

# Fixed neutral metadata queries; no caller-controlled endpoint or query.
SPECS = {
    "github": ("https://api.github.com/search/repositories", "GITHUB_READ_API_TOKEN", "Authorization", "Bearer "),
    "gitlab": ("https://gitlab.com/api/v4/projects", "GITLAB_READ_API_TOKEN", "PRIVATE-TOKEN", ""),
    "codeberg": ("https://codeberg.org/api/v1/repos/search", "CODEBERG_READ_API_TOKEN", "Authorization", "token "),
    "brave-search": ("https://api.search.brave.com/res/v1/web/search", "BRAVE_SEARCH_API_KEY", "X-Subscription-Token", ""),
    "google-custom-search": ("https://customsearch.googleapis.com/customsearch/v1", "GOOGLE_CUSTOM_SEARCH_API_KEY", "X-Goog-Api-Key", ""),
}
QUERY = "python documentation"

def pagination_receipt(provider, env, read=api_read):
    endpoint, key, header, prefix = SPECS[provider]
    out = {"provider": provider, "status": "MISSING_CONFIGURATION", "pages": 0,
           "continuation_verified": False, "full_coverage_verified": False}
    if not env.get(key) or (provider == "google-custom-search" and not env.get("GOOGLE_CUSTOM_SEARCH_ENGINE_ID")):
        return out
    try:
        token = required(env, key)
        if len(token) > 4096:
            raise ValueError("Invalid credential")
        seen = set()
        for page in range(1, 11):
            params = {"q": QUERY, "page": page, "per_page": 2}
            if provider == "gitlab":
                params = {"search": QUERY, "page": page, "per_page": 2, "visibility": "public"}
            elif provider == "codeberg":
                params = {"q": QUERY, "page": page, "limit": 2}
            elif provider == "brave-search":
                params = {"q": QUERY, "count": 2, "offset": page - 1}
            elif provider == "google-custom-search":
                params = {"q": QUERY, "cx": required(env, "GOOGLE_CUSTOM_SEARCH_ENGINE_ID"), "num": 2, "start": 1 + (page - 1)*2}
            raw = read(endpoint + "?" + urlencode(params), {header: prefix + token})
            if not isinstance(raw, bytes) or not 0 < len(raw) <= 2_000_000:
                raise ValueError("Invalid response size")
            doc = json.loads(raw)
            if provider == "github":
                if doc.get("incomplete_results") is not False:
                    raise ValueError("Incomplete metadata")
                rows = doc["items"]
            elif provider == "gitlab":
                rows = doc
            elif provider == "codeberg":
                if doc.get("ok") is not True:
                    raise ValueError("Incomplete metadata")
                rows = doc["data"]
            elif provider == "brave-search":
                rows = doc["web"]["results"]
            else:
                rows = doc["items"]
            if not isinstance(rows, list) or not 0 <= len(rows) <= 2 or any(not isinstance(r, dict) for r in rows):
                raise ValueError("Invalid page")
            field = "url" if provider == "brave-search" else "link" if provider == "google-custom-search" else "id"
            ids = [r.get(field) for r in rows]
            if any(type(x) not in (int, str) or not x for x in ids) or len(set(ids)) != len(ids) or seen.intersection(ids):
                raise ValueError("Repeated or invalid page identities")
            seen.update(ids)
            out["pages"] += 1
            out["continuation_verified"] = page > 1 and bool(ids)
            if provider == "github":
                total = doc.get("total_count")
                if type(total) is int and total >= 0 and len(seen) == total:
                    out.update(status="NEUTRAL_PAGES_COMPLETE", full_coverage_verified=True)
                    return out
            elif provider in {"gitlab", "codeberg"} and len(rows) < 2:
                out.update(status="NEUTRAL_PAGES_COMPLETE", full_coverage_verified=True)
                return out
            elif provider == "brave-search" and doc.get("query", {}).get("more_results_available") is False:
                out.update(status="NEUTRAL_PAGES_COMPLETE", full_coverage_verified=True)
                return out
            elif provider == "google-custom-search" and isinstance(doc.get("queries"), dict) and "nextPage" not in doc["queries"]:
                total = doc.get("searchInformation", {}).get("totalResults")
                if isinstance(total, str) and total.isdecimal() and int(total) == len(seen):
                    out.update(status="NEUTRAL_PAGES_COMPLETE", full_coverage_verified=True)
                    return out
            if not rows:
                break
        out.update(status="NEUTRAL_PAGES_PARTIAL")
    except HTTPError as exc:
        out["status"] = "HTTP_" + str(exc.code)
    except Exception:
        out.update(status="UNVERIFIED_RESPONSE", continuation_verified=False, full_coverage_verified=False)
    return out

def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted MAIN push required")
    report = {"head": os.environ.get("GITHUB_SHA"), "providers": [pagination_receipt(p, os.environ) for p in SPECS],
              "channel_discovery": False, "playlist_modified": False, "publication_authorized": False}
    Path(os.environ["RUNNER_TEMP"], "package-e-pagination.json").write_text(json.dumps(report, indent=2))
    print("Neutral pagination receipts saved; full coverage is not claimed.")

if __name__ == "__main__":
    main()
