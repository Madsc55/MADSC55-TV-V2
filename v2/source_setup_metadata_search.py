"""Fixed non-TV metadata searches for the source setup phase. Never reads results' URLs."""
import argparse
import datetime as dt
import hashlib
import json
import http.client
from v2.shared_url_safe_probe import SafeFetchError
import time
from pathlib import Path
from urllib.error import HTTPError

from v2.discovery_provider_requests import (
    _indicates_throttling, http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before,
)
from v2.source_provider_setup import read_fixture

LIMIT = 256 * 1024
SCOPE = "FIXED_NON_TV_SOURCE_METADATA_OPERATIONS"
FIXTURES = {
    "codeberg": (3, "https://codeberg.org/api/v1/repos/search?q=forgejo&limit=20", "forgejo/forgejo"),
    "gitea": (4, "https://gitea.com/api/v1/repos/search?q=helm-chart&limit=10", "gitea/helm-chart"),
    "sourceforge": (5, "https://sourceforge.net/rest/p/sevenzip", "sevenzip"),
    "pagure": (6, "https://pagure.io/api/0/pagure", "pagure"),
    "gitee": (7, "https://gitee.com/api/v5/search/repositories?q=openharmony%2Fdocs&per_page=5", "openharmony/docs"),
    "internet-archive": (7, "https://archive.org/advancedsearch.php?q=identifier%3Aopensource&fl%5B%5D=identifier&rows=1&page=1&output=json", "opensource"),
}


PAGURE_ARCHIVE = "https://docs.pagure.org/"
RECHECK_RECEIPT = Path(__file__).parent / "reports" / "non-tv-source-access-recheck-20261207.json"
DEFAULT_PROVIDERS = tuple(FIXTURES)
OWNER_SEARCH = {
    # provider alias: (numeric owner ID, repository ID)
    "gitea-owned": (3, 1285),
    "disroot-owned": (10, 22),
}
FIXTURES.update({
    "gitea-owned": (4, "https://gitea.com/api/v1/repos/search?q=awesome-gitea&uid=3&exclusive=true&private=false&archived=false&limit=5", "gitea/awesome-gitea"),
    "disroot-owned": (4, "https://git.disroot.org/api/v1/repos/search?q=Disroot-Privacy-Policy&uid=10&exclusive=true&private=false&archived=false&limit=5", "Disroot/Disroot-Privacy-Policy"),
    "bitbucket-project": (5, "https://api.bitbucket.org/2.0/repositories/atlassianlabs/atlassian-connect-play-scala", "atlassianlabs/atlassian-connect-play-scala"),
    "framagit-project": (6, "https://framagit.org/api/v4/projects/framasoft%2Fframaforms", "framasoft/framaforms"),
    "codefloe-project": (4, "https://codefloe.com/api/v1/repos/codefloe/pages-example", "codefloe/pages-example"),
    "gitgud-project": (6, "https://gitgud.io/api/v4/projects/47086", "gitgud/ggdl.io"),
    "gitee-project": (7, "https://gitee.com/api/v5/repos/openharmony/docs", "openharmony/docs"),
})
ACCESS_RECHECK_PROVIDERS = {"codeberg": "codeberg", "bitbucket-project": "bitbucket", "pagure": "pagure"}
REPOSITORY_SETUP_PROVIDERS = {"gitea-owned": "gitea", "disroot-owned": "disroot", "framagit-project": "framagit"}


def operation_for(provider):
    if provider in ("sourceforge", "pagure", "framagit-project", "bitbucket-project", "codefloe-project", "gitgud-project", "gitee-project"):
        return "PROJECT_IDENTITY"
    return "OWNER_SCOPED_SEARCH" if provider in OWNER_SEARCH else "METADATA_SEARCH"


def outcome_for(provider):
    return "FIXED_PROJECT_IDENTITY_OK" if operation_for(provider) == "PROJECT_IDENTITY" else "FIXED_SEARCH_OK"


def forge_rows(doc, *, require_ok=False):
    if (not isinstance(doc, dict) or doc.get("ok", not require_ok) is not True
            or "error" in doc or "message" in doc or not isinstance(doc.get("data"), list)):
        raise ValueError("Invalid forge search response")
    return doc["data"]


def exact_metadata(provider, doc, expected):
    if provider in OWNER_SEARCH:
        rows = forge_rows(doc, require_ok=True)
        if len(rows) > 5 or any(not isinstance(row, dict) for row in rows):
            raise ValueError("Invalid owner-scoped search response")
        matches = [row for row in rows if row.get("full_name") == expected]
        if len(matches) != 1:
            return False
        row = matches[0]
        owner = row.get("owner")
        owner_id, repo_id = OWNER_SEARCH[provider]
        return (row.get("id") == repo_id and isinstance(owner, dict) and owner.get("id") == owner_id
                and owner.get("login") == expected.split("/")[0]
                and row.get("private") is False and row.get("archived") is False)
    if provider == "codefloe-project":
        owner = doc.get("owner") if isinstance(doc,dict) else None
        return (isinstance(doc,dict) and doc.get("full_name")==expected
                and type(doc.get("id")) is int and doc["id"]>0
                and doc.get("private") is False and doc.get("archived") is False
                and isinstance(owner,dict) and owner.get("login")=="codefloe"
                and doc.get("html_url")=="https://codefloe.com/codefloe/pages-example")
    if provider == "gitgud-project":
        namespace=doc.get("namespace") if isinstance(doc,dict) else None
        # The anonymous response may omit archived; public project identity
        # remains verifiable, but absence never proves active/archive status.
        return (isinstance(doc,dict) and doc.get("id")==47086
                and doc.get("path_with_namespace")==expected and doc.get("visibility")=="public"
                and ("archived" not in doc or doc["archived"] is False)
                and doc.get("web_url")=="https://gitgud.io/gitgud/ggdl.io"
                and isinstance(namespace,dict) and namespace.get("id")==145528
                and namespace.get("full_path")=="gitgud" and namespace.get("kind")=="group")
    if provider == "gitee-project":
        from v2.source_metadata_adapters import gitee_repository
        return isinstance(doc,dict) and gitee_repository(doc,expected)["repository_id"]==10919030
    if provider == "framagit-project":
        return (isinstance(doc, dict) and doc.get("path_with_namespace") == expected
                and doc.get("id") == 74147 and doc.get("visibility") == "public")
    if provider == "bitbucket-project":
        return (isinstance(doc, dict) and doc.get("full_name") == expected
                and doc.get("uuid") == "{fcd3fec5-1530-49d5-a0fc-df847e4c18b6}"
                and doc.get("is_private") is False and doc.get("type") == "repository"
                and doc.get("scm") == "git")
    if provider == "sourceforge":
        return isinstance(doc, dict) and doc.get("shortname") == expected and doc.get("name") == "7-Zip"
    if provider == "pagure":
        return (isinstance(doc, dict) and doc.get("fullname") == expected
                and doc.get("name") == expected and doc.get("private") is False)
    if provider in {"gitea", "codeberg"}:
        rows = forge_rows(doc)
        field = "full_name"
    elif provider == "gitee":
        from v2.source_metadata_adapters import gitee_repository
        if not isinstance(doc, list) or len(doc)>5 or any(not isinstance(row,dict) for row in doc):
            raise ValueError("Invalid Gitee search response")
        matches=[row for row in doc if row.get("full_name")==expected]
        if len(matches)!=1:
            return False
        proof=gitee_repository(matches[0],expected)
        return expected!="openharmony/docs" or proof["repository_id"]==10919030
    else:
        response = doc.get("response") if isinstance(doc, dict) else None
        if not isinstance(response,dict) or "error" in response or "errors" in response:
            raise ValueError("Invalid archive search response")
        rows = response.get("docs")
        field = "identifier"
    if not isinstance(rows, list) or len(rows) > 20:
        raise ValueError("Unexpected search metadata envelope")
    if provider=="internet-archive" and (len(rows)>1 or any(not isinstance(row,dict) for row in rows)
            or ("numFound" in response and (type(response["numFound"]) is not int or response["numFound"]!=len(rows)))):
        return False
    matches = [
        row for row in rows
        if isinstance(row, dict) and row.get(field) == expected
        and (provider == "internet-archive" or row.get("private") is False)
    ]
    return len(matches) == 1


def observe(providers=None, *, cooldowns=None, reader=read_fixture, clock=None):
    clock = clock or time.time
    selected = tuple(dict.fromkeys(DEFAULT_PROVIDERS if providers is None else providers))
    if not selected or any(p not in FIXTURES for p in selected):
        raise ValueError("Unknown metadata search fixture")
    families = {p: REPOSITORY_SETUP_PROVIDERS.get(p, p) for p in FIXTURES}
    if len({families[p] for p in selected}) != len(selected):
        raise ValueError("Select one fixture per provider")
    results = []
    for provider in selected:
        item, url, expected = FIXTURES[provider]
        row = dict(provider=provider, item=item, endpoint=url, expected_identity=expected,
                   operation=operation_for(provider))
        if provider == "pagure":
            results.append(dict(row, status="RETIRED_STATIC", requests=0, archive_reference=PAGURE_ARCHIVE))
            continue
        deadlines = [(cooldowns or {}).get(key, 0) for key, family in families.items()
                     if family == families[provider]]
        if any(type(deadline) is not int or deadline < 0 for deadline in deadlines):
            raise ValueError("Invalid provider cooldown")
        until = max(deadlines)
        if until > clock():
            results.append(dict(row, status="COOLDOWN_ACTIVE", retry_not_before=until, requests=0))
            continue
        row["requests"] = 1
        try:
            kind, body = reader(url, max_bytes=LIMIT)
            if not body or len(body) > LIMIT or (kind != "application/json" and not kind.endswith("+json")):
                raise ValueError("Expected bounded JSON")
            def unique_keys(pairs):
                out={}
                for key,value in pairs:
                    if key in out:
                        raise ValueError("Ambiguous metadata key")
                    out[key]=value
                return out
            doc = json.loads(body, object_pairs_hook=unique_keys)
            throttled_payload = isinstance(doc, dict) and any(
                _indicates_throttling(doc.get(key, "")) for key in ("error", "message")
            )
            if throttled_payload:
                row.update(status="RATE_LIMITED", retry_not_before=retry_not_before({},now=clock()))
            elif isinstance(doc,dict) and ("error" in doc or "errors" in doc):
                row.update(status="RESPONSE_NOT_VERIFIED")
            elif exact_metadata(provider, doc, expected):
                row.update(status=outcome_for(provider), sha256=hashlib.sha256(body).hexdigest())
                if provider=="gitgud-project":
                    row.update(namespace_id=145528,archival_status_verified=doc.get("archived") is False)
            else:
                row.update(status="EXPECTED_IDENTITY_NOT_OBSERVED")
        except HTTPError as exc:
            details = http_error_details(exc)
            row["http_status"] = exc.code
            if provider_rate_limited(details):
                row.update(status="RATE_LIMITED", retry_not_before=retry_not_before(details,now=clock()))
            else:
                deadline=service_retry_not_before(details,now=clock())
                if deadline:
                    row.update(status="SERVICE_COOLDOWN", retry_not_before=deadline)
                else:
                    row.update(status="HTTP_BLOCKED")
        except (ValueError, OSError, TypeError, http.client.HTTPException, SafeFetchError):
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
        if row.get("status") in {"RATE_LIMITED", "COOLDOWN_ACTIVE", "SERVICE_COOLDOWN"}:
            deadline = row.get("retry_not_before")
            if type(deadline) is not int or deadline <= 0:
                raise ValueError("Invalid cooldown receipt deadline")
            known[provider] = deadline
    return known


def combined_cooldowns(paths):
    known = {}
    for path in paths:
        for provider, deadline in read_cooldowns(path).items():
            known[provider] = max(deadline, known.get(provider, 0))
    return known


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", action="append", choices=tuple(FIXTURES))
    parser.add_argument("--prior-receipt", type=Path, action="append", default=[])
    args = parser.parse_args()
    baselines = [RECHECK_RECEIPT] if RECHECK_RECEIPT.is_file() else []
    report = observe(args.provider, cooldowns=combined_cooldowns([*baselines, *args.prior_receipt]))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if all(row["status"] in {"FIXED_SEARCH_OK", "FIXED_PROJECT_IDENTITY_OK"} for row in report["results"]) else 2)
