"""Fixed paste-service setup observations. No paste IDs, API writes or discovery."""
import re
import time
from urllib.error import HTTPError
from v2.source_provider_setup import FIXTURES, MAX_BYTES, check_provider, read_fixture, response_matches
from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before

ROUTES = {
    "pastebin": (("pastebin", "API_DOCUMENTATION_ONLY"),),
    "rentry": (("rentry", "HOMEPAGE_ONLY"),),
    "dpaste": (("dpaste-connection", "HOMEPAGE_ONLY"), ("dpaste", "API_DOCUMENTATION_ONLY")),
}

DP_CURRENT_DOCS="https://docs.dpaste.org/api/"
DP_CURRENT_FIXTURE="dpaste-docs"


def reviewed_paste_checker(fixture, *, reader=read_fixture, clock=time.time):
    details = {}
    def observed(url):
        try:
            return reader(url)
        except HTTPError as exc:
            details.update(http_error_details(exc))
            raise
    if fixture==DP_CURRENT_FIXTURE:
        result={"provider":fixture,"endpoint":DP_CURRENT_DOCS,"status":"UNEXPECTED_RESPONSE"}
        try:
            kind,body=observed(DP_CURRENT_DOCS)
            if isinstance(body,bytes) and 0<len(body)<=MAX_BYTES and response_matches("html-title","","API - Dpaste Documentation",kind,body):
                result["status"]="SETUP_FIXTURE_OK"
        except HTTPError as exc:
            result["status"]="HTTP_"+str(exc.code)
        except (OSError,ValueError,TypeError):
            result["status"]="READ_OR_DECODE_ERROR"
    else:
        result = check_provider(fixture,read=observed)
    if details:
        deadline = retry_not_before(details,now=int(clock())) if provider_rate_limited(details) else service_retry_not_before(details,now=clock())
        if deadline:
            result["retry_not_before"]=deadline
    return result


def public_paste_setup(provider, *, checker=check_provider, cooldown=0, clock=time.time,current_docs=False):
    """Observe only reviewed, exact public documents; homepage is not API proof."""
    if provider not in ROUTES:
        raise ValueError("Unregistered paste provider")
    observations = []
    deadline = cooldown if cooldown>clock() else 0
    blocked_status = "COOLDOWN_ACTIVE" if deadline else None
    routes=(("dpaste-connection","HOMEPAGE_ONLY"),(DP_CURRENT_FIXTURE,"API_DOCUMENTATION_ONLY")) if provider=="dpaste" and current_docs else ROUTES[provider]
    for fixture, scope in routes:
        endpoint = DP_CURRENT_DOCS if fixture==DP_CURRENT_FIXTURE else FIXTURES[fixture][0]
        if blocked_status:
            observations.append({"fixture":fixture,"endpoint":endpoint,"scope":scope,
                                 "status":"COOLDOWN_ACTIVE" if deadline else "SKIPPED_AFTER_DENIAL"})
            continue
        try:
            result = checker(fixture)
            status = result.get("status")
            if (result.get("provider") != fixture or result.get("endpoint") != endpoint
                    or not isinstance(status, str) or
                    (status not in {"SETUP_FIXTURE_OK", "UNEXPECTED_RESPONSE", "SIZE_LIMIT", "READ_OR_DECODE_ERROR"}
                     and not re.fullmatch(r"HTTP_[1-5][0-9]{2}", status))):
                status = "UNVERIFIED_RECEIPT"
        except Exception:
            status = "READ_OR_DECODE_ERROR"
        observations.append({"fixture": fixture, "endpoint": endpoint, "scope": scope, "status": status})
        if status in {"HTTP_403","HTTP_429","HTTP_503"}:
            blocked_status=status
            wait=result.get("retry_not_before")
            if type(wait) is int and wait>clock():
                deadline=wait
    return {"provider": provider, "observations": observations,
            **({"retry_not_before":deadline,"cooldown_status":blocked_status} if deadline else {}),
            "public_document_observed": any(r["status"] == "SETUP_FIXTURE_OK" for r in observations),
            "api_documentation_observed": any(r["scope"] == "API_DOCUMENTATION_ONLY" and r["status"] == "SETUP_FIXTURE_OK" for r in observations),
            "api_access_verified": False, "approved_catalogue_read_verified": False,
            "paste_read_or_created": False, "channel_search_ran": False, "full_provider_acceptance": False}


def historical_access_status(report):
    """Do not carry an unrelated domain's failure into the approved provider."""
    if (not isinstance(report, dict) or report.get("scope") != "FIXED_PROVIDER_PUBLIC_DOC_OR_HOME_GET_ONLY"
            or any(report.get(k) is not False for k in ("credentials_used", "paste_read_or_created", "channel_search_ran"))):
        raise ValueError("Wrong historical receipt scope")
    rows = report.get("results")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Invalid historical results")
    out = {}
    for row in rows:
        provider = row.get("provider")
        if not isinstance(provider, str) or provider not in ROUTES or provider in out or row.get("method") != "GET":
            raise ValueError("Invalid historical provider")
        approved = {FIXTURES[fixture][0] for fixture, _ in ROUTES[provider]}
        if row.get("url") not in approved:
            out[provider] = "UNAPPROVED_HISTORICAL_ENDPOINT"
        elif row.get("error_type") == "URLError":
            out[provider] = "HISTORICAL_CONNECTION_UNVERIFIED"
        else:
            out[provider] = "HISTORICAL_OUTCOME_REQUIRES_REVIEW"
    if set(out) != set(ROUTES):
        raise ValueError("Incomplete historical paste receipt")
    return out
