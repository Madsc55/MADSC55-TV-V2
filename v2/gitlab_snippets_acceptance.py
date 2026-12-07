#!/usr/bin/env python3
"""Read-only, bounded acceptance for GitLab.com sources during non-TV setup."""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
from urllib.error import HTTPError
from urllib.request import build_opener, Request

from v2.source_provider_setup import NoRedirect

ROOT = "https://gitlab.com/api/v4"
PROJECT = ROOT + "/projects/gitlab-org%2Fgitlab"
PUBLIC = ROOT + "/snippets/public?per_page=1"
# GitLab's own Markdown handbook links this neutral Hello World fixture.
PROJECT_FIXTURE = ROOT + "/projects/gitlab-org%2Fgitlab-foss/snippets/1717978"
PROJECT_RAW = PROJECT_FIXTURE + "/raw"
PROJECT_FIXTURE_SHA256 = "dd0190ca4cb241e43ec48d4e1b0d4ff4ebbde5b9e552376e536317cacf36efda"
REPOSITORY_FILE = PROJECT + "/repository/files/README.md"
REPOSITORY_METADATA = REPOSITORY_FILE + "?ref=master"
REPOSITORY_RAW = re.compile(re.escape(REPOSITORY_FILE + "/raw?ref=") + r"[0-9a-f]{40}")
PUBLIC_WITHOUT_TOKEN = (PROJECT, PROJECT_FIXTURE, PROJECT_RAW, REPOSITORY_METADATA)
LIMIT = 256 * 1024
DIGEST = re.compile(r"[0-9a-f]{64}")
SNIPPET = re.compile(re.escape(ROOT) + r"/snippets/[1-9][0-9]{0,15}(?:/raw)?")


def read_endpoint(url, *, token=None):
    public = url in PUBLIC_WITHOUT_TOKEN or REPOSITORY_RAW.fullmatch(url) is not None
    if not public and url != PUBLIC and not SNIPPET.fullmatch(url):
        raise ValueError("Unregistered GitLab API endpoint")
    headers = {"Accept": "application/json, text/plain, application/octet-stream",
               "User-Agent": "MADSC55-TV-V2 GitLab source acceptance"}
    if token is not None:
        if public or not re.fullmatch(r"[!-~]{1,512}", token):
            raise ValueError("Unexpected GitLab credential")
        headers["PRIVATE-TOKEN"] = token
    req = Request(url, headers=headers, method="GET")
    with build_opener(NoRedirect()).open(req, timeout=10) as response:
        return response.headers.get_content_type(), response.read(LIMIT + 1)


def _step(rows, reader, name, url, expected, validate, *, credential=None):
    try:
        kind, body = reader(url, token=credential)
        if not body or len(body) > LIMIT:
            raise ValueError("Response exceeds fixture bounds")
        if expected == "json":
            if kind != "application/json" and not kind.endswith("+json"):
                raise ValueError("Expected JSON")
            value = json.loads(body)
        else:
            if kind not in {"text/plain", "application/octet-stream"}:
                raise ValueError("Expected download bytes")
            value = body
        if not validate(value):
            raise ValueError("Response did not prove the operation")
        rows.append(dict(check=name, status="PASS", sha256=hashlib.sha256(body).hexdigest()))
        return True
    except HTTPError as exc:
        rows.append(dict(check=name, status="BLOCKED", reason=f"HTTP_{exc.code}"))
        exc.close()
    except (OSError, ValueError, TypeError, KeyError):
        rows.append(dict(check=name, status="BLOCKED", reason="RESPONSE_NOT_VERIFIED"))
    return False

def observe_public_project_fixture(*, reader=read_endpoint):
    """Verify one public project snippet; never substitute for the global API."""
    rows = []
    matches = lambda doc: (isinstance(doc, dict) and doc.get("id") == 1717978
                           and doc.get("project_id") == 13083 and doc.get("visibility") == "public"
                           and doc.get("file_name") == "hello-world.html")
    if _step(rows, reader, "public_project_snippet_identity", PROJECT_FIXTURE, "json", matches):
        _step(rows, reader, "project_raw_matches_pinned_sha256", PROJECT_RAW, "raw",
              lambda data: hashlib.sha256(data).hexdigest() == PROJECT_FIXTURE_SHA256)
    complete = len(rows) == 2 and all(r["status"] == "PASS" for r in rows)
    return dict(schema=1, scope="GITLAB_PUBLIC_PROJECT_SNIPPET_FIXTURE_ONLY",
                checked_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                status="PASS" if complete else "BLOCKED", results=rows,
                global_snippet_listing_verified=False, channel_discovery_ran=False,
                media_requested=False, playlist_modified=False)


def _project_identity(doc):
    # Anonymous public metadata can omit "archived"; this is an identity check.
    return (isinstance(doc, dict) and doc.get("path_with_namespace") == "gitlab-org/gitlab"
            and doc.get("id") == 278964 and doc.get("visibility") == "public"
            and doc.get("archived", False) is False)


def observe_public_repository(*, reader=read_endpoint):
    """Prove a public repository file via identity, revision and SHA-256."""
    rows, binding = [], {}

    def metadata(doc):
        if not isinstance(doc, dict) or doc.get("file_path") != "README.md":
            return False
        revision, digest, size = doc.get("commit_id"), doc.get("content_sha256"), doc.get("size")
        if (not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision)
                or not isinstance(digest, str) or not DIGEST.fullmatch(digest)
                or type(size) is not int or not 1 <= size <= LIMIT):
            return False
        binding.update(revision=revision, digest=digest, size=size)
        return True

    if (_step(rows, reader, "public_repository_identity", PROJECT, "json", _project_identity)
            and _step(rows, reader, "bind_file_revision_and_digest", REPOSITORY_METADATA, "json", metadata)):
        _step(rows, reader, "read_pinned_repository_file", REPOSITORY_FILE + "/raw?ref=" + binding["revision"],
              "raw", lambda data: len(data) == binding["size"]
              and hashlib.sha256(data).hexdigest() == binding["digest"])
    complete = len(rows) == 3 and all(r["status"] == "PASS" for r in rows)
    return dict(schema=1, scope="GITLAB_PUBLIC_REPOSITORY_FIXTURE_ONLY",
                checked_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                status="PASS" if complete else "BLOCKED", results=rows,
                fixture_revision=binding.get("revision"), global_snippet_listing_verified=False,
                channel_discovery_ran=False, media_requested=False, playlist_modified=False)


def observe(*, token=None, fixture_id=None, fixture_sha256=None, reader=read_endpoint):
    """Check repository identity, a bounded public window and an approved public fixture."""
    if (fixture_id is None) != (fixture_sha256 is None):
        raise ValueError("A fixture ID and its expected SHA-256 must be supplied together")
    if fixture_id is not None and (type(fixture_id) is not int or not 1 <= fixture_id < 10**16
                                   or not isinstance(fixture_sha256, str) or not DIGEST.fullmatch(fixture_sha256)):
        raise ValueError("Invalid fixed fixture")
    rows = []

    def public_sample(doc):
        return (isinstance(doc, list) and len(doc) == 1 and isinstance(doc[0], dict)
                and type(doc[0].get("id")) is int and doc[0]["id"] > 0
                and doc[0].get("visibility") == "public")

    project_ok = _step(rows, reader, "public_repository_identity", PROJECT, "json", _project_identity)
    if not token:
        rows.append(dict(check="public_snippets_listing", status="BLOCKED", reason="READ_API_CREDENTIAL_REQUIRED"))
    elif project_ok and _step(rows, reader, "public_snippets_listing", PUBLIC, "json", public_sample, credential=token):
        if fixture_id is None:
            rows.append(dict(check="approved_public_snippet", status="BLOCKED", reason="FIXTURE_REQUIRED"))
        else:
            url = ROOT + "/snippets/" + str(fixture_id)
            if _step(rows, reader, "approved_public_snippet", url, "json",
                    lambda doc: isinstance(doc, dict) and type(doc.get("id")) is int
                    and doc["id"] == fixture_id and doc.get("visibility") == "public", credential=token):
                _step(rows, reader, "raw_matches_approved_sha256", url + "/raw", "raw",
                     lambda body: hashlib.sha256(body).hexdigest() == fixture_sha256, credential=token)

    return dict(schema=1, scope="GITLAB_NON_TV_SOURCE_OPERATIONS_ONLY",
                checked_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                status="PASS" if len(rows) == 4 and all(r["status"] == "PASS" for r in rows) else "BLOCKED",
                results=rows, channel_discovery_ran=False, media_requested=False, playlist_modified=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--public-project-fixture", action="store_true")
    mode.add_argument("--public-repository", action="store_true")
    parser.add_argument("--public-fixture-id", type=int)
    parser.add_argument("--fixture-sha256")
    args = parser.parse_args()
    if (args.public_project_fixture or args.public_repository) and (args.public_fixture_id is not None or args.fixture_sha256 is not None):
        parser.error("The fixed public project check does not take a separate fixture")
    try:
        report = (observe_public_repository() if args.public_repository else
                  observe_public_project_fixture() if args.public_project_fixture else
                  observe(token=os.getenv("GITLAB_READ_API_TOKEN"),
                          fixture_id=args.public_fixture_id, fixture_sha256=args.fixture_sha256))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if report["status"] == "PASS" else 2)
