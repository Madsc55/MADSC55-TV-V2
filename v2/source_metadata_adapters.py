"""Public repository/collection identity lookups for the source setup phase.

The manual smoke command uses fixed non-TV examples. No search, file listing,
file downloads, channel metadata or media requests are implemented here.
"""
import argparse
import datetime as dt
import json
import urllib.error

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


ADAPTERS = {"gitee": gitee_repository, "internet-archive": archive_collection}


def verify(provider, read=read_fixture):
    if provider not in ADAPTERS:
        raise ValueError("Unregistered metadata adapter")
    endpoint, _, _, identity = FIXTURES[provider]
    try:
        kind, body = read(endpoint)
        if len(body) > MAX_BYTES:
            return {"provider": provider, "status": "SIZE_LIMIT"}
        if kind != "application/json" and not kind.endswith("+json"):
            raise ValueError("Expected JSON")
        doc = json.loads(body)
        if not isinstance(doc, dict):
            raise ValueError("Expected metadata object")
        metadata = ADAPTERS[provider](doc, identity)
    except urllib.error.HTTPError as error:
        error.close()
        return {"provider": provider, "status": f"HTTP_{error.code}"}
    except OSError:
        return {"provider": provider, "status": "READ_ERROR"}
    except ValueError:
        return {"provider": provider, "status": "UNEXPECTED_METADATA"}
    return {"provider": provider, "status": "METADATA_IDENTITY_OK", "metadata": metadata}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", action="append", choices=sorted(ADAPTERS))
    args = parser.parse_args()
    providers = tuple(dict.fromkeys(args.provider or ADAPTERS))
    results = [verify(provider) for provider in providers]
    report = {"schema": 1, "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "scope": "NON_TV_SOURCE_METADATA_IDENTITIES_ONLY", "results": results,
              "channel_search_ran": False, "stream_requested": False,
              "search_adapter_acceptance_complete": False}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if all(row["status"] == "METADATA_IDENTITY_OK" for row in results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
