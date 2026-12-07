#!/usr/bin/env python3
"""Read-only operational acceptance of fixed, non-TV GitHub and Gist fixtures."""
import datetime as dt
import hashlib
import json
import re
from urllib.error import HTTPError

from v2.discovery_34 import incomplete_repository_response, repository_items, search_url
from v2.source_provider_setup import read_fixture, response_matches

REPO = "github/gitignore"
FILE = "Global/macOS.gitignore"
SEARCH = search_url("github", "repo:" + REPO)
TREE = "https://api.github.com/repos/" + REPO + "/git/trees/main?recursive=1"
RAW = "https://raw.githubusercontent.com/" + REPO + "/main/" + FILE
GIST_LIST = "https://api.github.com/gists/public?per_page=1"
GIST_ID = "6cad326836d38bd3a7ae"
GIST = "https://api.github.com/gists/" + GIST_ID
GIST_FILE = "hello_world.rb"
GIST_RAW = re.compile(
    r"https://gist\.githubusercontent\.com/octocat/" + GIST_ID
    + r"/raw/[0-9a-f]{40}/" + re.escape(GIST_FILE)
)
LIMIT = 512 * 1024


def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def proof(read=read_fixture):
    results = []

    def step(provider, name, url, decode, validate):
        row = dict(provider=provider, check=name, endpoint=url)
        value = None
        try:
            kind, body = read(url, max_bytes=LIMIT)
            if not body or len(body) > LIMIT:
                raise ValueError("Invalid fixture size")
            if decode and kind != "application/json" and not kind.endswith("+json"):
                raise ValueError("Expected JSON")
            if not decode and kind not in {"text/plain", "application/octet-stream"}:
                raise ValueError("Expected raw text")
            value = validate(json.loads(body) if decode else body)
            if not value:
                raise ValueError("Fixture proof missing")
            row.update(status="PASS", sha256=hashlib.sha256(body).hexdigest())
        except HTTPError as exc:
            value = None
            row.update(status="BLOCKED", reason="HTTP_" + str(exc.code))
            exc.close()
        except (OSError, ValueError, TypeError, KeyError):
            value = None
            row.update(status="BLOCKED", reason="RESPONSE_NOT_VERIFIED")
        results.append(row)
        return value

    def search(doc):
        rows = repository_items("github", doc)
        return (doc.get("total_count") == 1
                and doc.get("incomplete_results") is False
                and not incomplete_repository_response("github", doc)
                and len(rows) == 1 and isinstance(rows[0], dict)
                and rows[0].get("full_name") == REPO
                and rows[0].get("default_branch") == "main")

    def tree(doc):
        if not isinstance(doc, dict) or doc.get("truncated") is not False:
            return None
        rows = doc.get("tree")
        if not isinstance(rows, list):
            return None
        entries = [item for item in rows if isinstance(item, dict) and item.get("path") == FILE]
        if len(entries) != 1 or entries[0].get("type") != "blob":
            return None
        digest = entries[0].get("sha")
        return digest if isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{40}", digest) else None

    def gist(doc):
        if not isinstance(doc, dict) or doc.get("id") != GIST_ID or doc.get("public") is not True:
            return None
        files = doc.get("files")
        file = files.get(GIST_FILE) if isinstance(files, dict) else None
        if not isinstance(file, dict) or file.get("filename") != GIST_FILE or file.get("truncated") is not False:
            return None
        content, url, size = file.get("content"), file.get("raw_url"), file.get("size")
        if not isinstance(content, str) or not isinstance(url, str) or not GIST_RAW.fullmatch(url):
            return None
        data = content.encode("utf-8")
        return (url, data) if type(size) is int and size == len(data) and data else None

    if step("github", "exact_repository_search", SEARCH, True, search):
        target = step("github", "complete_tree", TREE, True, tree)
        if target:
            step("github", "raw_matches_tree_blob", RAW, False, lambda data: git_blob(data) == target)
    # Do not probe a second api.github.com family after a denial or quota response.
    shared_api_blocked = any(row["endpoint"].startswith("https://api.github.com/")
                             and row.get("reason") in {"HTTP_403", "HTTP_429"} for row in results)
    if not shared_api_blocked and step("gist", "public_listing_shape", GIST_LIST, True,
            lambda doc: response_matches("gist-shape", "", "", "application/json", json.dumps(doc).encode())):
        pinned = step("gist", "known_public_gist_identity", GIST, True, gist)
        if pinned:
            url, expected = pinned
            step("gist", "pinned_raw_matches_metadata", url, False, lambda data: data == expected)
    complete = len(results) == 6 and all(row["status"] == "PASS" for row in results)
    return dict(schema=1, checked_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                status="PASS" if complete else "BLOCKED", scope="FIXED_NON_TV_SOURCE_OPERATIONS_ONLY",
                channel_discovery_ran=False, media_requested=False, playlist_modified=False, results=results)


if __name__ == "__main__":
    report = proof()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    raise SystemExit(0 if report["status"] == "PASS" else 2)
