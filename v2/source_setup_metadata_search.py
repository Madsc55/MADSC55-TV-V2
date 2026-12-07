"""Fixed non-TV metadata searches for the source setup phase. Never reads results' URLs."""
import argparse
import datetime as dt
import hashlib
import json
import time
from pathlib import Path
from urllib.error import HTTPError

from v2.discovery_34 import repository_items, search_url
from v2.discovery_provider_requests import (
    _indicates_throttling, http_error_details, provider_rate_limited, retry_not_before,
)
from v2.source_provider_setup import read_fixture

LIMIT = 256 * 1024
SCOPE = "FIXED_NON_TV_SOURCE_METADATA_OPERATIONS"
FIXTURES = {
    "codeberg": (3, search_url("codeberg", "forgejo"), "forgejo/forgejo"),
    "gitea": (4, "https://gitea.com/api/v1/repos/search?q=helm-chart&limit=10", "gitea/helm-chart"),
    "sourceforge": (5, "https://sourceforge.net/rest/p/sevenzip", "sevenzip"),
    "pagure": (6, "https://pagure.io/api/0/pagure", "pagure"),
    "gitee": (7, "https://gitee.com/api/v5/search/repositories?q=openharmony%2Fdocs&per_page=5", "openharmony/docs"),
    "internet-archive": (7, "https://archive.org/advancedsearch.php?q=identifier%3Aopensource&fl%5B%5D=identifier&rows=1&page=1&output=json", "opensource"),
}


def exact_metadata(provider, doc, expected):
    if provider == "sourceforge":
        return isinstance(doc, dict) and doc.get("shortname") == expected and doc.get("name") == "7-Zip"
    if provider == "pagure":
        return (isinstance(doc, dict) and doc.get("fullname") == expected
                and doc.get("name") == expected and doc.get("private") is False)
    if provider in {"gitea", "codeberg"}:
        rows = repository_items("codeberg", doc)
        field = "full_name"
    elif provider == "gitee":
        rows, field = doc, "full_name"
    else:
        response = doc.get("response") if isinstance(doc, dict) else None
        rows = response.get("docs") if isinstance(response, dict) else None
        field = "identifier"
    if not isinstance(rows, list) or len(rows) > 20:
        raise ValueError("Unexpected search metadata envelope")
    matches = [
        row for row in rows
        if isinstance(row, dict) and row.get(field) == expected
        and (provider == "internet-archive" or row.get("private") is False)
    ]
    return len(matches) == 1


def observe(providers=None, *, cooldowns=None, reader=read_fixture, clock=time.time):
    selected = tuple(dict.fromkeys(FIXTURES if providers is None else providers))
    if not selected or any(p not in FIXTURES for p in selected):
        raise ValueError("Unknown metadata search fixture")
    results = []
    for provider in selected:
        item, url, expected = FIXTURES[provider]
        row = dict(provider=provider, item=item, endpoint=url, expected_identity=expected,
                   operation="PROJECT_IDENTITY" if provider in {"sourceforge", "pagure"} else "METADATA_SEARCH")
        until = (cooldowns or {}).get(provider, 0)
        if type(until) is not int or until < 0:
            raise ValueError("Invalid provider cooldown")
        if until > clock():
            results.append(dict(row, status="COOLDOWN_ACTIVE", retry_not_before=until, requests=0))
            continue
        row["requests"] = 1
        try:
            kind, body = reader(url, max_bytes=LIMIT)
            if not body or len(body) > LIMIT or (kind != "application/json" and not kind.endswith("+json")):
                raise ValueError("Expected bounded JSON")
            doc = json.loads(body)
            throttled_payload = isinstance(doc, dict) and any(
                _indicates_throttling(doc.get(key, "")) for key in ("error", "message")
            )
            if throttled_payload:
                row.update(status="RATE_LIMITED", retry_not_before=retry_not_before({}))
            elif exact_metadata(provider, doc, expected):
                row.update(status=("FIXED_PROJECT_IDENTITY_OK" if row["operation"] == "PROJECT_IDENTITY"
                                   else "FIXED_SEARCH_OK"), sha256=hashlib.sha256(body).hexdigest())
            else:
                row.update(status="EXPECTED_IDENTITY_NOT_OBSERVED")
        except HTTPError as exc:
            details = http_error_details(exc)
            row["http_status"] = exc.code
            if provider_rate_limited(details):
                row.update(status="RATE_LIMITED", retry_not_before=retry_not_before(details))
            else:
                row.update(status="HTTP_BLOCKED")
        except (ValueError, OSError, TypeError):
            row.update(status="RESPONSE_NOT_VERIFIED")
        results.append(row)
    return dict(schema=1, scope=SCOPE, checked_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                results=results, channel_search_ran=False, media_requested=False,
                playlist_modified=False, full_provider_coverage_verified=False)


def read_cooldowns(path):
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("scope") != SCOPE or report.get("channel_search_ran") is not False:
        raise ValueError("Wrong cooldown receipt scope")
    known = {}
    seen = set()
    for row in report.get("results", []):
        provider = row.get("provider")
        if provider not in FIXTURES or provider in seen or row.get("endpoint") != FIXTURES[provider][1]:
            raise ValueError("Invalid cooldown receipt identity")
        seen.add(provider)
        if row.get("status") in {"RATE_LIMITED", "COOLDOWN_ACTIVE"}:
            deadline = row.get("retry_not_before")
            if type(deadline) is not int or deadline <= 0:
                raise ValueError("Invalid cooldown receipt deadline")
            known[provider] = deadline
    return known


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", action="append", choices=tuple(FIXTURES))
    parser.add_argument("--prior-receipt", type=Path)
    args = parser.parse_args()
    report = observe(args.provider, cooldowns=read_cooldowns(args.prior_receipt) if args.prior_receipt else None)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if all(row["status"] in {"FIXED_SEARCH_OK", "FIXED_PROJECT_IDENTITY_OK"} for row in report["results"]) else 2)
