"""Fixed public Git HEAD observations: GitFlic, GitVerse and SourceHut; no clone or search."""
import hashlib
import time
from http.client import HTTPException
from urllib.error import HTTPError
from v2.shared_url_safe_probe import SafeFetchError
from v2.sourcehut_head_setup import advertised_head, LIMIT, MIME, ENDPOINT as SOURCEHUT_ENDPOINT
from v2.source_provider_setup import read_fixture
from v2.source_setup_failure import setup_failure_reason
from v2.discovery_provider_requests import (
    http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before,
)

ROUTES = {
    "sourcehut": ("https://git.sr.ht", "~sircmpwn/scdoc", SOURCEHUT_ENDPOINT),
    "gitflic": ("https://gitflic.ru", "gitflic/documentation",
                "https://gitflic.ru/project/gitflic/documentation.git/info/refs?service=git-upload-pack"),
    "gitverse": ("https://gitverse.ru", "gitverse/rest-api-description",
                 "https://gitverse.ru/gitverse/rest-api-description.git/info/refs?service=git-upload-pack"),
}
ORIGINS = {provider: route[0] for provider, route in ROUTES.items()}


def reviewed_public_git_head(provider, *, read=None, cooldown=0, clock=time.time):
    if provider not in ROUTES:
        raise ValueError("Unregistered fixed Git HEAD route")
    origin, identity, endpoint = ROUTES[provider]
    row = {"expected_identity": identity, "endpoint": endpoint, "origin": origin,
           "complete_coverage_verified": False, "channel_search_verified": False,
           "configured_api_access_verified": False, "repository_objects_fetched": False}
    if cooldown > clock():
        return dict(row, status="COOLDOWN_ACTIVE", retry_not_before=cooldown, requests=0)
    try:
        mime, body = (read or read_fixture)(endpoint, max_bytes=LIMIT)
        if mime != MIME:
            return dict(row, status="UNEXPECTED_RESPONSE", requests=1)
        revision = advertised_head(body)
        return dict(row, status="PUBLIC_GIT_HEAD_ADVERTISED", requests=1,
                    revision=revision, bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    except HTTPError as error:
        details = http_error_details(error)
        now = clock()
        deadline = retry_not_before(details, now=int(now)) if provider_rate_limited(details) else service_retry_not_before(details, now=now)
        return dict(row, status="HTTP_"+str(error.code), requests=1,
                    **({"retry_not_before": deadline} if deadline else {}))
    except (ValueError, OSError, TypeError, HTTPException, SafeFetchError) as error:
        return dict(row, status="READ_OR_DECODE_ERROR", reason=setup_failure_reason(error), requests=1)
