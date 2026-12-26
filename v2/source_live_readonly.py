"""One-shot source connectivity receipts; never follow catalogue entries."""
import json
import os
import re
import socket
import ssl
from http.client import IncompleteRead
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from v2.source_provider_setup import FIXTURES, check_provider, read_fixture
from v2.source_metadata_adapters import CATALOGUE_REPOSITORIES, verify
from v2.source_provider_setup import response_matches
from v2.package2_provider_routing import approved_instance
import datetime as dt
import hashlib
from urllib.parse import urlsplit
import time
from v2.package2_connectors import registry, allowed_source
from v2.official_youtube_links import PUBLISHERS
from v2.source_setup_special import publisher_identity, search_request, validate_search_response
from v2.private_source_clients import api_read, decode_metadata_json, required
from v2.shared_url_safe_probe import SafeFetchError
from v2.owner_country_scope import CANCELLED_STATUS, cancelled_catalogue

ALIASES = {"github":"github-api","gist":"github-gist-api","gitlab":"gitlab-api",
"gitlab-snippets":"gitlab-snippets-docs","codeberg":"codeberg-repository","gitea":"gitea-current-repository",
"codefloe":"codefloe-public-page","notabug":"notabug-connection","disroot":"disroot-forgejo-version",
"sourceforge":"sourceforge-public-page","sourcehut":"sourcehut-scdoc","hugging-face":"hugging-face-api",
"gitflic":"gitflic-public-page","gitverse":"gitverse-connection","framagit":"framagit",
"gitgud":"gitgud-public-page","launchpad":"launchpad-ubuntu-identity","githubusercontent":"githubusercontent-connection"}
AUTH = {"github":("GITHUB_READ_API_TOKEN","Authorization","Bearer "),
"gist":("GITHUB_READ_API_TOKEN","Authorization","Bearer "),
"gitlab":("GITLAB_READ_API_TOKEN","PRIVATE-TOKEN",""),
"codeberg":("CODEBERG_READ_API_TOKEN","Authorization","token "),
"gitea":("GITEA_READ_API_TOKEN","Authorization","token "),
"disroot":("DISROOT_READ_API_TOKEN","Authorization","token "),
"framagit":("FRAMAGIT_READ_API_TOKEN","PRIVATE-TOKEN",""),
"hugging-face":("HUGGING_FACE_READ_API_TOKEN","Authorization","Bearer ")}

def attempt(fn):
    try:
        return fn()
    except HTTPError as exc:
        return "HTTP_"+str(exc.code)
    except Exception as exc:
        return "UNVERIFIED_"+type(exc).__name__

# New diagnostics do not overwrite historical fixture identities.
RECHECK = {"dpaste":"dpaste-connection",
           "notabug":"notabug-connection","gitlab-pages":"gitlab-pages",
           "statically":"statically-connection","framagit":"framagit-connection"}
DIAGNOSTICS = {"bitbucket":"bitbucket-python-diagnostic"}

# Fixed, credential-free diagnostics. These do not authorize discovery.
PUBLIC_DIAGNOSTICS = {
    "gitea": ("https://gitea.cn/api/v1/version", "forge_version"),
    "forgejo": ("https://codeberg.org/api/v1/version", "forge_version"),
    "notabug": ("https://notabug.org/", "html"),
    "sourcehut": ("https://sourcehut.org/", "html"),
    "hugging-face": ("https://huggingface.co/api/models/openai-community/gpt2", "model"),
    "gitlab-pages": ("https://docs.gitlab.com/user/project/pages/", "html"),
    "searxng": ("https://searx.space/data/instances.json", "instance_directory"),
}

def public_diagnostic(provider, *, reader=None):
    url,kind=PUBLIC_DIAGNOSTICS[provider]
    observation={}
    mime,body=(reader or read_fixture)(url,max_bytes=2_000_000,observation=observation)
    if not isinstance(body, bytes) or not 0 < len(body) <= 2_000_000:
        raise ValueError("Invalid public diagnostic size")
    if kind=="html":
        if mime!="text/html" or b"<title" not in body.lower():
            raise ValueError("Expected public HTML")
        return "PUBLIC_PAGE_OBSERVED"
    if mime!="application/json" and not mime.endswith("+json"):
        raise ValueError("Expected JSON metadata")
    doc=decode_metadata_json(body)
    if not isinstance(doc, dict):
        raise ValueError("Expected public metadata object")
    if kind=="forge_version":
        from v2.source_metadata_adapters import forge_version
        forge_version(doc,provider)
    elif kind=="model":
        from v2.source_metadata_adapters import huggingface_model
        huggingface_model(doc,"openai-community/gpt2")
    elif not isinstance(doc.get("instances"),dict) or not doc["instances"]:
        raise ValueError("Expected public instance directory")
    return "PUBLIC_INSTANCE_DIRECTORY_OBSERVED" if kind=="instance_directory" else "METADATA_IDENTITY_OK"

def public_diagnostic_evidence(provider, *, reader=None, sleeper=time.sleep):
    """Retry one transient transport loss on the same registered endpoint."""
    for attempt_number in (1, 2):
        try:
            return public_diagnostic(provider, reader=reader), None
        except Exception as error:
            transient = (isinstance(error, (TimeoutError, IncompleteRead, ConnectionResetError))
                         or isinstance(error, socket.gaierror) and error.errno == socket.EAI_AGAIN)
            if transient and attempt_number == 1:
                sleeper(1)
                continue
            return _diagnostic_failure(error)


def _diagnostic_failure(error):
    """Return only fixed codes, never raw values from an error."""
    if isinstance(error, HTTPError):
        code = error.code
        error.close()
        if type(code) is int and 100 <= code <= 599:
            return f"HTTP_{code}", "HTTP_RESPONSE"
        return "UNVERIFIED_HTTPError", "INVALID_HTTP_STATUS"
    if isinstance(error, SafeFetchError):
        code = error.args[0] if len(error.args) == 1 else None
        if code == "DNS_UNVERIFIED":
            return "UNVERIFIED_SafeFetchError", "DNS_UNVERIFIED"
        denied = ("PRIVATE_HOST", "PRIVATE_IP", "UNVERIFIED_REDIRECT_ORIGIN",
                  "UNSUPPORTED_PORT", "PROTECTED_URL")
        if code in denied:
            return "UNVERIFIED_SafeFetchError", "NETWORK_POLICY_BLOCKED"
        return "UNVERIFIED_SafeFetchError", "SAFE_TRANSPORT_REJECTED"
    if isinstance(error, OSError):
        import errno
        reason = {errno.ENETUNREACH: "NETWORK_UNREACHABLE", errno.EHOSTUNREACH: "HOST_UNREACHABLE",
                  errno.EAFNOSUPPORT: "ADDRESS_FAMILY_UNAVAILABLE"}.get(error.errno)
        if reason:
            return "UNVERIFIED_OSError", reason
    for error_type, status, reason in (
        (socket.gaierror, "UNVERIFIED_gaierror", "DNS_UNVERIFIED"),
        (TimeoutError, "UNVERIFIED_TimeoutError", "TIMEOUT"),
        (ssl.SSLError, "UNVERIFIED_SSLError", "TLS_FAILED"),
        (IncompleteRead, "UNVERIFIED_IncompleteRead", "INCOMPLETE_RESPONSE"),
        (ValueError, "UNVERIFIED_ValueError", "RESPONSE_VALIDATION_FAILED"),
        (OSError, "UNVERIFIED_OSError", "TRANSPORT_FAILED"),
    ):
        if isinstance(error, error_type):
            return status, reason
    return "UNVERIFIED_EXCEPTION", "UNKNOWN_FAILURE"


def setup_disposition(status, diagnostic):
    """Distinguish public connectivity from configured API access."""
    if status == "APPROVED_INSTANCE_METADATA_ONLY":
        return "PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING"
    if status in {"SETUP_FIXTURE_OK","METADATA_IDENTITY_OK","ACCESS_VERIFIED"}:
        return "READONLY_SETUP_OBSERVED"
    if diagnostic in {"METADATA_IDENTITY_OK","PUBLIC_PAGE_OBSERVED","PUBLIC_INSTANCE_DIRECTORY_OBSERVED"}:
        return "PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING"
    return "EXTERNAL_ACCESS_PENDING"


SEARCH_CREDENTIAL_KEYS = {
    "brave-search": {"BRAVE_SEARCH_API_KEY"},
}


# Preserve public diagnostics separately from the already completed credential checks.
IDENTITY_KEYS = {
    "github": "GITHUB_READ_API_TOKEN",
    "gist": "GIST_READ_API_TOKEN",
    "gitlab": "GITLAB_READ_API_TOKEN",
    "gitlab-snippets": "GITLAB_READ_API_TOKEN",
    "codeberg": "CODEBERG_READ_API_TOKEN",
    "youtube": "YOUTUBE_DATA_API_KEY",
}


def search_credential_statuses(raw, expected_head):
    """Reuse the existing neutral credential receipt, never issue a second paid query."""
    import re
    if not isinstance(expected_head, str) or not re.fullmatch(r"[a-f0-9]{40}", expected_head):
        raise ValueError("Trusted receipt revision required")
    doc = decode_metadata_json(raw)
    if (not isinstance(doc, dict) or doc.get("head") != expected_head
            or any(doc.get(k) is not False for k in ("channel_discovery", "playlist_modified", "publication_authorized"))):
        raise ValueError("Credential receipt revision or scope mismatch")
    rows = doc.get("credentials")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Invalid credential receipt")
    out = {}
    seen = set()
    for row in rows:
        provider = row.get("provider")
        if not isinstance(provider, str) or provider in seen:
            raise ValueError("Duplicate or invalid provider")
        seen.add(provider)
        presence = row.get("presence")
        status = row.get("status")
        if provider in IDENTITY_KEYS:
            key = IDENTITY_KEYS[provider]
            if (not isinstance(presence, dict) or set(presence) != {key}
                    or type(presence[key]) is not bool or not isinstance(status, str)):
                raise ValueError("Invalid identity receipt")
            allowed = {"UNVERIFIED_RESPONSE", "ACCESS_VERIFIED"} if presence[key] else set()
            if provider == "github" and presence[key]:
                allowed.add("REPOSITORY_METADATA_ACCESS_VERIFIED")
            if provider == "gitlab-snippets" and presence[key]:
                allowed = {"UNVERIFIED_RESPONSE", "PUBLIC_SNIPPET_LISTING_VERIFIED"}
            if provider == "gist" or (provider == "codeberg" and not presence[key]):
                allowed.update({"PUBLIC_ENDPOINT_VERIFIED", "UNVERIFIED_RESPONSE"})
            elif not presence[key]:
                allowed.add("OPTIONAL_KEY_NOT_CONFIGURED" if provider == "youtube" else "MISSING_CONFIGURATION")
            if provider=="codeberg" and status=="COOLDOWN_ACTIVE":
                if (row.get("origin")!="https://codeberg.org" or type(row.get("retry_not_before")) is not int
                        or row["retry_not_before"]<=0):
                    raise ValueError("Invalid Codeberg cooldown")
                allowed.add(status)
            http_error = re.fullmatch(r"HTTP_[3-5][0-9]{2}", status)
            if status not in allowed and not (http_error and (presence[key] or provider in {"gist", "codeberg"})):
                raise ValueError("Inconsistent identity receipt")
            out[provider] = status
            continue
        if provider not in SEARCH_CREDENTIAL_KEYS:
            continue
        if (not isinstance(presence, dict) or set(presence) != SEARCH_CREDENTIAL_KEYS[provider]
                or any(type(v) is not bool for v in presence.values()) or not isinstance(status, str)):
            raise ValueError("Invalid credential presence")
        if status == "OPTIONAL_KEY_NOT_CONFIGURED":
            if all(presence.values()):
                raise ValueError("Inconsistent missing credential")
            status = "OPTIONAL_API_KEY_MISSING" if not presence.get(
                "BRAVE_SEARCH_API_KEY" if provider == "brave-search" else "GOOGLE_CUSTOM_SEARCH_API_KEY"
            ) else "APPROVED_ENGINE_ID_PENDING"
        elif not all(presence.values()) or (status not in {"ACCESS_VERIFIED", "UNVERIFIED_RESPONSE"}
                and not re.fullmatch(r"HTTP_[1-5][0-9]{2}", status)):
            raise ValueError("Invalid credential status")
        out[provider] = status
    if not set(SEARCH_CREDENTIAL_KEYS).issubset(out):
        raise ValueError("Incomplete search credential receipt")
    return out


ITEM18_SCOPES = {
    "hugging-face": "fixed_public_model_identity",
    "gitflic": "fixed_public_homepage_only",
    "gitverse": "fixed_public_documentation_only",
    "framagit": "fixed_public_project_identity",
    "gitgud": "fixed_public_product_page_only",
    "launchpad": "fixed_public_distribution_identity",
}


REVIEWED_OPTIONAL_ORIGINS = {
    "forgejo": "https://code.forgejo.org",
    "searxng": "https://search.rhscz.eu",
}


# Reuse the historical fixed file, with its exact verified Git reference.
from v2.source_setup_pinned_file import REVISION as PINNED_DELIVERY_COMMIT, SHA256 as PINNED_DELIVERY_SHA256, ENDPOINTS as PINNED_DELIVERY_ENDPOINTS
PINNED_DELIVERY_BLOB = "e5328c061b39eb6a3ab3a4310a2a0a0dfb3b2ec8"
PINNED_DELIVERY_SIZE = 904
PINNED_DELIVERY_ORIGINS = {
    p:"https://"+urlsplit(u).hostname for p,u in PINNED_DELIVERY_ENDPOINTS.items()
}
PINNED_DELIVERY_PATHS = {p:urlsplit(u).path for p,u in PINNED_DELIVERY_ENDPOINTS.items()}


def reviewed_pinned_delivery(provider, *, read=None, cooldown=0, clock=time.time):
    """Reuse the approved historical pin without duplicate channel or file reads."""
    from v2.source_setup_pinned_file import check_pinned
    row=check_pinned(provider,reader=read or read_fixture,max_bytes=4096,cooldown=cooldown,clock=clock)
    evidence={"reference_commit":PINNED_DELIVERY_COMMIT,"complete_coverage_verified":False,"channel_search_verified":False}
    if (row["status"]=="PINNED_BYTES_OK" and row.get("bytes")==PINNED_DELIVERY_SIZE
            and row.get("sha256")==PINNED_DELIVERY_SHA256 and row.get("git_blob_sha")==PINNED_DELIVERY_BLOB):
        return dict(evidence,status="PUBLIC_PINNED_DOCUMENT_BYTES_VERIFIED",bytes=row["bytes"],
                    document_sha256=row["sha256"],git_blob_sha=row["git_blob_sha"])
    status = "HTTP_"+str(row["http_status"]) if row["status"]=="HTTP_BLOCKED" else (
        "COOLDOWN_ACTIVE" if row["status"]=="COOLDOWN_ACTIVE" else "PINNED_DOCUMENT_UNVERIFIED")
    return dict(evidence,status=status,**({"retry_not_before":row["retry_not_before"]} if "retry_not_before" in row else {}))


PAGES_DEPLOYMENT_ORIGINS = {
    "github-pages":"https://github.github.io",
    "gitlab-pages":"https://pages.gitlab.io",
    "codeberg-pages":"https://forgejo.codeberg.page",
    "cloudflare-pages":"https://submit.pages.dev",
}
PASTE_DOC_ORIGINS = {
    "pastebin":"https://pastebin.com",
    "rentry":"https://rentry.co",
    "dpaste":"https://dpaste.org",
}
from v2.source_public_git_heads import ORIGINS as PUBLIC_GIT_HEAD_ORIGINS, ROUTES as PUBLIC_GIT_HEAD_ROUTES, reviewed_public_git_head
FIXED_PUBLIC_PROJECT_ORIGINS = {
    "codefloe":"https://codefloe.com",
    "gitgud":"https://gitgud.io",
    "framagit":"https://framagit.org",
    "gitee":"https://gitee.com",
}


def reviewed_pages_deployment(provider, *, cooldown=0, read=None, clock=time.time):
    from v2.source_pages_setup import check, MAX_PAGE_BYTES
    evidence={"complete_coverage_verified":False,"channel_search_verified":False}
    if cooldown>clock():
        return dict(evidence,status="COOLDOWN_ACTIVE",retry_not_before=cooldown)
    result=check(provider,read=lambda url:(read or read_fixture)(url,max_bytes=MAX_PAGE_BYTES),clock=clock)
    return dict(evidence,**result)


def reviewed_public_project_identity(provider, *, cooldown=0, read=None, clock=time.time):
    from v2.source_setup_metadata_search import observe
    alias=provider+"-project"
    row=observe((alias,),cooldowns={alias:cooldown},reader=read or read_fixture,clock=clock)["results"][0]
    evidence={k:row[k] for k in ("expected_identity","operation","status","requests","sha256","http_status","retry_not_before","namespace_id","archival_status_verified") if k in row}
    if type(row.get("http_status")) is int:
        evidence["status"]="HTTP_"+str(row["http_status"])
    return dict(evidence,complete_coverage_verified=False,channel_search_verified=False)


def prior_optional_cooldowns(temp, *, clock=time.time):
    """Reuse only cooldown timing from the existing trusted MAIN ancestor artifact.
    An old result is never substituted for fresh successful provider access.
    """
    folder = Path(temp) / "package-e-prior"
    marker = folder / "source-provenance.json"
    if not marker.is_file():
        return {}
    if marker.is_symlink() or marker.stat().st_size > 4096:
        raise ValueError("Invalid prior source provenance")
    proof = json.loads(marker.read_bytes())
    if (set(proof) != {"head", "run", "sha256"}
            or not re.fullmatch(r"[a-f0-9]{40}", str(proof["head"]))
            or type(proof["run"]) is not int or proof["run"] <= 0):
        raise ValueError("Invalid prior source provenance")
    source = folder / "source-live-receipt.json"
    if source.is_symlink() or not source.is_file() or source.stat().st_size > 2_000_000:
        raise ValueError("Invalid prior source receipt")
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != proof["sha256"]:
        raise ValueError("Prior source receipt changed")
    doc = json.loads(raw)
    if (any(doc.get(k) is not False for k in ("channel_discovery","playlist_modified","publication_authorized"))
            or doc.get("readonly_setup_only") is not True
            or doc.get("head", proof["head"]) != proof["head"]):
        raise ValueError("Unexpected prior source scope")
    stamp = dt.datetime.fromisoformat(doc["checked_at"])
    if stamp.tzinfo is None or stamp.timestamp() > clock() + 60:
        raise ValueError("Invalid prior source time")
    rows = doc.get("reviewed_optional_connectivity")
    if not isinstance(rows, dict):
        return {}  # older, pre-connectivity source receipt
    result = {}
    for provider, origin in {**REVIEWED_OPTIONAL_ORIGINS, "hugging-face": "https://huggingface.co", "launchpad": "https://api.launchpad.net", "sourceforge": "https://sourceforge.net", **PINNED_DELIVERY_ORIGINS, **PAGES_DEPLOYMENT_ORIGINS, **FIXED_PUBLIC_PROJECT_ORIGINS, **PUBLIC_GIT_HEAD_ORIGINS, **PASTE_DOC_ORIGINS}.items():
        row = rows.get(provider, {})
        if not isinstance(row, dict):
            raise ValueError("Invalid prior optional provider receipt")
        if "retry_not_before" not in row:
            continue
        if (row.get("status") not in {"HTTP_429", "HTTP_403", "HTTP_503", "COOLDOWN_ACTIVE", "RATE_LIMITED", "SERVICE_COOLDOWN"}
                or any(row.get(k) is not False for k in ("configured_search_accepted","stream_catalogue_verified","publication_allowed","channel_discovery"))
                or row.get("origin", origin) != origin
                or type(row["retry_not_before"]) is not int or row["retry_not_before"] < 0):
            raise ValueError("Invalid prior provider cooldown")
        if row["retry_not_before"] > clock():
            result[provider] = row["retry_not_before"]
    return result


def reviewed_huggingface_dataset_search(*, read=None):
    """One fixed neutral public dataset lookup, never download dataset/media."""
    endpoint = "https://huggingface.co/api/datasets?author=stanfordnlp&search=sst2&limit=5&full=true"
    try:
        raw = (read or api_read)(endpoint, {}, limit=256 * 1024)
        if not isinstance(raw, bytes) or not 0 < len(raw) <= 256 * 1024:
            raise ValueError("Unbounded dataset metadata")
        rows = decode_metadata_json(raw)
        if not isinstance(rows, list) or not 1 <= len(rows) <= 5:
            raise ValueError("Invalid dataset search envelope")
        identities = set()
        expected = False
        for row in rows:
            if (not isinstance(row, dict) or row.get("author") != "stanfordnlp"
                    or row.get("private") is not False or row.get("gated") is not False
                    or row.get("disabled") is not False):
                raise ValueError("Unverified public dataset")
            identity = row.get("id")
            if (not isinstance(identity, str) or not re.fullmatch(r"stanfordnlp/[A-Za-z0-9_.-]+", identity)
                    or identity in identities):
                raise ValueError("Invalid or duplicate dataset identity")
            identities.add(identity)
            if identity == "stanfordnlp/sst2":
                if row.get("_id") != "62a7434b8780c6d7291f6774":
                    raise ValueError("Unexpected immutable dataset identity")
                expected = True
        if not expected:
            raise ValueError("Expected dataset not observed")
        return {"status": "PUBLIC_NEUTRAL_DATASET_SEARCH_VERIFIED",
                "expected_dataset": "stanfordnlp/sst2", "rows": len(rows),
                "response_sha256": hashlib.sha256(raw).hexdigest(),
                "complete_coverage_verified": False, "channel_search_verified": False}
    except HTTPError as exc:
        from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before
        details = http_error_details(exc)
        result = {"status": "HTTP_" + str(exc.code)}
        deadline = retry_not_before(details, now=int(time.time())) if provider_rate_limited(details) else service_retry_not_before(details, now=time.time())
        if deadline:
            result["retry_not_before"] = deadline
    except (ValueError, OSError, TypeError, SafeFetchError, IncompleteRead):
        result = {"status": "UNVERIFIED_RESPONSE"}
    return dict(result, complete_coverage_verified=False, channel_search_verified=False)


def reviewed_launchpad_project_search(*, read=None):
    """Bounded credential-free project search; never follow result links."""
    endpoint = "https://api.launchpad.net/1.0/projects?ws.op=search&text=launchpadlib&ws.size=5"
    try:
        raw = (read or api_read)(endpoint, {}, limit=256 * 1024)
        if not isinstance(raw, bytes) or not 0 < len(raw) <= 256 * 1024:
            raise ValueError("Unbounded project metadata")
        doc = decode_metadata_json(raw)
        if not isinstance(doc, dict) or type(doc.get("start")) is not int or doc["start"] != 0:
            raise ValueError("Invalid project search envelope")
        rows, total = doc.get("entries"), doc.get("total_size")
        if (not isinstance(rows, list) or not 1 <= len(rows) <= 5
                or type(total) is not int or not len(rows) <= total <= 1_000_000):
            raise ValueError("Invalid project search coverage")
        names = set()
        for row in rows:
            if (not isinstance(row, dict) or row.get("private") is not False
                    or row.get("active") is not True or row.get("information_type") != "Public"
                    or row.get("resource_type_link") != "https://api.launchpad.net/1.0/#project"):
                raise ValueError("Unverified public project")
            name = row.get("name")
            if (not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9+.-]{0,127}", name)
                    or name in names or row.get("self_link") != "https://api.launchpad.net/1.0/" + name
                    or row.get("web_link") != "https://launchpad.net/" + name):
                raise ValueError("Invalid or duplicate project identity")
            names.add(name)
        return {"status": "PUBLIC_NEUTRAL_PROJECT_SEARCH_VERIFIED",
                "rows": len(rows), "reported_total": total,
                "response_sha256": hashlib.sha256(raw).hexdigest(),
                "complete_coverage_verified": False, "channel_search_verified": False}
    except HTTPError as exc:
        from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before
        details = http_error_details(exc)
        result = {"status": "HTTP_" + str(exc.code)}
        deadline = retry_not_before(details, now=int(time.time())) if provider_rate_limited(details) else service_retry_not_before(details, now=time.time())
        if deadline:
            result["retry_not_before"] = deadline
    except (ValueError, OSError, TypeError, SafeFetchError, IncompleteRead):
        result = {"status": "UNVERIFIED_RESPONSE"}
    return dict(result, complete_coverage_verified=False, channel_search_verified=False)


def reviewed_sourceforge_project_identity(*, read=None):
    """Verify one known public project's REST identity, not its files or media."""
    endpoint = "https://sourceforge.net/rest/p/sevenzip"
    try:
        raw = (read or api_read)(endpoint, {}, limit=256 * 1024)
        if not isinstance(raw, bytes) or not 0 < len(raw) <= 256 * 1024:
            raise ValueError("Unbounded project metadata")
        doc = decode_metadata_json(raw)
        if (not isinstance(doc, dict) or doc.get("shortname") != "sevenzip"
                or doc.get("_id") != "50c218025fcbc909b58b271b"
                or doc.get("name") != "7-Zip" or doc.get("private") is not False
                or doc.get("status") != "active" or doc.get("moved_to_url") != ""
                or doc.get("url") != "https://sourceforge.net/p/sevenzip/"):
            raise ValueError("Unverified SourceForge project identity")
        return {"status": "PUBLIC_PROJECT_REST_IDENTITY_VERIFIED",
                "expected_project": "sevenzip", "response_sha256": hashlib.sha256(raw).hexdigest(),
                "complete_coverage_verified": False, "channel_search_verified": False}
    except HTTPError as exc:
        from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before
        details = http_error_details(exc)
        result = {"status": "HTTP_" + str(exc.code)}
        deadline = retry_not_before(details, now=int(time.time())) if provider_rate_limited(details) else service_retry_not_before(details, now=time.time())
        if deadline:
            result["retry_not_before"] = deadline
    except (ValueError, OSError, TypeError, SafeFetchError, IncompleteRead):
        result = {"status": "UNVERIFIED_RESPONSE"}
    return dict(result, complete_coverage_verified=False, channel_search_verified=False)


def provider_check(provider, *, credential_statuses=None, optional_receipts=None, neutral_dataset_probe=False, neutral_dataset_cooldown=0, neutral_project_probe=False, neutral_project_cooldown=0, neutral_sourceforge_probe=False, neutral_sourceforge_cooldown=0, delivery_receipts=None, grouped_setup_receipts=None, neutral_paste_cooldowns=None, codeberg_cooldown=0):
    row=registry()[provider]
    same_codeberg_origin=False
    if provider=="forgejo":
        try:
            same_codeberg_origin=approved_instance(provider,os.environ)=="https://codeberg.org"
        except ValueError:
            pass
    if provider=="codeberg" or same_codeberg_origin:
        preflight=(credential_statuses or {}).get("codeberg")
        if codeberg_cooldown>time.time() or preflight is not None:
            held=codeberg_cooldown>time.time() or preflight=="COOLDOWN_ACTIVE"
            status="COOLDOWN_ACTIVE" if held else (preflight if provider=="codeberg" else "CONFIGURED_ALIAS_HELD")
            positive=provider=="codeberg" and status in {"PUBLIC_ENDPOINT_VERIFIED","ACCESS_VERIFIED"}
            return {"provider":provider,"item":row["item"],"status":status,
                "scope":"revision_bound_neutral_credential_receipt" if provider=="codeberg" else "configured_codeberg_alias_held",
                "setup_disposition":"PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING" if positive else "EXTERNAL_ACCESS_PENDING",
                "primary_failure_reason":None if positive else ("PROVIDER_RATE_LIMIT" if held else status),
                "diagnostic_status":None,"diagnostic_failure_reason":None,
                "distribution_rights_verified":False,"credential_presence_verified":False,
                "configured_api_access_verified":False,"channel_search_verified":False,
                "credential_probe_status":preflight,"origin":"https://codeberg.org",
                **({"retry_not_before":codeberg_cooldown} if codeberg_cooldown else {})}
    if provider == "hugging-face" and neutral_dataset_probe and neutral_dataset_cooldown > time.time():
        return {"provider":provider,"item":row["item"],"status":"COOLDOWN_ACTIVE",
                "scope":"fixed_public_setup_only","setup_disposition":"EXTERNAL_ACCESS_PENDING",
                "distribution_rights_verified":False,"credential_presence_verified":False,
                "configured_api_access_verified":False,"channel_search_verified":False,
                "item18_evidence":{"dataset_search":{"status":"COOLDOWN_ACTIVE",
                    "retry_not_before":neutral_dataset_cooldown,"complete_coverage_verified":False,
                    "channel_search_verified":False}}}
    if provider == "launchpad" and neutral_project_probe and neutral_project_cooldown > time.time():
        return {"provider":provider,"item":row["item"],"status":"COOLDOWN_ACTIVE",
                "scope":"fixed_public_setup_only","setup_disposition":"EXTERNAL_ACCESS_PENDING",
                "distribution_rights_verified":False,"credential_presence_verified":False,
                "configured_api_access_verified":False,"channel_search_verified":False,
                "item18_evidence":{"project_search":{"status":"COOLDOWN_ACTIVE",
                    "retry_not_before":neutral_project_cooldown,"complete_coverage_verified":False,
                    "channel_search_verified":False}}}
    if delivery_receipts is not None and (provider in PINNED_DELIVERY_ORIGINS or provider=="githubusercontent"):
        source = "github-raw" if provider=="githubusercontent" else provider
        evidence = delivery_receipts[source]
        verified = evidence["status"]=="PUBLIC_PINNED_DOCUMENT_BYTES_VERIFIED"
        return {"provider":provider,"item":row["item"],
                "status":"SETUP_FIXTURE_OK" if verified else evidence["status"],
                "scope":"shared_pinned_raw_host_identity" if provider=="githubusercontent" else "fixed_pinned_document_bytes",
                "setup_disposition":"PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING" if verified else "EXTERNAL_ACCESS_PENDING",
                "primary_failure_reason":None if verified else evidence["status"],
                "diagnostic_status":None,"diagnostic_failure_reason":None,
                "distribution_rights_verified":False,"credential_presence_verified":False,
                "configured_api_access_verified":False,"channel_search_verified":False,
                "pinned_delivery":dict(evidence,source_provider=source,independent_provider_probe=provider!="githubusercontent")}
    if grouped_setup_receipts is not None and provider in grouped_setup_receipts:
        evidence=grouped_setup_receipts[provider]
        if provider in PUBLIC_GIT_HEAD_ORIGINS:
            origin, identity, endpoint = PUBLIC_GIT_HEAD_ROUTES[provider]
            verified=(evidence["status"]=="PUBLIC_GIT_HEAD_ADVERTISED"
                      and evidence.get("origin")==origin and evidence.get("expected_identity")==identity
                      and evidence.get("endpoint")==endpoint and evidence.get("requests")==1
                      and re.fullmatch(r"[a-f0-9]{40}",str(evidence.get("revision"))) is not None
                      and evidence.get("revision")!="0"*40
                      and re.fullmatch(r"[a-f0-9]{64}",str(evidence.get("sha256"))) is not None
                      and type(evidence.get("bytes")) is int and 0<evidence["bytes"]<=192000
                      and all(evidence.get(k) is False for k in ("configured_api_access_verified",
                          "repository_objects_fetched","complete_coverage_verified","channel_search_verified")))
            status = ("UNVERIFIED_RESPONSE" if evidence["status"]=="PUBLIC_GIT_HEAD_ADVERTISED" and not verified else evidence["status"])
            return {"provider":provider,"item":row["item"],
                    "status":"SETUP_FIXTURE_OK" if verified else status,
                    "scope":"fixed_public_git_head_advertisement",
                    "setup_disposition":"PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING" if verified else "EXTERNAL_ACCESS_PENDING",
                    "primary_failure_reason":None if verified else status,
                    "diagnostic_status":None,"diagnostic_failure_reason":None,
                    "distribution_rights_verified":False,"credential_presence_verified":False,
                    "configured_api_access_verified":False,"channel_search_verified":False,
                    "public_git_head":evidence}
        pages=provider in PAGES_DEPLOYMENT_ORIGINS
        verified=evidence["status"]==("PAGES_DEPLOYMENT_OK" if pages else "FIXED_PROJECT_IDENTITY_OK")
        failed_status=evidence["status"]
        if pages and verified:
            from v2.source_pages_setup import FIXTURES as PAGE_FIXTURES
            _, endpoint, title=PAGE_FIXTURES[provider]
            verified=(evidence.get("provider")==provider and evidence.get("endpoint")==endpoint
                      and evidence.get("host")==urlsplit(endpoint).hostname and evidence.get("title")==title
                      and re.fullmatch(r"[a-f0-9]{64}",str(evidence.get("body_sha256"))) is not None
                      and all(evidence.get(k) is False for k in ("complete_coverage_verified","channel_search_verified")))
            if not verified:
                failed_status="UNVERIFIED_RESPONSE"
        return {"provider":provider,"item":row["item"],
                "status":("SETUP_FIXTURE_OK" if pages else "METADATA_IDENTITY_OK") if verified else failed_status,
                "scope":"fixed_public_pages_deployment" if pages else "fixed_public_project_identity",
                "setup_disposition":"PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING" if verified else "EXTERNAL_ACCESS_PENDING",
                "primary_failure_reason":None if verified else failed_status,
                "diagnostic_status":None,"diagnostic_failure_reason":None,
                "distribution_rights_verified":False,"credential_presence_verified":False,
                "configured_api_access_verified":False,"channel_search_verified":False,
                "pages_deployment" if pages else "public_project_identity":evidence,
                **({"item18_evidence":{"project_status":evidence["status"],
                    **({"project_sha256":evidence["sha256"]} if "sha256" in evidence else {}),
                    "public_page_status":"NOT_REPEATED_IN_GROUPED_API_ROUTE"}} if provider in {"framagit","gitgud"} else {})}
    if provider == "sourceforge" and neutral_sourceforge_probe:
        if neutral_sourceforge_cooldown > time.time():
            evidence = {"status":"COOLDOWN_ACTIVE","retry_not_before":neutral_sourceforge_cooldown,
                        "complete_coverage_verified":False,"channel_search_verified":False}
        else:
            evidence = reviewed_sourceforge_project_identity()
        verified = evidence["status"] == "PUBLIC_PROJECT_REST_IDENTITY_VERIFIED"
        return {"provider":provider,"item":row["item"],
                "status":"METADATA_IDENTITY_OK" if verified else evidence["status"],
                "scope":"fixed_public_project_rest_identity",
                "setup_disposition":"PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING" if verified else "EXTERNAL_ACCESS_PENDING",
                "primary_failure_reason":None if verified else evidence["status"],
                "diagnostic_status":None,"diagnostic_failure_reason":None,
                "distribution_rights_verified":False,"credential_presence_verified":False,
                "configured_api_access_verified":False,"channel_search_verified":False,
                "sourceforge_project_api":evidence}
    if provider in REVIEWED_OPTIONAL_ORIGINS and optional_receipts is not None:
        configured = os.environ.get("V2_"+provider.upper()+"_ORIGIN")
        # A configured alias for the exact same origin must not re-query the
        # same endpoint immediately after a bounded public observation/429.
        try:
            same_origin = bool(configured) and approved_instance(provider, os.environ) == REVIEWED_OPTIONAL_ORIGINS[provider]
        except ValueError:
            same_origin = False
        if not configured or same_origin:
            evidence=optional_receipts[provider]
            observed=evidence["status"]
            status = observed
            scope = "fixed_public_setup_only"
            if same_origin:
                scope = ("approved_instance_neutral_query" if provider == "searxng" or observed == "PUBLIC_NEUTRAL_JSON_API_VERIFIED"
                         else "approved_instance_version_only")
                status = {"PUBLIC_NEUTRAL_JSON_API_VERIFIED":"ACCESS_VERIFIED",
                          "PUBLIC_VERSION_METADATA_VERIFIED":"APPROVED_INSTANCE_METADATA_ONLY"}.get(observed, observed)
            result = {"provider":provider,"item":row["item"],"status":status,
                    "scope":scope,"setup_disposition":setup_disposition(status,None) if same_origin else "EXTERNAL_ACCESS_PENDING",
                    "primary_failure_reason":observed if observed not in {"PUBLIC_VERSION_METADATA_VERIFIED","PUBLIC_NEUTRAL_JSON_API_VERIFIED"} else None,
                    "diagnostic_status":None,"diagnostic_failure_reason":None,
                    "credential_presence_verified":False,"distribution_rights_verified":False,
                    "configured_api_access_verified":same_origin and status=="ACCESS_VERIFIED","channel_search_verified":False}
            if "retry_not_before" in evidence:
                result["retry_not_before"]=evidence["retry_not_before"]
            return result
    if row["mode"]=="retired":
        result={"provider":provider,"item":row["item"],"status":"RETIRED","scope":"none"}
        if provider=="pagure":
            result.update(retired_reference="https://docs.pagure.org/",
                          configured_api_access_verified=False, channel_search_verified=False)
        return result
    from v2.source_paste_setup import ROUTES as PASTE_ROUTES, public_paste_setup
    if provider in PASTE_ROUTES:
        if neutral_paste_cooldowns is None:
            evidence=public_paste_setup(provider,checker=check_provider)
        else:
            from v2.source_paste_setup import reviewed_paste_checker
            evidence=public_paste_setup(provider,checker=lambda f:reviewed_paste_checker(f,reader=read_fixture),
                                        cooldown=neutral_paste_cooldowns.get(provider,0),current_docs=True)
        status="SETUP_FIXTURE_OK" if evidence["public_document_observed"] else evidence["observations"][0]["status"]
        return {"provider":provider,"item":row["item"],"status":status,
                "scope":"fixed_public_paste_document_only",
                "setup_disposition":("PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING"
                    if evidence["public_document_observed"] else "EXTERNAL_ACCESS_PENDING"),
                "primary_failure_reason":("HTTP_RESPONSE" if status.startswith("HTTP_") else {
                    "UNEXPECTED_RESPONSE":"RESPONSE_VALIDATION_FAILED",
                    "SIZE_LIMIT":"RESPONSE_SIZE_LIMIT",
                    "READ_OR_DECODE_ERROR":"READ_OR_DECODE_UNVERIFIED",
                    "UNVERIFIED_RECEIPT":"RESPONSE_VALIDATION_FAILED",
                }.get(status)), "diagnostic_status":None,"diagnostic_failure_reason":None,
                "credential_presence_verified":False,"distribution_rights_verified":False,
                "paste_setup":evidence}
    alias=RECHECK.get(provider,ALIASES.get(provider,provider))
    scope="public_metadata"
    primary_failure = None
    item18_evidence = {}

    def observed_read(reader, *args, **kwargs):
        # The fixture and identity validators intentionally group transport failures.
        # Capture the fixed failure reason before they reduce it to a generic status.
        nonlocal primary_failure
        try:
            return reader(*args, **kwargs)
        except Exception as error:
            primary_failure = _diagnostic_failure(error)[1]
            raise

    def metadata_read(endpoint):
        return observed_read(read_fixture, endpoint)

    def authenticated_read(endpoint, headers):
        return observed_read(api_read, endpoint, headers)
    def run():
        nonlocal scope
        if provider in ("brave-search","google-custom-search"):
            key="BRAVE_SEARCH_API_KEY" if provider=="brave-search" else "GOOGLE_CUSTOM_SEARCH_API_KEY"
            if credential_statuses is not None:
                scope="revision_bound_neutral_credential_receipt"
                return credential_statuses[provider]
            if not os.environ.get(key, "").strip():
                return "OPTIONAL_API_KEY_MISSING"
            if provider=="google-custom-search" and not os.environ.get("GOOGLE_CUSTOM_SEARCH_ENGINE_ID", "").strip():
                return "APPROVED_ENGINE_ID_PENDING"
            token=required(os.environ,key)
            if len(token)>4096:
                raise ValueError("Invalid credential")
            req=search_request(provider,engine_id=os.environ.get("GOOGLE_CUSTOM_SEARCH_ENGINE_ID"))
            scope="authenticated_neutral_query"
            validate_search_response(provider,decode_metadata_json(authenticated_read(req["endpoint"],{req["credential_header"]:token})))
            return "ACCESS_VERIFIED"
        if provider in ITEM18_SCOPES:
            scope=ITEM18_SCOPES[provider]
            if provider in {"hugging-face","launchpad"}:
                # A name in a JSON body is not sufficient: use the existing
                # exact public model/distribution validators.
                reader=metadata_read
                if provider=="hugging-face" and os.environ.get("HUGGING_FACE_READ_API_TOKEN"):
                    token=required(os.environ,"HUGGING_FACE_READ_API_TOKEN")
                    if len(token)>4096:
                        raise ValueError("Invalid credential")
                    scope="authenticated_fixed_model_identity"
                    reader=lambda endpoint: ("application/json",authenticated_read(endpoint,{"Authorization":"Bearer "+token}))
                proof=verify(alias,read=reader)
                if proof.get("status")=="METADATA_IDENTITY_OK":
                    item18_evidence["identity"]=proof["metadata"]
                    if provider == "hugging-face" and neutral_dataset_probe:
                        item18_evidence["dataset_search"] = reviewed_huggingface_dataset_search()
                    if provider == "launchpad" and neutral_project_probe:
                        item18_evidence["project_search"] = reviewed_launchpad_project_search()
                return proof["status"]
            if provider=="framagit":
                from v2.source_setup_metadata_search import observe as observe_fixed_project
                # Public fixed project only, not a search or authenticated API acceptance.
                project=observe_fixed_project(("framagit-project",),reader=read_fixture)["results"][0]
                item18_evidence["project_status"]=project["status"]
                if project.get("sha256"):
                    item18_evidence["project_sha256"]=project["sha256"]
                if project["status"]=="FIXED_PROJECT_IDENTITY_OK":
                    item18_evidence["public_page_status"]=check_provider("framagit-connection")["status"]
                    return "METADATA_IDENTITY_OK"
                item18_evidence["public_page_status"]="NOT_PROBED_AFTER_PROJECT_FAILURE"
                if project.get("http_status"):
                    return "HTTP_"+str(project["http_status"])
                return project["status"]
            return check_provider(alias,read=metadata_read)["status"]
        if provider == "gitea":
            token = os.environ.get(AUTH[provider][0])
            if token:
                scope = "authenticated_fixed_metadata"
                return verify(alias, read=lambda endpoint: (
                    "application/json", authenticated_read(endpoint, {"Authorization": "token " + token})
                ))["status"]
            return verify(alias, read=metadata_read)["status"]
        if provider in DIAGNOSTICS:
            return verify(DIAGNOSTICS[provider])["status"]
        if provider in CATALOGUE_REPOSITORIES:
            return verify(provider)["status"]
        if provider=="searxng":
            if not os.environ.get("V2_SEARXNG_ORIGIN"):
                return "APPROVED_INSTANCE_PENDING"
            req=search_request(provider,approved_instance=approved_instance(provider,os.environ))
            scope="approved_instance_neutral_query"
            validate_search_response(provider,decode_metadata_json(authenticated_read(req["endpoint"],{})))
            return "ACCESS_VERIFIED"
        if provider=="forgejo":
            if not os.environ.get("V2_FORGEJO_ORIGIN"):
                return "APPROVED_INSTANCE_PENDING"
            endpoint=approved_instance(provider,os.environ)+"/api/v1/version"
            from v2.source_metadata_adapters import forge_version
            scope="approved_instance_version_only"
            forge_version(decode_metadata_json(authenticated_read(endpoint,{})),"approved-instance")
            return "APPROVED_INSTANCE_METADATA_ONLY"
        if provider=="youtube":
            return "OFFICIAL_LINK_RESULTS_SEPARATE_API_PENDING"
        if provider=="official-broadcasters":
            return "PUBLISHER_RESULTS_SEPARATE"
        if provider in ("other-authorized-tv-directories","onureroz-catalogue"):
            return "CATALOGUE_RESULTS_SEPARATE"
        if alias in FIXTURES:
            auth=AUTH.get(provider)
            if auth and FIXTURES[alias][1] in {"identity","version","gist-shape","archive-item"} and os.environ.get(auth[0]):
                scope="authenticated_fixed_metadata"
                def reader(url):
                    return "application/json",authenticated_read(url,{auth[1]:auth[2]+os.environ[auth[0]]})
                return check_provider(alias,read=reader)["status"]
            if provider in PUBLIC_DIAGNOSTICS:
                return check_provider(alias, read=metadata_read)["status"]
            return check_provider(alias)["status"]
        return "APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING"
    status=attempt(run)
    if primary_failure is None:
        # Some fixed fixture/identity adapters return a normalized failure
        # status rather than propagating the original exception. Preserve
        # the known HTTP/validation class without guessing a transport cause.
        primary_failure = ("HTTP_RESPONSE" if re.fullmatch(r"HTTP_[1-5][0-9]{2}", status) else {
            "SIZE_LIMIT": "RESPONSE_SIZE_LIMIT",
            "UNEXPECTED_RESPONSE": "RESPONSE_VALIDATION_FAILED",
            "UNEXPECTED_METADATA": "RESPONSE_VALIDATION_FAILED",
            "READ_OR_DECODE_ERROR": "READ_OR_DECODE_UNVERIFIED",
        }.get(status))
    diagnostic, blocker = public_diagnostic_evidence(provider) if provider in PUBLIC_DIAGNOSTICS else (None, None)
    result={"setup_disposition":setup_disposition(status,diagnostic),"primary_failure_reason":primary_failure,"diagnostic_status":diagnostic,"diagnostic_failure_reason":blocker,"provider":provider,"item":row["item"],"status":status,"scope":scope,
            "credential_presence_verified":False,"distribution_rights_verified":False}
    if provider in IDENTITY_KEYS and credential_statuses and provider in credential_statuses:
        result["credential_probe_status"] = credential_statuses[provider]
        result["channel_search_verified"] = False
    if provider == "gitlab-snippets":
        result.update(global_public_listing_verified=(
            result.get("credential_probe_status") == "PUBLIC_SNIPPET_LISTING_VERIFIED"),
            full_snippets_api_acceptance=False)
    if provider in ITEM18_SCOPES:
        result.update(configured_api_access_verified=False,channel_search_verified=False,
                      item18_evidence=item18_evidence)
        if status in {"SETUP_FIXTURE_OK","METADATA_IDENTITY_OK"} or item18_evidence.get("public_page_status")=="SETUP_FIXTURE_OK":
            result["setup_disposition"]="PUBLIC_DIAGNOSTIC_OBSERVED_FULL_ACCESS_PENDING"
    return result

# These are existing canonical counterparts, not independent replacement sources.
GITLAB_COUNTERPARTS = {
    "iptv-org-gitlab-tur": "iptv-org-tur-language",
    "iptv-org-gitlab-tr": "iptv-org-tr",
}


def catalogue_check(row, *, dispositions=None, reader=None, sleeper=None,
                    cooldowns=None, clock=time.time):
    from v2.discover import parse_inventory
    from v2.discovery_provider_requests import (
        http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before,
    )
    reader = reader or read_fixture
    sleeper = sleeper or time.sleep
    cooldowns = {} if cooldowns is None else cooldowns
    observation = {}
    attempts = []
    deadline = 0
    host = urlsplit(row["url"]).hostname

    def run():
        nonlocal deadline
        if cancelled_catalogue(row):
            return CANCELLED_STATUS
        if (dispositions or {}).get(row["id"]) in {"KALICI_404_PASIF", "PASSIVE_ALIAS"}:
            return dispositions[row["id"]]
        if not allowed_source(row["connector"], row["url"]):
            return "UNAPPROVED"
        if cooldowns.get(host, 0) > clock():
            deadline = cooldowns[host]
            return "COOLDOWN_ACTIVE"
        # Preserve the existing special-source pace and never retry refusals.
        restricted = row["connector"] == "onureroz-catalogue"
        if restricted:
            sleeper(3)
        for number in range(2):
            observation.clear()
            try:
                kind, body = reader(row["url"], max_bytes=25_000_000, observation=observation)
                attempts.append("HTTP_200")
                break
            except HTTPError as exc:
                status = "HTTP_"+str(exc.code)
                attempts.append(status)
                details = http_error_details(exc)
                now = clock()
                if provider_rate_limited(details):
                    deadline = retry_not_before(details, now=int(now))
                    cooldowns[host] = deadline
                    return status  # no second request after quota rejection
                if details["http_status"] != 503:
                    return status
                deadline = service_retry_not_before(details, now=now)
                # One short bounded retry of 503; server maintenance windows
                # beyond the budget are deferred, never shortened.
                if not deadline:
                    deadline = __import__("math").ceil(now)+3
                cooldowns[host] = deadline
                wait = max(0, deadline-now)
                if restricted or number or wait > 15:
                    return status
                sleeper(wait)
                if clock() < deadline:
                    return status
        else:
            return "HTTP_503"
        if len(body) > 25_000_000 or kind == "text/html":
            return "UNVERIFIED_FORMAT"
        observation["sha256"] = hashlib.sha256(body).hexdigest()
        try:
            _, entries = parse_inventory(body.decode("utf-8-sig"))
        except (ValueError, UnicodeError):
            return "UNVERIFIED_FORMAT"
        return "CATALOGUE_DOCUMENT_OBSERVED" if entries else "UNVERIFIED_FORMAT"
    status = attempt(run)
    result = {"id": row["id"], "status": status, "http_observation": observation,
              "http_attempts": attempts,
              "distribution_rights_verified": False, "content_freshness_verified": False}
    if deadline > clock():
        result["retry_not_before"] = deadline
    return result


def catalogue_batch(rows, *, dispositions=None, reader=None, sleeper=None, clock=time.time):
    """One in-flight catalogue request per origin; keep the input order.
    Independent hosts may run concurrently. A shared origin retains cooldown
    for the whole bounded audit and restricted sources keep their own pace.
    """
    from collections import defaultdict
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[urlsplit(row["url"]).hostname].append((index,row))

    def host_batch(group):
        cooldowns = {}
        return [(index,catalogue_check(row,dispositions=dispositions,reader=reader,
                                       sleeper=sleeper,clock=clock,cooldowns=cooldowns))
                for index,row in group]

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = [item for group in pool.map(host_batch,groups.values()) for item in group]
    return [receipt for _,receipt in sorted(results)]


def closure_catalogue_summary(inventory, receipts):
    """Keep original failures distinct from already configured canonical counterparts."""
    rows = {r["id"]: r for r in inventory["catalogues"]}
    by_id = {r["id"]: r for r in receipts}
    if len(by_id) != len(receipts) or set(by_id) != set(rows):
        raise ValueError("Incomplete or duplicate catalogue receipt")
    def observed(identity):
        return by_id.get(identity, {}).get("status") == "CATALOGUE_DOCUMENT_OBSERVED"
    mirrors = {identity: {"original_status": by_id[identity]["status"],
                          "canonical_id": counterpart,
                          "canonical_observed": observed(counterpart),
                          "original_access_verified": observed(identity)}
               for identity, counterpart in GITLAB_COUNTERPARTS.items()}
    onureroz = {identity: by_id[identity]["status"] for identity, row in rows.items()
                if row["connector"] == "onureroz-catalogue"}
    # A configured country label alone cannot prove independent provenance.
    independent = [identity for identity, row in rows.items()
                   if row.get("scope") == "CY-NORTH"
                   and row.get("connector") != "iptv-org"
                   and observed(identity)]
    return {"gitlab": mirrors, "onureroz": onureroz,
            "cy_north_observed_candidates": independent,
            "independent_cy_north_verified": False,
            "independent_cy_north_status": CANCELLED_STATUS,
            "publication_authorized": False, "channel_discovery": False}

def publisher_check(row, *, reader=None):
    if row not in PUBLISHERS:
        raise ValueError("Unregistered publisher row")
    observation={}
    evidence={}
    expected_domain=urlsplit(row[1]).hostname
    def run():
        kind,body=(reader or read_fixture)(row[1],max_bytes=2_000_000,observation=observation)
        if (observation.get("http_status")!=200 or observation.get("host")!=expected_domain
                or kind not in {"text/html","application/xhtml+xml"} or not isinstance(body,bytes)
                or not 0<len(body)<=2_000_000):
            return "PUBLISHER_DOCUMENT_UNVERIFIED"
        evidence.update(body_sha256=hashlib.sha256(body).hexdigest(),observed_body_bytes=len(body),observed_mime=kind)
        return "PUBLISHER_LINK_VERIFIED" if publisher_identity(row[0],body)["link_verified"] else "PUBLISHER_LINK_UNVERIFIED"
    status=attempt(run)
    return {"publisher":row[0],"status":status,"http_observation":observation,
            "expected_domain":expected_domain,"publisher_domain_verified":status=="PUBLISHER_LINK_VERIFIED",
            "content_freshness_verified":False,**evidence}

class ForgejoSearchRejected(ValueError):
    """Fixed, non-sensitive failure reason for the reviewed neutral fixture."""


def verified_forgejo_neutral_search(api, endpoint):
    """Fixed public repo identity from Forgejo's official contributor docs.
    Search is scoped to the observed official organization, not its forks.
    One bounded metadata page, no links followed or channel discovery.
    """
    if endpoint != REVIEWED_OPTIONAL_ORIGINS["forgejo"]:
        raise ValueError("Unreviewed Forgejo origin")
    raw = api(endpoint + "/api/v1/repos/search?q=runner&uid=3&exclusive=true&private=false&archived=false&limit=5", {})
    try:
        doc = decode_metadata_json(raw)
    except ValueError as exc:
        raise ForgejoSearchRejected("INVALID_JSON") from exc
    if not isinstance(doc, dict) or doc.get("ok") is not True:
        raise ForgejoSearchRejected("INVALID_ENVELOPE")
    rows = doc.get("data")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 5:
        raise ForgejoSearchRejected("INVALID_PAGE")
    identities = set()
    matched = False
    for row in rows:
        if not isinstance(row, dict) or row.get("private") is not False or row.get("archived") is not False:
            raise ForgejoSearchRejected("INVALID_PUBLIC_REPOSITORY")
        owner = row.get("owner")
        if (not isinstance(owner, dict) or type(owner.get("id")) is not int or owner["id"] != 3
                or owner.get("login") != "forgejo"):
            raise ForgejoSearchRejected("UNEXPECTED_OWNER")
        identity = row.get("full_name")
        if (not isinstance(identity, str) or not re.fullmatch(r"forgejo/[A-Za-z0-9_.-]+", identity)
                or identity.casefold() in identities):
            raise ForgejoSearchRejected("INVALID_OR_DUPLICATE_IDENTITY")
        identities.add(identity.casefold())
        if identity == "forgejo/runner":
            if type(row.get("id")) is not int or row["id"] != 2 or row.get("fork") is not False:
                raise ForgejoSearchRejected("UNEXPECTED_REPOSITORY_ID")
            matched = True
    if not matched:
        raise ForgejoSearchRejected("EXPECTED_REPOSITORY_NOT_OBSERVED")
    return {"expected_repository": "forgejo/runner", "owner_id": 3, "repository_id": 2, "rows": len(rows),
            "response_sha256": hashlib.sha256(raw).hexdigest(),
            "complete_coverage_verified": False}


def reviewed_optional_connectivity(inventory, *, api=api_read, reader=read_fixture, cooldowns=None, clock=time.time):
    """Probe only the two active reviewed public addresses, not channel search.

    Neutral setup observations supplement the configured-instance receipts;
    they never approve an arbitrary origin, stream, or publication.
    """
    reviewed = {row["provider"]: row for row in inventory["providers"]}
    fixed = REVIEWED_OPTIONAL_ORIGINS
    output = {"independent-cy-north": {"status": CANCELLED_STATUS,
                "configured_search_accepted": False, "stream_catalogue_verified": False,
                "publication_allowed": False, "channel_discovery": False}}
    cooldowns = {} if cooldowns is None else cooldowns
    if not isinstance(cooldowns,dict) or any(type(v) is not int or v<0 for v in cooldowns.values()):
        raise ValueError("Invalid setup cooldowns")
    for provider, endpoint in fixed.items():
        approved = any(row.get("origin") == endpoint for row in
                       reviewed[provider].get("reviewed_instance_candidates", ()))
        if not approved:
            output[provider] = {"status": "UNREGISTERED_REVIEWED_ADDRESS"}
            continue
        evidence = {}
        def inspect():
            if provider == "forgejo":
                evidence.update(verified_forgejo_neutral_search(api, endpoint))
                return "PUBLIC_NEUTRAL_JSON_API_VERIFIED"
            if provider == "searxng":
                request = search_request("searxng", approved_instance=endpoint)
                validate_search_response("searxng", decode_metadata_json(api(request["endpoint"], {})))
                return "PUBLIC_NEUTRAL_JSON_API_VERIFIED"
            raise ValueError("Unregistered active optional provider")
        from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before
        deadline=cooldowns.get(provider,0)
        if deadline>clock():
            status="COOLDOWN_ACTIVE"
        else:
            try:
                status=inspect()
            except HTTPError as exc:
                details=http_error_details(exc)
                deadline=retry_not_before(details,now=int(clock())) if provider_rate_limited(details) else service_retry_not_before(details,now=clock())
                if deadline: cooldowns[provider]=deadline
                status="HTTP_"+str(exc.code)
            except ForgejoSearchRejected as exc:
                status="UNVERIFIED_FORGEJO_SEARCH"
                evidence["failure_reason"] = str(exc)
            except (ValueError, OSError, TypeError, SafeFetchError, IncompleteRead) as exc:
                status="UNVERIFIED_"+type(exc).__name__
        output[provider] = {"status": status, "origin": endpoint, "configured_search_accepted": False,
                            "stream_catalogue_verified": False, "publication_allowed": False,
                            "channel_discovery": False}
        if deadline: output[provider]["retry_not_before"]=deadline
        if "failure_reason" in evidence:
            output[provider]["neutral_search_failure_reason"] = evidence["failure_reason"]
        elif evidence:
            output[provider]["neutral_repository_search"] = evidence
    return output


def acceptance_summary(providers,catalogues,publishers):
    active=[r for r in catalogues if r["status"] not in {"KALICI_404_PASIF", "PASSIVE_ALIAS", CANCELLED_STATUS}]
    observed=sum(r["status"]=="CATALOGUE_DOCUMENT_OBSERVED" for r in active)
    domains=sum(r.get("publisher_domain_verified") is True for r in publishers)
    return {"item28":{"active_catalogues":len(active),"observed_catalogues":observed,
                      "document_access_complete":bool(active) and observed==len(active),
                      "discovery_coverage_verified":False},
            "item29":{"distribution_rights_verified":False,"content_freshness_verified":False},
            "item30":{"first_party_links_verified":domains,"registered_publishers":len(publishers),
                      "full_publisher_acceptance":False},
            "secret_presence_verified":False}

def main():
    inventory=json.loads((Path(__file__).parent/"config/catalogue_access_inventory.json").read_text())
    credential_statuses = None
    codeberg_cooldown=0
    if os.environ.get("GITHUB_EVENT_NAME") == "push" and os.environ.get("GITHUB_REF") == "refs/heads/main":
        from v2.package_e_prior_checkpoint import prior_codeberg_cooldown,read_codeberg_row
        temp=Path(os.environ["RUNNER_TEMP"])
        head=os.environ.get("GITHUB_SHA")
        codeberg_cooldown=prior_codeberg_cooldown(temp)
        receipt_path=temp/"package-a-credentials.json"
        if receipt_path.is_file():
            with receipt_path.open("rb") as receipt:
                credential_statuses = search_credential_statuses(receipt.read(2_000_001), head)
            codeberg_cooldown=max(codeberg_cooldown,read_codeberg_row(receipt_path,"credentials",head).get("retry_not_before",0))
        pagination=temp/"package-e-pagination.json"
        if pagination.is_file():
            codeberg_cooldown=max(codeberg_cooldown,read_codeberg_row(pagination,"providers",head).get("retry_not_before",0))
    from v2.package3_common_engine import reviewed_setup_metadata_batch
    cooldowns = (prior_optional_cooldowns(os.environ["RUNNER_TEMP"])
                 if os.environ.get("GITHUB_EVENT_NAME") == "push" and os.environ.get("GITHUB_REF") == "refs/heads/main" else {})
    optional=reviewed_setup_metadata_batch(inventory,cooldowns=cooldowns)
    with ThreadPoolExecutor(max_workers=4) as pool:
        delivery = dict(zip(PINNED_DELIVERY_ORIGINS,pool.map(
            lambda p: reviewed_pinned_delivery(p,cooldown=cooldowns.get(p,0)),PINNED_DELIVERY_ORIGINS)))
        grouped_setup = dict(zip(PAGES_DEPLOYMENT_ORIGINS,pool.map(
            lambda p: reviewed_pages_deployment(p,cooldown=cooldowns.get(p,0)),PAGES_DEPLOYMENT_ORIGINS)))
        grouped_setup.update(zip(FIXED_PUBLIC_PROJECT_ORIGINS,pool.map(
            lambda p: reviewed_public_project_identity(p,cooldown=cooldowns.get(p,0)),FIXED_PUBLIC_PROJECT_ORIGINS)))
        grouped_setup.update(zip(PUBLIC_GIT_HEAD_ORIGINS,pool.map(
            lambda p: reviewed_public_git_head(p,cooldown=cooldowns.get(p,0)),PUBLIC_GIT_HEAD_ORIGINS)))
        providers=list(pool.map(lambda p: provider_check(p, credential_statuses=credential_statuses, optional_receipts=optional, neutral_dataset_probe=True, neutral_dataset_cooldown=cooldowns.get("hugging-face",0), neutral_project_probe=True, neutral_project_cooldown=cooldowns.get("launchpad",0), neutral_sourceforge_probe=True, neutral_sourceforge_cooldown=cooldowns.get("sourceforge",0), delivery_receipts=delivery, grouped_setup_receipts=grouped_setup, neutral_paste_cooldowns=cooldowns, codeberg_cooldown=codeberg_cooldown),registry()))
        dispositions=inventory.get("readonly_catalogue_dispositions",{})
        catalogues=catalogue_batch([r for r in inventory["catalogues"] if r["connector"]!="onureroz-catalogue"],
                                  dispositions=dispositions)
        # Keep the separately reviewed special source serial and after the other hosts.
        catalogues.extend(catalogue_batch([r for r in inventory["catalogues"] if r["connector"]=="onureroz-catalogue"],
                                          dispositions=dispositions))
        publishers=list(pool.map(publisher_check,PUBLISHERS))
    report=dict(head=os.environ.get("GITHUB_SHA"),checked_at=dt.datetime.now(dt.timezone.utc).isoformat(),providers=providers,catalogues=catalogues,publishers=publishers,
                channel_discovery=False,playlist_modified=False,publication_authorized=False,
                rights_and_freshness_verified=False,
                item29_status="INDEPENDENT_RIGHTS_AND_CONTENT_FRESHNESS_PENDING",
                item30_status="PUBLISHER_LINK_IDENTITY_ONLY")
    from v2.owner_media_eligibility import run_if_authorized as media_eligibility
    from v2.playlist_parts_manager import ROOT
    eligibility=media_eligibility(ROOT,os.environ)
    if eligibility is not None:
        report["owner_media_eligibility"]=eligibility
    report["acceptance_summary"]=acceptance_summary(providers,catalogues,publishers)
    report["package_e_catalogue_closure"] = closure_catalogue_summary(inventory, catalogues)
    from v2.catalogue_repository_coverage import named_catalogue_coverage
    report["named_catalogue_coverage"] = named_catalogue_coverage(
        [r for r in inventory["catalogues"] if not cancelled_catalogue(r)],
        {r["id"]:r["status"] for r in catalogues},{r["provider"]:r["status"] for r in providers})
    dataset = next((p.get("item18_evidence",{}).get("dataset_search") for p in providers if p["provider"]=="hugging-face"),None)
    if dataset is not None:
        optional["hugging-face"] = dict(dataset, origin="https://huggingface.co",
            configured_search_accepted=False, stream_catalogue_verified=False,
            publication_allowed=False, channel_discovery=False)
    project = next((p.get("item18_evidence",{}).get("project_search") for p in providers if p["provider"]=="launchpad"),None)
    if project is not None:
        optional["launchpad"] = dict(project, origin="https://api.launchpad.net",
            configured_search_accepted=False, stream_catalogue_verified=False,
            publication_allowed=False, channel_discovery=False)
    sf_project = next((p.get("sourceforge_project_api") for p in providers if p["provider"]=="sourceforge"),None)
    if sf_project is not None:
        optional["sourceforge"] = dict(sf_project, origin="https://sourceforge.net",
            configured_search_accepted=False, stream_catalogue_verified=False,
            publication_allowed=False, channel_discovery=False)
    for provider, receipt in delivery.items():
        optional[provider] = dict(receipt,origin=PINNED_DELIVERY_ORIGINS[provider],
            configured_search_accepted=False,stream_catalogue_verified=False,
            publication_allowed=False,channel_discovery=False)
    for provider, receipt in grouped_setup.items():
        origin = {**PAGES_DEPLOYMENT_ORIGINS,**FIXED_PUBLIC_PROJECT_ORIGINS,**PUBLIC_GIT_HEAD_ORIGINS}[provider]
        optional[provider] = dict(receipt,origin=origin,
            configured_search_accepted=False,stream_catalogue_verified=False,
            publication_allowed=False,channel_discovery=False)
    for row in providers:
        p=row["provider"]
        if p in PASTE_DOC_ORIGINS:
            receipt=row.get("paste_setup",{})
            if receipt.get("retry_not_before"):
                optional[p]={"status":receipt["cooldown_status"],"retry_not_before":receipt["retry_not_before"],
                    "origin":PASTE_DOC_ORIGINS[p],"configured_search_accepted":False,
                    "stream_catalogue_verified":False,"publication_allowed":False,"channel_discovery":False}
    report["reviewed_optional_connectivity"] = optional
    report["owner_cancelled_catalogue_ids"] = sorted(r["id"] for r in catalogues if r["status"]==CANCELLED_STATUS)
    report["external_optional_pending"] = [r["provider"] for r in providers if r["status"] in {"OPTIONAL_API_KEY_MISSING","APPROVED_ENGINE_ID_PENDING","OFFICIAL_LINK_RESULTS_SEPARATE_API_PENDING","APPROVED_INSTANCE_PENDING","APPROVED_INSTANCE_METADATA_ONLY"}]
    report["readonly_setup_only"] = True
    print(json.dumps(report,ensure_ascii=False,indent=2))
    Path(os.environ["RUNNER_TEMP"],"source-live-receipt.json").write_text(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":
    main()
