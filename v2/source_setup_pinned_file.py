"""Verify one fixed non-TV file on GitHub and two CDN mirrors."""
import datetime as dt
import hashlib
import json
from urllib.error import HTTPError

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


def observe(reader=read_fixture):
    results = []
    for provider, endpoint in ENDPOINTS.items():
        row = dict(provider=provider, endpoint=endpoint)
        try:
            kind, body = reader(endpoint, max_bytes=MAX_BYTES)
            if kind not in {"text/plain", "application/octet-stream"} or not 0 < len(body) <= MAX_BYTES:
                row["status"] = "UNEXPECTED_RESPONSE"
            else:
                digest = hashlib.sha256(body).hexdigest()
                row.update(sha256=digest, status="PINNED_BYTES_OK" if digest == SHA256 else "CONTENT_MISMATCH")
        except HTTPError as exc:
            with exc:
                row.update(status="HTTP_BLOCKED", http_status=exc.code)
        except (OSError, ValueError):
            row["status"] = "READ_ERROR"
        results.append(row)
    return dict(schema=1, scope=SCOPE, checked_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                revision=REVISION, file=FILE, expected_sha256=SHA256, results=results,
                **dict.fromkeys(FLAGS, False))


def validated_statuses(report):
    if (report.get("schema") != 1 or report.get("scope") != SCOPE
            or report.get("revision") != REVISION or report.get("file") != FILE
            or report.get("expected_sha256") != SHA256 or any(report.get(flag) is not False for flag in FLAGS)):
        raise ValueError("Invalid pinned file receipt")
    out = {}
    for row in report["results"]:
        provider, status = row["provider"], row["status"]
        if (provider in out or provider not in ENDPOINTS or row["endpoint"] != ENDPOINTS[provider]
                or status not in {"PINNED_BYTES_OK", "CONTENT_MISMATCH", "UNEXPECTED_RESPONSE",
                                  "HTTP_BLOCKED", "READ_ERROR"}
                or (status == "PINNED_BYTES_OK" and row.get("sha256") != SHA256)):
            raise ValueError("Invalid pinned file result")
        out[provider] = status
    if out.keys() != ENDPOINTS.keys():
        raise ValueError("Incomplete pinned file receipt")
    return out


if __name__ == "__main__":
    report = observe()
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if set(validated_statuses(report).values()) == {"PINNED_BYTES_OK"} else 2)
