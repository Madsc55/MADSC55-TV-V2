"""Fixed paste-service setup observations. No paste IDs, API writes or discovery."""
import re
from v2.source_provider_setup import FIXTURES, check_provider

ROUTES = {
    "pastebin": (("pastebin", "API_DOCUMENTATION_ONLY"),),
    "rentry": (("rentry", "HOMEPAGE_ONLY"),),
    "dpaste": (("dpaste-connection", "HOMEPAGE_ONLY"), ("dpaste", "API_DOCUMENTATION_ONLY")),
}

def public_paste_setup(provider, *, checker=check_provider):
    """Observe only reviewed, exact public documents; homepage is not API proof."""
    if provider not in ROUTES:
        raise ValueError("Unregistered paste provider")
    observations = []
    for fixture, scope in ROUTES[provider]:
        endpoint = FIXTURES[fixture][0]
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
    return {"provider": provider, "observations": observations,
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
