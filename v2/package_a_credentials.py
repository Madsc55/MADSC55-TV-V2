"""Fixed credential probes; never emit credentials, response bodies or result URLs."""
import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError
from v2.private_source_clients import api_read, required, decode_metadata_json
from v2.source_setup_special import search_request, validate_search_response
from v2.package_e_prior_checkpoint import CODEBERG_ORIGIN, read_codeberg_row


def codeberg_retry_fields(exc, *, clock=time.time):
    from v2.discovery_provider_requests import http_error_details, retry_not_before
    return {"origin":CODEBERG_ORIGIN,"retry_not_before":retry_not_before(http_error_details(exc),now=clock())}

def credential_receipt(provider, env, read=api_read, *, codeberg_cooldown=0, clock=time.time):
    if provider == "google-custom-search":
        return {"provider": provider, "status": "RETIRED", "presence": {}}
    if provider=="codeberg" and codeberg_cooldown>clock():
        return {"provider":provider,"presence":{"CODEBERG_READ_API_TOKEN":bool(env.get("CODEBERG_READ_API_TOKEN","").strip())},
                "status":"COOLDOWN_ACTIVE","origin":CODEBERG_ORIGIN,"retry_not_before":codeberg_cooldown}
    if provider == "codeberg" and not env.get("CODEBERG_READ_API_TOKEN"):
        result = {"provider": provider, "presence": {"CODEBERG_READ_API_TOKEN": False}, "status": "UNVERIFIED_RESPONSE"}
        try:
            doc = decode_metadata_json(read("https://codeberg.org/api/v1/version", {}))
            import re
            if isinstance(doc, dict) and isinstance(doc.get("version"), str) and re.fullmatch(r"[vV]?\d+\.\d+[^\s]*", doc["version"]):
                result["status"] = "PUBLIC_ENDPOINT_VERIFIED"
        except HTTPError as exc:
            result["status"] = "HTTP_" + str(exc.code)
            if exc.code==429:
                result.update(codeberg_retry_fields(exc,clock=clock))
        except Exception:
            pass
        return result
    if provider == "gist":
        token = env.get("GIST_READ_API_TOKEN") or env.get("GIST_TOKEN") or ""
        headers = {"Authorization": "Bearer " + token} if token and not token.startswith("ghs_") else {}
        result = {"provider": provider, "presence": {"GIST_READ_API_TOKEN": bool(token)}, "status": "UNVERIFIED_RESPONSE"}
        try:
            doc = decode_metadata_json(read("https://api.github.com/gists/public?per_page=1", headers))
            if isinstance(doc, list) and doc and all(isinstance(r, dict) and r.get("public") is True and isinstance(r.get("id"), str) for r in doc):
                result["status"] = "ACCESS_VERIFIED" if headers else "PUBLIC_ENDPOINT_VERIFIED"
        except HTTPError as exc:
            result["status"] = "HTTP_" + str(exc.code)
        except Exception:
            pass
        return result
    specs = {
        "github": ("GITHUB_READ_API_TOKEN", "https://api.github.com/user", "Authorization", "Bearer "),
        "gist": ("GIST_READ_API_TOKEN" if env.get("GIST_READ_API_TOKEN") else "GITHUB_READ_API_TOKEN", "https://api.github.com/gists?per_page=1", "Authorization", "Bearer "),
        "gitlab": ("GITLAB_READ_API_TOKEN", "https://gitlab.com/api/v4/user", "PRIVATE-TOKEN", ""),
        "gitlab-snippets": ("GITLAB_READ_API_TOKEN", "https://gitlab.com/api/v4/snippets/public?per_page=1", "PRIVATE-TOKEN", ""),
        "codeberg": ("CODEBERG_READ_API_TOKEN", "https://codeberg.org/api/v1/user", "Authorization", "token "),
        "youtube": ("YOUTUBE_DATA_API_KEY", "https://www.googleapis.com/youtube/v3/i18nRegions?part=snippet&hl=en_US", "X-Goog-Api-Key", ""),
        "brave-search": ("BRAVE_SEARCH_API_KEY", None, None, ""),
        "google-custom-search": ("GOOGLE_CUSTOM_SEARCH_API_KEY", None, None, ""),
    }
    key, url, header, prefix = specs[provider]
    keys = [key] + (["GOOGLE_CUSTOM_SEARCH_ENGINE_ID"] if provider == "google-custom-search" else [])
    presence = {k: bool(env.get(k, "").strip()) for k in keys}
    result = {"provider": provider, "presence": presence, "status": "MISSING_CONFIGURATION"}
    if not all(presence.values()):
        if provider in {"brave-search", "google-custom-search", "youtube"}:
            result["status"] = "OPTIONAL_KEY_NOT_CONFIGURED"
        return result
    try:
        token = required(env, key)
        if len(token) > 4096:
            raise ValueError("Invalid credential")
        if url is None:
            req = search_request(provider, engine_id=env.get("GOOGLE_CUSTOM_SEARCH_ENGINE_ID"))
            url, header = req["endpoint"], req["credential_header"]
        if provider in ("github", "gist") and token.startswith("ghs_"):
            # Installation tokens cannot use user/Gist identity APIs.
            if provider == "gist":
                return dict(result, status="INSTALLATION_TOKEN_GIST_UNSUPPORTED")
            doc = decode_metadata_json(read("https://api.github.com/repos/Madsc55/MADSC55-TV-V2", {header: prefix + token}))
            if doc.get("full_name") != "Madsc55/MADSC55-TV-V2":
                raise ValueError("Invalid repository identity")
            return dict(result, status="REPOSITORY_METADATA_ACCESS_VERIFIED")
        doc = decode_metadata_json(read(url, {header: prefix + token}))
        if provider in ("brave-search", "google-custom-search"):
            validate_search_response(provider, doc)
        elif provider == "gist":
            if not isinstance(doc, list):
                raise ValueError("Invalid response")
        elif provider == "gitlab-snippets":
            # The existing manual raw-fixture acceptance remains OWNER-gated.
            # Observe only one public metadata row, not its content or links.
            if (not isinstance(doc, list) or len(doc) != 1 or not isinstance(doc[0], dict)
                    or type(doc[0].get("id")) is not int or doc[0]["id"] <= 0
                    or doc[0].get("visibility") != "public"):
                raise ValueError("Invalid public snippet listing")
            return dict(result, status="PUBLIC_SNIPPET_LISTING_VERIFIED")
        elif provider == "youtube":
            if not isinstance(doc, dict) or doc.get("kind") != "youtube#i18nRegionListResponse" or not doc.get("items"):
                raise ValueError("Invalid response")
        elif not isinstance(doc, dict) or not isinstance(doc.get("id"), int) or not doc.get("login" if provider != "gitlab" else "username"):
            raise ValueError("Invalid identity")
        result["status"] = "ACCESS_VERIFIED"
    except HTTPError as exc:
        result["status"] = "HTTP_" + str(int(exc.code))
        if provider=="codeberg" and exc.code==429:
            result.update(codeberg_retry_fields(exc,clock=clock))
    except Exception:
        result["status"] = "UNVERIFIED_RESPONSE"
    return result

def deferred_codeberg_receipt(env):
    # The protected workflow restores the trusted prior receipt AFTER this step.
    # Record presence only, never contact the origin until the later step.
    return {"provider":"codeberg",
            "presence":{"CODEBERG_READ_API_TOKEN":bool(env.get("CODEBERG_READ_API_TOKEN","").strip())},
            "status":"DEFERRED_PENDING_PRIOR_CHECKPOINT"}


def complete_codeberg_credential_receipt(temp, head, env, cooldown, *, read=api_read, clock=time.time):
    path=Path(temp)/"package-a-credentials.json"
    pending=read_codeberg_row(path,"credentials",head)
    if pending["status"]!="DEFERRED_PENDING_PRIOR_CHECKPOINT":
        raise ValueError("Codeberg preflight must follow prior checkpoint restoration")
    if pending["presence"]!=deferred_codeberg_receipt(env)["presence"]:
        raise ValueError("Codeberg credential presence changed between steps")
    result=credential_receipt("codeberg",env,read,codeberg_cooldown=cooldown,clock=clock)
    doc=json.loads(path.read_text())
    doc["credentials"]=[result if r["provider"]=="codeberg" else r for r in doc["credentials"]]
    replacement=path.with_suffix(".complete.tmp")
    with replacement.open("x",encoding="utf-8") as handle:
        json.dump(doc,handle,indent=2)
    replacement.replace(path)
    return result


def main():
    if os.environ.get("GITHUB_EVENT_NAME") != "push" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise SystemExit("Trusted main push required")
    providers = ("github", "gist", "gitlab", "gitlab-snippets", "codeberg", "brave-search", "youtube")
    report = {"credentials": [deferred_codeberg_receipt(os.environ) if p=="codeberg" else credential_receipt(p, os.environ) for p in providers],
              "head": os.environ.get("GITHUB_SHA"), "channel_discovery": False,
              "playlist_modified": False, "publication_authorized": False}
    Path(os.environ["RUNNER_TEMP"], "package-a-credentials.json").write_text(json.dumps(report, indent=2))
    print("Credential receipt saved; no response payloads logged.")

if __name__ == "__main__":
    main()
