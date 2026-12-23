"""Source setup connector registry. No channel search at import or CLI execution."""
import json
import http.client
from v2.shared_url_safe_probe import SafeFetchError
import re
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.error import HTTPError
from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before
from v2.shared_url_identity import normalized_url

CONFIG = Path(__file__).parent / "config/package2_connectors.json"
LIMIT = 25_000_000


def registry():
    rows = json.loads(CONFIG.read_text(encoding="utf-8"))["sources"]
    result = {row["id"]: row for row in rows}
    if len(result) != len(rows) or {row["item"] for row in rows} != set(range(13, 28)):
        raise ValueError("Invalid source registry")
    return result


def allowed_source(provider, url):
    row = registry()[provider]
    if row["mode"] == "retired" or not row["target"]:
        return False
    if not isinstance(url, str) or any(c.isspace() for c in url) or "\\" in url:
        return False
    try:
        p = urlsplit(url)
        target = row["target"].split("/", 1)
        host = target[0]
        if (p.scheme != "https" or not p.hostname or p.username is not None
                or p.password is not None or p.port not in (None, 443) or p.fragment):
            return False
        match = (p.hostname.endswith(host[1:]) and p.hostname != host[2:]) if host.startswith("*.") else p.hostname == host
        return match and (len(target) == 1 or p.path == "/" + target[1] or p.path.startswith("/" + target[1] + "/"))
    except ValueError:
        return False


def inspect_configured(provider, url, *, reader, cooldowns, clock=time.time, propagate_errors=False):
    """Inspect an explicitly reviewed source URL; reader must use pinned HTTPS.
    No credentials, response bodies or URLs are returned in public receipts.
    This is connectivity evidence, not channel or distribution acceptance.
    """
    row = registry()[provider]
    if row["mode"] == "retired":
        return {"status": "RETIRED_STATIC", "requests": 0}
    until = cooldowns.get(provider, 0)
    if type(until) is not int or until < 0:
        raise ValueError("Invalid cooldown")
    if until > clock():
        return {"status": "COOLDOWN_ACTIVE", "requests": 0, "retry_not_before": until}
    if not allowed_source(provider, url):
        return {"status": "SOURCE_NOT_APPROVED", "requests": 0}
    try:
        raw = reader(url, LIMIT, 8)
        if not isinstance(raw, bytes) or not 0 < len(raw) <= LIMIT:
            raise ValueError("Invalid bounded response")
        return {"status": "SOURCE_BYTES_OBSERVED", "requests": 1,
                "bytes": len(raw), "channel_acceptance": False}
    except HTTPError as exc:
        if propagate_errors:
            raise
        details = http_error_details(exc)
        if provider_rate_limited(details):
            deadline = retry_not_before(details, now=int(clock()))
            cooldowns[provider] = deadline
            return {"status": "RATE_LIMITED", "requests": 1, "retry_not_before": deadline}
        deadline=service_retry_not_before(details,now=clock())
        if deadline:
            cooldowns[provider]=deadline
        return {"status": "HTTP_" + str(exc.code), "requests": 1}
    except (OSError, ValueError, TypeError, http.client.HTTPException, SafeFetchError):
        if propagate_errors:
            raise
        return {"status": "INCOMPLETE", "requests": 1}


def approved_catalogue_hints(provider, url, text, live_text, scope, blocked_hashes, *, backup_text=None):
    """Use the common candidate policy, never publish or assert clear AV."""
    from v2.discover import candidate_pool, parse_inventory, parse_exclusion_inventory
    from v2.shared_url_identity import url_hashes
    if not allowed_source(provider, url) or blocked_hashes is None:
        raise ValueError("Approved source and authenticated exclusion index required")
    if backup_text is None:
        raise ValueError("Independent YEDEKLER inventory required")
    parse_exclusion_inventory(live_text)
    parse_exclusion_inventory(backup_text)
    parse_inventory(text)
    candidates, _ = candidate_pool([(provider, text)], live_text, {provider: scope}, blocked=blocked_hashes, backup_text=backup_text)
    return [row for row in candidates if not (url_hashes(row["url"]) & blocked_hashes)]


def read_catalogue(provider, url, *, cooldowns, reader=None, propagate_errors=False):
    """Bounded pinned HTTPS catalogue adapter, with no redirects or partial reads."""
    from v2.shared_url_safe_probe import vetted_target, PinnedHTTPS
    from v2.discover import parse_inventory
    def pinned(url, limit, timeout):
        scheme, host, port, ip, path = vetted_target(url)
        if scheme != "https" or port != 443:
            raise ValueError("HTTPS required")
        conn = PinnedHTTPS(host, port, ip, timeout)
        try:
            conn.request("GET", path, headers={"Accept-Encoding": "identity",
                         "User-Agent": "MADSC55-TV-V2 source connector"})
            res = conn.getresponse()
            if res.status != 200:
                raise HTTPError(url, res.status, "Source unavailable", dict(res.getheaders()), None)
            if res.getheader("Content-Encoding", "identity").lower() != "identity":
                raise ValueError("Unsupported encoding")
            length = res.getheader("Content-Length")
            if length is not None and (not length.isdecimal() or int(length) > limit):
                raise ValueError("Invalid source length")
            raw = res.read(limit + 1)
            if not 0 < len(raw) <= limit or (length is not None and len(raw) != int(length)):
                raise ValueError("Incomplete source")
            return raw
        finally:
            conn.close()
    payload = []
    def capture(url, limit, timeout):
        raw = (reader or pinned)(url, limit, timeout)
        payload.append(raw)
        return raw
    receipt = inspect_configured(provider, url, reader=capture, cooldowns=cooldowns, propagate_errors=propagate_errors)
    if receipt["status"] != "SOURCE_BYTES_OBSERVED":
        raise ValueError(receipt["status"])
    return parse_inventory(payload[0].decode("utf-8-sig"))
