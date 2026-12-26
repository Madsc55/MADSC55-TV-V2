"""Read the two approved encrypted Drive revisions using a short-lived reader token.

Standard library only. No file identifier, access token, API body, or redirect
URL goes to Actions logs. This reader cannot create, grant, or change a file.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://www.googleapis.com/drive/v3/files"
PINS = {
    "recovery": {
        "name": "MADSC55-TV-V2-encrypted-recovery-20261222.zip",
        "file": "82c84dac909263b853f1170768fe7b8c26b5615b4c32f223817b28c96bdf9958",
        "revision": "b4a2ece988307144d57c9457758f4d06dfa6c079fe821726051ca2eb73b0e7d7",
        "prior": "2336f9fbc33bf3bb9c7fd2ac0d0b95acaa248a66ff4c4fb53ed65a3a0ac2c95b",
        "size": 195220,
        "sha256": "4a4c661961c526bc295715e63dae5e403c63250ef611f1131c3737db6c6c69c2",
    },
    "history": {
        "name": "madsc-authenticated-decisions-20261127.zip",
        "file": "49f965eeb7048dd6f1a258b089adb236869fb72c6b540be948ca4ec49d0d5109",
        "revision": "8814f0ea28e6c0110d0bc3a64ba93c43bd9931c8b9536711552a442944a49a78",
        "prior": "fe965332607a525ba26e455e3994146ac91189dc892f0f6735137123c48b5c2a",
        "size": 22035701,
        "sha256": "ef54521aa1d55079eef9111c521a846113cf9d346ef461448b6defbdd41b8031",
    },
}
FIELDS = "id,name,mimeType,trashed,size,sha256Checksum,headRevisionId,capabilities(canDownload,canReadRevisions)"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,256}", value):
        raise ValueError("Invalid Drive identity")
    return digest(value.encode())


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class DriveReader:
    def __init__(self, token):
        if not token or not token.isascii() or any(ch.isspace() for ch in token):
            raise ValueError("Drive read token unavailable")
        self.token = token
        self.opener = build_opener(NoRedirect)

    def get(self, suffix, query, *, size=None):
        if not re.fullmatch(r"(?:/[a-zA-Z0-9_-]+(?:/revisions(?:/[a-zA-Z0-9_-]+)?)?)?", suffix):
            raise ValueError("Invalid Drive resource")
        request = Request(API + suffix + "?" + urlencode(query), method="GET")
        request.add_unredirected_header("Authorization", "Bearer " + self.token)
        limit = size if size is not None else 128 * 1024
        try:
            with self.opener.open(request, timeout=90) as response:
                if response.status != 200:
                    raise ValueError("Unexpected Drive response")
                raw = response.read(limit + 1)
        except HTTPError as exc:
            with exc:
                print(f"Drive returned HTTP {exc.code}", flush=True)
            raise ValueError("Drive read rejected") from None
        except (URLError, TimeoutError):
            raise ValueError("Drive connection failed") from None
        if len(raw) > limit or (size is not None and len(raw) != size):
            raise ValueError("Drive response size mismatch")
        if size is not None:
            return raw
        def unique(items):
            result = dict(items)
            if len(result) != len(items):
                raise ValueError("Duplicate Drive field")
            return result
        data = json.loads(raw, object_pairs_hook=unique)
        if not isinstance(data, dict):
            raise ValueError("Invalid Drive metadata")
        return data

    def metadata(self, pin):
        page = self.get("", {"q": f"name = '{pin['name']}' and mimeType = 'application/zip' and trashed = false",
                             "fields": f"files({FIELDS}),nextPageToken,incompleteSearch", "pageSize": 100})
        rows = page.get("files")
        if (page.get("nextPageToken") or page.get("incompleteSearch", False) is not False
                or not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict)):
            raise ValueError("Missing or ambiguous backup")
        item = rows[0]
        if (item.get("name") != pin["name"] or item.get("mimeType") != "application/zip"
                or item.get("trashed") is not False or item.get("size") != str(pin["size"])
                or item.get("sha256Checksum") != pin["sha256"]
                or identity(item.get("id")) != pin["file"]
                or identity(item.get("headRevisionId")) != pin["revision"]
                or item.get("capabilities", {}).get("canDownload") is not True):
            raise ValueError("Unapproved Drive file or revision")
        return item

    def download(self, pin):
        meta = self.metadata(pin)
        path = "/" + meta["id"]
        revisions_checked = meta["capabilities"].get("canReadRevisions") is True
        if revisions_checked:
            page = self.get(path + "/revisions", {"fields": "nextPageToken,revisions(id,size,keepForever)",
                                                 "pageSize": 100})
            revisions = page.get("revisions")
            if (page.get("nextPageToken") or not isinstance(revisions, list) or len(revisions) != 2
                    or any(not isinstance(r, dict) or r.get("keepForever") is not True
                           or r.get("size") != str(pin["size"]) for r in revisions)
                    or {identity(r.get("id")) for r in revisions} != {pin["prior"], pin["revision"]}):
                raise ValueError("Drive revision retention changed")
            path += "/revisions/" + meta["headRevisionId"]
        # A file reader may lack revisions.list. In that case bind current media
        # to exact before/after headRevisionId and SHA-256, with no retention claim.
        data = self.get(path, {"alt": "media"}, size=pin["size"])
        if len(data) != pin["size"] or digest(data) != pin["sha256"] or self.metadata(pin) != meta:
            raise ValueError("Drive media or head changed")
        return data, {"zip_sha256": pin["sha256"], "bytes": len(data),
                      "revision_sha256": pin["revision"], "head_before_after_equal": True,
                      "both_revisions_kept_verified_here": revisions_checked}


def save_private(path, data):
    with path.open("xb") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def fetch(temp, token):
    reader = DriveReader(token)
    folder = temp / "owner-drive-inputs"
    folder.mkdir(mode=0o700)
    receipt = {}
    for kind, pin in PINS.items():
        print(f"Verifying pinned {kind} file and revision", flush=True)
        data, receipt[kind] = reader.download(pin)
        save_private(folder / (kind + ".zip"), data)
    save_private(folder / "downloads.json", json.dumps(receipt, sort_keys=True).encode())


if __name__ == "__main__":
    try:
        os.umask(0o077)
        if (len(sys.argv) != 1 or os.environ["GITHUB_REPOSITORY"] != "Madsc55/MADSC55-TV-V2"
                or os.environ["GITHUB_REF"] != "refs/heads/main" or os.environ["GITHUB_EVENT_NAME"] != "push"
                or os.environ["GITHUB_ACTOR"] != "Madsc55" or os.environ["GITHUB_TRIGGERING_ACTOR"] != "Madsc55"
                or os.environ["GITHUB_RUN_ATTEMPT"] != "1"):
            raise ValueError("Trusted MAIN run required")
        fetch(Path(os.environ["RUNNER_TEMP"]), os.environ["V2_DRIVE_READ_TOKEN"])
    except Exception:
        raise SystemExit("Stopped before keyed recovery. Drive transport or revision check failed.") from None
