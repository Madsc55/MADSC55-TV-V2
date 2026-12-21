"""Public repository/collection identity lookups for the source setup phase.

The manual smoke command uses fixed public identities. No search, file listing,
file downloads, channel metadata or media requests are implemented here.
"""
import argparse
import datetime as dt
import json
import urllib.error
import http.client
from v2.discovery_provider_requests import (http_error_details, provider_rate_limited,
                                            retry_not_before, service_retry_not_before)
from v2.shared_url_safe_probe import SafeFetchError
from v2.private_source_clients import decode_metadata_json

from .source_provider_setup import FIXTURES, MAX_BYTES, read_fixture


def gitee_repository(doc, identity):
    if (doc.get("full_name") != identity or doc.get("private") is not False
            or doc.get("public") is not True):
        raise ValueError("Gitee public repository identity mismatch")
    repo_id = doc.get("id")
    if type(repo_id) is not int or repo_id <= 0:
        raise ValueError("Missing Gitee repository ID")
    return {"kind": "public_repository", "identifier": identity, "repository_id": repo_id}


def archive_collection(doc, identity):
    metadata = doc.get("metadata")
    if (not isinstance(metadata, dict) or metadata.get("identifier") != identity
            or metadata.get("mediatype") != "collection" or "access-restricted-item" in metadata
            or "is_dark" in metadata or "is_dark" in doc):
        raise ValueError("Internet Archive collection identity or access mismatch")
    return {"kind": "collection", "identifier": identity}


CATALOGUE_REPOSITORIES = {
    "iptv-org": "iptv-org/iptv",
    "free-tv": "Free-TV/IPTV",
    "legal-iptv": "UzunMuhalefet/Legal-IPTV",
    "sphinxroot-iptv": "SphinxRoot/IPTV",
}


# Immutable repository IDs observed through neutral GitHub metadata.
# SphinxRoot is deliberately unpinned while its repository is blocked.
CATALOGUE_REPOSITORY_IDS = {
    "iptv-org": 157616880,
    "free-tv": 357492304,
    "legal-iptv": 750553387,
}


def github_catalogue_repository(doc, identity):
    if (doc.get("full_name") != identity or doc.get("private") is not False
            or doc.get("visibility") != "public" or doc.get("archived") is not False
            or doc.get("disabled") is not False):
        raise ValueError("GitHub catalogue repository identity or availability mismatch")
    repo_id = doc.get("id")
    if type(repo_id) is not int or repo_id <= 0:
        raise ValueError("Missing GitHub catalogue repository ID")
    return {"kind": "public_repository", "identifier": identity, "repository_id": repo_id}


def gitlab_repository(doc, identity):
    if (doc.get("path_with_namespace") != identity or doc.get("visibility") != "public"
            or doc.get("archived") is not False):
        raise ValueError("GitLab public repository identity mismatch")
    repo_id = doc.get("id")
    if type(repo_id) is not int or repo_id <= 0:
        raise ValueError("Missing GitLab repository ID")
    return {"kind": "public_repository", "identifier": identity, "repository_id": repo_id}


def gitlab_runner_public(doc, identity):
    # Anonymous project API responses can omit privileged fields.
    if (doc.get("id") != 250833 or doc.get("path_with_namespace") != identity
            or doc.get("visibility","public") != "public"
            or doc.get("archived",False) is not False):
        raise ValueError("GitLab runner identity mismatch")
    if doc.get("web_url") != "https://gitlab.com/gitlab-org/gitlab-runner":
        raise ValueError("GitLab runner URL mismatch")
    return {"kind":"public_repository_identity","identifier":identity,"repository_id":250833,
            "visibility_field_verified":doc.get("visibility")=="public",
            "archive_field_verified":doc.get("archived") is False}


def forge_version(doc, identity):
    from v2.source_provider_setup import valid_forge_version
    value=doc.get("version")
    if not valid_forge_version(value):
        raise ValueError("Invalid forge API version")
    return {"kind":"forge_api_version","identifier":identity}


def bitbucket_repository(doc, identity):
    if (doc.get("full_name") != identity or doc.get("is_private") is not False
            or doc.get("type") != "repository"):
        raise ValueError("Bitbucket public repository identity mismatch")
    uuid = doc.get("uuid")
    if not isinstance(uuid, str) or not uuid:
        raise ValueError("Missing Bitbucket repository identity")
    return {"kind": "public_repository", "identifier": identity, "repository_uuid": uuid}


def github_fixed_repository(doc, identity):
    return github_catalogue_repository(doc, identity)


def huggingface_model(doc, identity):
    if (doc.get("id") != identity or doc.get("private") is not False
            or doc.get("gated") is not False):
        raise ValueError("Hugging Face public model identity mismatch")
    return {"kind": "public_model", "identifier": identity}


def forge_repository(doc, identity):
    if (doc.get("full_name") != identity or doc.get("private") is not False
            or doc.get("archived") is not False):
        raise ValueError("Forge public repository identity mismatch")
    repo_id = doc.get("id")
    if type(repo_id) is not int or repo_id <= 0:
        raise ValueError("Missing forge repository ID")
    return {"kind": "public_repository", "identifier": identity, "repository_id": repo_id}


def launchpad_distribution(doc, identity):
    if (doc.get("self_link") != identity or doc.get("name") != "ubuntu"
            or doc.get("resource_type_link") != "https://api.launchpad.net/1.0/#distribution"):
        raise ValueError("Launchpad distribution identity mismatch")
    return {"kind": "public_distribution", "identifier": identity}


# Keep historical receipt identities stable. New live diagnostics use distinct IDs.
SETUP_DIAGNOSTIC_REPOSITORIES = {
    "codeberg-forgejo-version": ("https://codeberg.org/api/v1/version", "codeberg.org", forge_version),
    "disroot-forgejo-version": ("https://git.disroot.org/api/v1/version", "git.disroot.org", forge_version),
    "gitea-version-diagnostic": ("https://gitea.com/api/v1/version", "gitea.com", forge_version),
    "gitlab-runner-diagnostic": (
        "https://gitlab.com/api/v4/projects/250833",
        "gitlab-org/gitlab-runner",
        gitlab_runner_public,
    ),
    "bitbucket-python-diagnostic": (
        "https://api.bitbucket.org/2.0/repositories/atlassian/atlassian-frontend-mirror",
        "atlassian/atlassian-frontend-mirror",
        bitbucket_repository,
    ),
}

ADAPTERS = {"launchpad-ubuntu-identity": launchpad_distribution, "github-api": github_fixed_repository, "hugging-face-api": huggingface_model,
            "codeberg-repository": forge_repository, "gitea-repository": forge_repository,
            "gitea-current-repository": forge_repository,
            "gitlab-api": gitlab_repository, "bitbucket": bitbucket_repository,
            "gitee": gitee_repository, "internet-archive": archive_collection,
            **dict.fromkeys(CATALOGUE_REPOSITORIES, github_catalogue_repository),
            **{name: fixture[2] for name, fixture in SETUP_DIAGNOSTIC_REPOSITORIES.items()}}


def verify(provider, read=read_fixture, *, clock=None):
    if provider not in ADAPTERS:
        raise ValueError("Unregistered metadata adapter")
    if provider in CATALOGUE_REPOSITORIES:
        identity = CATALOGUE_REPOSITORIES[provider]
        endpoint = "https://api.github.com/repos/" + identity
    elif provider in SETUP_DIAGNOSTIC_REPOSITORIES:
        endpoint, identity, _ = SETUP_DIAGNOSTIC_REPOSITORIES[provider]
    else:
        endpoint, _, _, identity = FIXTURES[provider]
    try:
        kind, body = read(endpoint)
        if not isinstance(body, bytes) or not body:
            raise ValueError("Missing metadata bytes")
        if len(body) > MAX_BYTES:
            return {"provider": provider, "status": "SIZE_LIMIT"}
        if kind != "application/json" and not kind.endswith("+json"):
            raise ValueError("Expected JSON")
        doc = decode_metadata_json(body)
        if not isinstance(doc, dict):
            raise ValueError("Expected metadata object")
        metadata = ADAPTERS[provider](doc, identity)
        if provider in CATALOGUE_REPOSITORIES:
            pinned = CATALOGUE_REPOSITORY_IDS.get(provider)
            if pinned is None:
                return {"provider":provider,"status":"METADATA_IDENTITY_UNPINNED"}
            if metadata.get("repository_id") != pinned:
                raise ValueError("Catalogue repository ID changed")
    except urllib.error.HTTPError as error:
        if provider in {"codeberg-repository", "github-api", "gitea-current-repository",
                        "disroot-forgejo-version", *CATALOGUE_REPOSITORIES}:
            details = http_error_details(error)
            now = clock() if clock is not None else None
            if provider_rate_limited(details):
                return {"provider": provider, "status": "RATE_LIMITED", "http_status": error.code,
                        "retry_not_before": retry_not_before(details, now=now)}
            deadline = service_retry_not_before(details, now=now)
            if deadline:
                return {"provider": provider, "status": "SERVICE_COOLDOWN", "http_status": error.code,
                        "retry_not_before": deadline}
            return {"provider": provider, "status": f"HTTP_{error.code}"}
        headers = error.headers or {}
        remaining = headers.get("X-RateLimit-Remaining", headers.get("x-ratelimit-remaining"))
        retry_after = headers.get("Retry-After", headers.get("retry-after"))
        error.close()
        result = {"provider": provider, "status": f"HTTP_{error.code}"}
        if error.code in (403, 429):
            result["diagnostic"] = ("RATE_LIMIT" if remaining == "0" or retry_after else "ACCESS_DENIED_OR_SECONDARY_LIMIT")
        return result
    except (OSError, http.client.HTTPException, SafeFetchError) as error:
        return {"provider": provider, "status": "READ_ERROR", "diagnostic": type(error).__name__}
    except ValueError:
        return {"provider": provider, "status": "UNEXPECTED_METADATA"}
    return {"provider": provider, "status": "METADATA_IDENTITY_OK", "metadata": metadata}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", action="append", choices=sorted(ADAPTERS))
    args = parser.parse_args()
    providers = tuple(dict.fromkeys(args.provider or ("gitee", "internet-archive")))
    catalogue_count = sum(p in CATALOGUE_REPOSITORIES for p in providers)
    scope = ("FIXED_PUBLIC_SOURCE_METADATA_IDENTITIES_ONLY" if catalogue_count == len(providers)
             else "MIXED_FIXED_METADATA_IDENTITIES_ONLY" if catalogue_count
             else "NON_TV_SOURCE_METADATA_IDENTITIES_ONLY")
    results = [verify(provider) for provider in providers]
    report = {"schema": 1, "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "scope": scope, "results": results,
              "channel_search_ran": False, "stream_requested": False,
              "search_adapter_acceptance_complete": False}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if all(row["status"] == "METADATA_IDENTITY_OK" for row in results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
