"""Section 1 discovery of public source projects. Project identifiers are review evidence."""
import re
from urllib.parse import quote
from http.client import HTTPException
from urllib.error import HTTPError

from v2.discovery_34 import fetch_json


# Each endpoint is fixed. Never follow URLs supplied in search results.
SEARCHES = {
    "framagit": ("https://framagit.org/api/v4/projects?search=turkish%20iptv&visibility=public&simple=true&per_page=10", (), "path_with_namespace"),
    "gitgud": ("https://gitgud.io/api/v4/projects?search=turkish%20iptv&visibility=public&simple=true&per_page=10", (), "path_with_namespace"),
    "gitea": ("https://gitea.com/api/v1/repos/search?q=turkish%20iptv&limit=10", ("data",), "full_name"),
    "disroot": ("https://git.disroot.org/api/v1/repos/search?q=turkish%20iptv&limit=10", ("data",), "full_name"),
    "codefloe": ("https://codefloe.com/api/v1/repos/search?q=turkish%20iptv&limit=10", ("data",), "full_name"),
    "huggingface": ("https://huggingface.co/api/datasets?search=turkish%20iptv&limit=10", (), "id"),
    "launchpad": ("https://api.launchpad.net/1.0/projects?ws.op=search&text=turkish%20iptv&ws.size=10", ("entries",), "name"),
    "archive_org": ("https://archive.org/advancedsearch.php?q=title%3A%28turkish%20iptv%29&fl%5B%5D=identifier&rows=10&output=json", ("response", "docs"), "identifier"),
}


def archive_item_metadata(identifiers, read):
    """Inspect public item manifests only. Uploader metadata is not broadcast permission."""
    items = []
    for identifier in identifiers:
        item = {"id": identifier, "status": "INCOMPLETE"}
        items.append(item)
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,255}", identifier):
            item["error"] = "INVALID_IDENTIFIER"
            continue
        endpoint = "https://archive.org/metadata/" + quote(identifier, safe="")
        try:
            manifest = read(endpoint)
            if not isinstance(manifest, dict):
                raise ValueError("Invalid item manifest")
            metadata = manifest["metadata"]
            files = manifest["files"]
            if not isinstance(metadata, dict):
                raise ValueError("Invalid item metadata")
            if metadata["identifier"] != identifier or not isinstance(files, list):
                raise ValueError("Invalid item manifest")
            if manifest.get("is_dark") or metadata.get("access-restricted-item") in (True, "true"):
                item["status"] = "RESTRICTED"
                continue
            playlists = sum(isinstance(f, dict) and isinstance(f.get("name"), str)
                            and not f.get("private") and f["name"].lower().endswith((".m3u", ".m3u8"))
                            for f in files)
            item.update(status="OBSERVED", public_playlist_files=playlists,
                        uploader_license_stated=bool(metadata.get("licenseurl")))
        except HTTPError as exc:
            item["error"] = "HTTP_" + str(exc.code)
            if exc.code in (403, 429):
                break
        except (HTTPException, OSError, ValueError, KeyError, TypeError) as exc:
            item["error"] = type(exc).__name__
    return items


def search_projects(read=None):
    read = read or fetch_json
    reports = {}
    for name, (endpoint, keys, id_key) in SEARCHES.items():
        report = {"source": endpoint, "status": "INCOMPLETE"}
        try:
            rows = read(endpoint)
            if isinstance(rows, dict) and (rows.get("ok") is False or "error" in rows):
                raise ValueError("Invalid search response")
            for key in keys:
                rows = rows[key]
            if not isinstance(rows, list) or len(rows) > 10:
                raise ValueError("Invalid search results")
            ids = set()
            for row in rows:
                if not isinstance(row, dict):
                    raise ValueError("Invalid project row")
                identifier = row[id_key]
                if not isinstance(identifier, str) or not identifier.strip() or len(identifier) > 256:
                    raise ValueError("Invalid project identifier")
                if row.get("private") or row.get("gated") or row.get("visibility", "public") != "public":
                    continue
                ids.add(identifier)
            # A full page may hide further results; do not claim complete coverage.
            report.update(status="INCOMPLETE" if len(rows) == 10 else "OBSERVED",
                          public_projects=sorted(ids), count=len(ids),
                          rows_returned=len(rows), page_limit=10,
                          potentially_truncated=len(rows) == 10)
            if name == "archive_org":
                items = archive_item_metadata(sorted(ids), read)
                report["item_manifests"] = items
                report["item_manifests_deferred"] = len(ids) - len(items)
                if len(items) != len(ids) or any(item["status"] != "OBSERVED" for item in items):
                    report["status"] = "INCOMPLETE"
        except HTTPError as exc:
            report["error"] = "HTTP_" + str(exc.code)
        except (HTTPException, OSError, ValueError, KeyError, TypeError) as exc:
            report["error"] = type(exc).__name__
        reports[name] = report
    complete = all(row["status"] == "OBSERVED" for row in reports.values())
    return set(), {"status": "OBSERVED" if complete else "INCOMPLETE", "platforms": reports}
