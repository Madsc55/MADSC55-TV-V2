"""One offline readback for Package 1 items 1–10; no discovery or playlist access."""
import argparse
import datetime as dt
import hashlib
import json
import re
from urllib.error import HTTPError

from v2.source_platform_inventory import REPORTS, inventory
from v2.source_provider_setup import read_fixture

SOURCEHUT_ENDPOINT = "https://git.sr.ht/~sircmpwn/scdoc/info/refs?service=git-upload-pack"
SOURCEHUT_RECEIPT = "non-tv-sourcehut-git-head-20261207.json"
SOURCEHUT_FLAGS = ("channel_search_ran", "stream_requested", "playlist_modified", "full_provider_coverage_verified")


def sourcehut_head(reader=read_fixture):
    """Fixed public Git service advertisement, never downloads a Git pack."""
    result = {"schema": 1, "scope": "FIXED_NON_TV_GIT_ADVERTISEMENT_ONLY",
              "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "endpoint": SOURCEHUT_ENDPOINT, **dict.fromkeys(SOURCEHUT_FLAGS, False)}
    try:
        kind, data = reader(SOURCEHUT_ENDPOINT, max_bytes=16_384)
        prefix = b"001e# service=git-upload-pack\n0000"
        if (kind != "application/x-git-upload-pack-advertisement"
                or not len(prefix) + 4 < len(data) <= 16_384 or not data.startswith(prefix)):
            raise ValueError("Invalid service advertisement")
        begin = len(prefix)
        size_prefix = data[begin:begin + 4]
        if not re.fullmatch(rb"[0-9a-f]{4}", size_prefix):
            raise ValueError("Invalid packet size")
        length = int(size_prefix, 16)
        if length < 4 or begin + length > len(data):
            raise ValueError("Incomplete initial packet")
        head = re.fullmatch(rb"([0-9a-f]{40}) HEAD(?:\x00[^\n]+)?\n", data[begin + 4:begin + length])
        if not head or int(head[1], 16) == 0:
            raise ValueError("Missing Git HEAD")
        result.update(status="GIT_HEAD_ADVERTISED", revision=head[1].decode("ascii"),
                      sha256=hashlib.sha256(data).hexdigest())
    except HTTPError as exc:
        with exc:
            result.update(status="HTTP_BLOCKED", http_status=exc.code)
    except OSError:
        result.update(status="READ_ERROR")
    except ValueError:
        result.update(status="UNVERIFIED_ADVERTISEMENT")
    return result


RECEIPTS = {
    "github-gist": ("github-gist-operational-acceptance", "FIXED_NON_TV_SOURCE_OPERATIONS_ONLY",
                   ("exact_repository_search", "complete_tree", "raw_matches_tree_blob",
                    "public_listing_shape", "known_public_gist_identity", "pinned_raw_matches_metadata")),
    "gitlab": ("gitlab-public-repository", "GITLAB_PUBLIC_REPOSITORY_FIXTURE_ONLY",
               ("public_repository_identity", "bind_file_revision_and_digest", "read_pinned_repository_file")),
    "gitlab-project-snippet": ("gitlab-public-project-snippet", "GITLAB_PUBLIC_PROJECT_SNIPPET_FIXTURE_ONLY",
                              ("public_project_snippet_identity", "project_raw_matches_pinned_sha256")),
    "gitlab-global-snippet": ("gitlab-snippets-acceptance", "GITLAB_NON_TV_SOURCE_OPERATIONS_ONLY",
                             ("public_repository_identity", "public_snippets_listing")),
}


def _receipt(path):
    raw = path.read_bytes()
    report = json.loads(raw)
    if report.get("schema") != 1:
        raise ValueError(f"{path.name}: unknown receipt schema")
    return report, hashlib.sha256(raw).hexdigest()


def acceptance():
    rows = {r["id"]: r for r in inventory()["platforms"]}
    evidence = {}
    check_results = {}
    for key, (name, scope, expected) in RECEIPTS.items():
        name = f"non-tv-{name}-20261207.json"
        report, digest = _receipt(REPORTS / name)
        results = report["results"]
        if (report.get("scope") != scope
                or any(report.get(flag) is not False for flag in
                       ("channel_discovery_ran", "media_requested", "playlist_modified"))
                or tuple(row.get("check") for row in results) != expected
                or any(row.get("status") not in {"PASS", "BLOCKED", "FAIL"} for row in results)):
            raise ValueError(f"{name}: mismatched check or scope")
        if key in {"gitlab", "gitlab-project-snippet"} and report.get("global_snippet_listing_verified") is not False:
            raise ValueError(f"{name}: fixed fixture cannot prove global snippet access")
        check_results[key] = {r["check"]: r["status"] for r in results}
        evidence[name] = digest

    report, digest = _receipt(REPORTS / SOURCEHUT_RECEIPT)
    status = report.get("status")
    if (report.get("scope") != "FIXED_NON_TV_GIT_ADVERTISEMENT_ONLY" or report.get("endpoint") != SOURCEHUT_ENDPOINT
            or any(report.get(flag) is not False for flag in SOURCEHUT_FLAGS)
            or status not in {"GIT_HEAD_ADVERTISED", "HTTP_BLOCKED", "READ_ERROR", "UNVERIFIED_ADVERTISEMENT"}
            or (status == "GIT_HEAD_ADVERTISED" and
                (not re.fullmatch(r"[a-f0-9]{64}", str(report.get("sha256")))
                 or not re.fullmatch(r"[a-f0-9]{40}", str(report.get("revision")))))):
        raise ValueError("Invalid fixed SourceHut advertisement receipt")
    evidence[SOURCEHUT_RECEIPT] = digest

    def summary(provider):
        row = rows[provider]
        keys = ("setup_fixture_status", "connection_fixture_status", "fixed_metadata_operation",
                "repository_setup_operation", "pages_deployment_status", "pinned_file_status", "fixed_access_recheck")
        return {key: row[key] for key in keys if key in row}

    groups = [
        (1, ("github", "gist"), "FULL_SEARCH_SCOPE_NOT_ACCEPTED", ("github-gist",)),
        (2, ("gitlab", "gitlab-snippets"), "AUTHORIZED_GLOBAL_SNIPPET_ACCEPTANCE_DEFERRED",
         ("gitlab", "gitlab-project-snippet", "gitlab-global-snippet")),
        (3, ("codeberg",), "SEARCH_ACCEPTANCE_OPEN", ()),
        (4, ("gitea", "codefloe", "notabug", "disroot"), "OTHER_FORGE_ADAPTER_OPERATIONS_OPEN", ()),
        (5, ("bitbucket", "sourceforge", "sourcehut"), "FULL_REPOSITORY_API_ACCEPTANCE_OPEN", ()),
        (6, ("hugging-face", "gitflic", "gitverse", "framagit", "gitgud", "launchpad", "pagure"),
         "REMAINING_PROJECT_ENDPOINTS_OPEN", ()),
        (7, ("gitee", "internet-archive"), "FULL_SEARCH_ACCEPTANCE_OPEN", ()),
        (8, ("github-pages", "gitlab-pages", "codeberg-pages", "cloudflare-pages"),
         "PAGES_SEARCH_ORCHESTRATION_OPEN", ()),
        (9, ("pastebin", "rentry", "dpaste"), "PASTE_RETRIEVAL_ACCEPTANCE_OPEN", ()),
        (10, ("github-raw", "githubusercontent", "jsdelivr", "statically"), "GENERAL_MIRROR_ACCEPTANCE_OPEN", ()),
    ]
    items = []
    for item, providers, reason, checks in groups:
        record = {"item": item, "status": "OPEN", "remaining": reason,
                  "providers": {provider: summary(provider) for provider in providers},
                  "operation_receipts": {key: check_results[key] for key in checks}}
        if item == 5:
            record["providers"]["sourcehut"]["fixed_git_advertisement_status"] = status
        items.append(record)
    return {"schema": 1, "scope": "PACKAGE_1_ITEMS_1_TO_10_BOUNDED_OFFLINE_READBACK",
            "items": items, "additional_receipt_sha256": evidence,
            "full_provider_coverage_verified": False, "channel_search_ran": False,
            "media_requested": False, "playlist_modified": False,
            "task_closures": []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sourcehut", action="store_true", help="explicit fixed non-TV Git advertisement check")
    args = parser.parse_args()
    result = sourcehut_head() if args.check_sourcehut else acceptance()
    print(json.dumps(result, indent=2))
    return 2 if args.check_sourcehut and result["status"] != "GIT_HEAD_ADVERTISED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
