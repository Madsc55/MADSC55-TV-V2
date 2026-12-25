"""Verify one fixed non-TV file on GitHub and two CDN mirrors."""
import datetime as dt
import hashlib
import json
import time
from http.client import HTTPException
from urllib.error import HTTPError
from v2.shared_url_safe_probe import SafeFetchError

from v2.source_provider_setup import read_fixture

REVISION = "d958809c972620b94404be477168c178a5fa3fcc"
FILE = "Global/macOS.gitignore"
SHA256 = "7f5b14d9528c1aa2bf5f5071f6ef2bf41815282b14a2f7e0b0946c6c50d99c72"
MAX_BYTES = 16_384
SCOPE = "FIXED_NON_TV_PINNED_FILE_ONLY"
ENDPOINTS = {
    "github-raw": f"https://raw.githubusercontent.com/github/gitignore/{REVISION}/{FILE}",
    "jsdelivr": f"https://cdn.jsdelivr.net/gh/github/gitignore@{REVISION}/{FILE}",
    "statically": f"https://cdn.statically.io/gh/github/gitignore@{REVISION}/{FILE}",
}
FLAGS = ("channel_search_ran", "stream_requested", "playlist_modified", "full_provider_coverage_verified")


def check_pinned(provider, reader=read_fixture, *, max_bytes=MAX_BYTES, cooldown=0, clock=time.time):
    if provider not in ENDPOINTS:
        raise ValueError("Unregistered pinned file mirror")
    endpoint = ENDPOINTS[provider]
    row = dict(provider=provider, endpoint=endpoint)
    if type(max_bytes) is not int or not 0 < max_bytes <= MAX_BYTES:
        raise ValueError("Invalid pinned file size bound")
    if cooldown>clock():
        return dict(row,status="COOLDOWN_ACTIVE",retry_not_before=cooldown)
    try:
        kind, body = reader(endpoint, max_bytes=max_bytes)
        if (kind not in {"text/plain", "application/octet-stream"} or not isinstance(body, bytes)
                or not 0 < len(body) <= max_bytes):
            row["status"] = "UNEXPECTED_RESPONSE"
        else:
            digest = hashlib.sha256(body).hexdigest()
            row.update(sha256=digest, status="PINNED_BYTES_OK" if digest == SHA256 else "CONTENT_MISMATCH",
                       bytes=len(body),git_blob_sha=hashlib.sha1(b"blob "+str(len(body)).encode("ascii")+b"\0"+body).hexdigest())
    except HTTPError as exc:
        from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before
        code=exc.code
        details=http_error_details(exc)
        row.update(status="HTTP_BLOCKED", http_status=code)
        deadline=retry_not_before(details,now=int(clock())) if provider_rate_limited(details) else service_retry_not_before(details,now=clock())
        if deadline:
            row["retry_not_before"]=deadline
    except (OSError, ValueError, TypeError, HTTPException, SafeFetchError):
        row["status"] = "READ_ERROR"
    return row


def observe(reader=read_fixture):
    results = [check_pinned(provider, reader) for provider in ENDPOINTS]
    return dict(schema=1, scope=SCOPE, checked_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                revision=REVISION, file=FILE, expected_sha256=SHA256, results=results,
                **dict.fromkeys(FLAGS, False))


def validated_statuses(report):
    if (report.get("schema") != 1 or report.get("scope") != SCOPE
            or report.get("revision") != REVISION or report.get("file") != FILE
            or report.get("expected_sha256") != SHA256 or any(report.get(flag) is not False for flag in FLAGS)):
        raise ValueError("Invalid pinned file receipt")
    import re
    rows = report.get("results")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Invalid pinned file results")
    out = {}
    for row in rows:
        provider, status = row.get("provider"), row.get("status")
        if not isinstance(provider, str) or not isinstance(status, str):
            raise ValueError("Invalid pinned file result identity")
        if (provider in out or provider not in ENDPOINTS or row.get("endpoint") != ENDPOINTS[provider]
                or status not in {"PINNED_BYTES_OK", "CONTENT_MISMATCH", "UNEXPECTED_RESPONSE",
                                  "HTTP_BLOCKED", "READ_ERROR"}
                or (status == "PINNED_BYTES_OK" and row.get("sha256") != SHA256)
                or (status == "CONTENT_MISMATCH" and (not isinstance(row.get("sha256"), str)
                    or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]) or row["sha256"] == SHA256))
                or (status == "HTTP_BLOCKED" and (type(row.get("http_status")) is not int
                    or not 100 <= row["http_status"] <= 599 or row["http_status"] == 200))):
            raise ValueError("Invalid pinned file result")
        out[provider] = status
    if out.keys() != ENDPOINTS.keys():
        raise ValueError("Incomplete pinned file receipt")
    return out


if __name__ == "__main__":
    report = observe()
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if set(validated_statuses(report).values()) == {"PINNED_BYTES_OK"} else 2)
