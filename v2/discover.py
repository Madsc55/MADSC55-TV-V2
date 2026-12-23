#!/usr/bin/env python3
"""V2 independent, read-only IPTV candidate discovery. Stdlib only."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
import pathlib
import re
import socket
import time
import urllib.error
import urllib.request
if __package__:
    from .discovery_provider_requests import MAX_ATTEMPTS, REQUEST_ERRORS, retry_delay
    from .identity_metadata import identity_metadata
    from .owner_metadata_filter import TARGET, excluded_metadata, flagged, target_channel, valid_stream_url
    from .shared_url_identity import label, normalized_url, summarize_shared_urls, url_hashes
    from .source_loss_audit import compare
else:
    from discovery_provider_requests import MAX_ATTEMPTS, REQUEST_ERRORS, retry_delay
    from identity_metadata import identity_metadata
    from owner_metadata_filter import TARGET, excluded_metadata, flagged, target_channel, valid_stream_url
    from shared_url_identity import label, normalized_url, summarize_shared_urls, url_hashes
    from source_loss_audit import compare

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIVE = ROOT / "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
SOURCES = pathlib.Path(__file__).parent / "config" / "sources.json"
OUTPUT = ROOT / "v2" / "reports" / "candidates.json"
DYNAMIC = ROOT / "v2" / "reports" / "github-source-discovery.json"
BACKUPS = ROOT / "YEDEKLER_PLAYLISTESI.m3u8"
MAX_BYTES = 25_000_000
HLS_MANIFEST = re.compile(r"(?m)^[ \t]*#EXT-X-(?:TARGETDURATION|MEDIA-SEQUENCE|STREAM-INF|I-FRAME-STREAM-INF|PART-INF):")


class NoChannelInventory(ValueError):
    """The source returned bytes, but not a usable channel inventory."""


def validate_sources(sources):
    """Reject unsafe, ambiguous or duplicated configured source inventories."""
    from urllib.parse import urlsplit
    if not isinstance(sources, list) or not sources:
        raise ValueError("Source inventory must be a nonempty list")
    ids, urls = set(), set()
    for item in sources:
        if not isinstance(item, dict):
            raise ValueError("Source entry must be an object")
        sid, url = item.get("id"), item.get("url")
        if not isinstance(sid, str) or not sid.strip() or sid in ids:
            raise ValueError("Missing or duplicate source ID")
        if not isinstance(url, str) or url in urls:
            raise ValueError("Missing or duplicate source URL")
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
            raise ValueError("Unsafe source URL")
        if item.get("scope", "candidate") not in TARGET | {"SE", "world", "candidate"}:
            raise ValueError("Invalid source scope")
        if item.get("connector") is not None:
            from v2.package2_connectors import allowed_source, registry
            if item["connector"] not in registry() or not allowed_source(item["connector"], url):
                raise ValueError("Unapproved source connector")
        ids.add(sid)
        urls.add(url)
    return sources


def fetch(url):
    if not url.startswith("https://"):
        raise ValueError("HTTPS source required")
    req = urllib.request.Request(url, headers={"User-Agent": "MADSC55-TV-V2-Discovery/1.0"})
    with urllib.request.urlopen(req, timeout=25) as res:
        data = res.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Source too large")
    return data.decode("utf-8-sig", errors="replace")

def parse_inventory(content):
    # A provider error page, empty list, or HLS manifest is not a catalogue.
    if HLS_MANIFEST.search(content):
        raise NoChannelInventory("HLS playback manifest is not a channel inventory")
    parsed = list(entries(content))
    if not parsed:
        raise NoChannelInventory("No valid EXTINF channel records")
    return content, parsed


def parse_exclusion_inventory(content):
    """Do not silently drop malformed records from an exclusion snapshot."""
    _, parsed = parse_inventory(content)
    lines = [line.strip() for line in content.splitlines()]
    headers = sum(line.startswith("#EXTINF:") for line in lines)
    addresses = sum(bool(line) and not line.startswith("#") for line in lines)
    if headers != len(parsed) or addresses != len(parsed) or any(normalized_url(row["url"]) is None for row in parsed):
        raise ValueError("Incomplete exclusion inventory")
    return parsed


def read_local_inventory(path):
    if not path.is_file():
        raise ValueError("Expected a local source snapshot file")
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Source too large")
    return parse_inventory(data.decode("utf-8-sig", errors="replace"))


def read_source(url, *, retry_rate_limits=True):
    """Retry transient failures only, using the existing provider wait limits."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return parse_inventory(fetch(url))
        except REQUEST_ERRORS as exc:
            reason = exc.reason if isinstance(exc, urllib.error.URLError) else exc
            permanent_dns = isinstance(reason, socket.gaierror) and reason.errno != socket.EAI_AGAIN
            delay = None if permanent_dns or attempt == MAX_ATTEMPTS else retry_delay(exc, attempt)
            if isinstance(exc, urllib.error.HTTPError):
                if not retry_rate_limits and exc.code == 429:
                    delay = None
                exc.close()
            if delay is None:
                raise
            time.sleep(delay)


POLICY_FLAGS = frozenset({"radio", "tvg-radio", "is-radio", "audio-only",
                          "encrypted", "tvg-encrypted", "drm", "drm-protected"})
POLICY_TYPES = frozenset({"type", "tvg-type", "media-type"})
META_ATTRIBUTE = re.compile(r'(?<![^\s"])([a-z][a-z0-9_-]*)="([^"]*)"', re.I)
PLAYBACK_PROPERTY = re.compile(r'^#(?:KODIPROP|EXTVLCOPT):([^=]+)=', re.I)
PROTECTED_PROPERTY = re.compile(r'license|key[-_]system|decryption|drm', re.I)


def explicitly_excluded_header(metadata):
    for match in META_ATTRIBUTE.finditer(metadata):
        key_name, value = match[1].casefold(), match[2]
        if key_name in POLICY_FLAGS and flagged(value):
            return True
        if key_name in POLICY_TYPES and excluded_metadata({"type": value}):
            return True
    return False


def entries(data):
    """Parse adjacent EXTINF/stream pairs in linear time."""
    pending = None
    for raw in data.splitlines():
        line = raw.strip()
        if line.startswith("#EXTINF:"):
            match = re.fullmatch(r'#EXTINF:((?:[^",]|"[^"]*")*),(.*)', line)
            if not match or not match[2].strip():
                pending = None
                continue
            name = match[2].strip()
            def field(label):
                m = re.search(r'(?<![\w-])' + re.escape(label) + r'="([^"]*)"', match[1], re.I)
                return m.group(1).strip() if m else ""
            pending = {"name": name, "tvg_id": field("tvg-id"), "logo": field("tvg-logo"), "group": field("group-title")}
            for k, v in (("country", field("tvg-country")), ("language", field("tvg-language"))):
                if v:
                    pending[k] = v
            attributes = [m[1].casefold() for m in META_ATTRIBUTE.finditer(match[1])]
            if len(attributes) != len(set(attributes)) or explicitly_excluded_header(match[1]):
                pending["policy_excluded"] = True
        elif pending is not None and (directive := PLAYBACK_PROPERTY.match(line)):
            # Only inspect the property name. Never store or report license data.
            if PROTECTED_PROPERTY.search(directive[1]):
                pending["policy_excluded"] = True
            elif directive[1].casefold() == "program" and line.upper().startswith("#EXTVLCOPT:"):
                value = line.partition("=")[2].strip()
                if ("program_number" in pending or not re.fullmatch(r"[0-9]{1,5}", value)
                        or not 1 <= int(value) <= 65535):
                    pending["policy_excluded"] = True
                else:
                    pending["program_number"] = int(value)
        elif line and not line.startswith("#"):
            if pending is not None and valid_stream_url(line):
                yield {**pending, "url": line}
            pending = None

def turkish_candidate(entry, scope):
    """Conservative Turkish candidate gate; not spoken-language proof."""
    origin = (entry.get("country") or "").upper()
    language = entry.get("language")
    if origin == "CY" and not language:
        # A Cyprus catalogue can explicitly identify a Turkish-Cypriot
        # broadcaster even without a spoken-language metadata field.
        # Keep it only as a candidate; an explicit non-Turkish language wins.
        return cy_turkish_metadata(entry)
    if origin or language:
        # Explicit row claims override a source's broad geographical label.
        country = origin or (scope if scope in TARGET else None)
        return target_channel({"country": country, "language": language})
    if scope in TARGET:
        # Geographic candidate inclusion only; never proof of Turkish speech.
        return True
    fields = " ".join((entry.get("group", ""), entry.get("tvg_id", ""), entry.get("name", "")))
    if re.search(r"(?i)(?:^|[^a-z])(?:trt|türk|turk|turkish|türkçe|türkiye|turkiye|turkey|türkiye tv|azerbaijan|azerbaycan|azərbaycan|azerbaijani|azeri|azərbaycan dili)(?:$|[^a-z])", fields):
        return True
    if re.search(r"(?i)(?:^|[. _-])(?:tr)(?:[. _-]|$)", entry.get("tvg_id", "")):
        return True
    # Explicit Turkish/Azerbaijani metadata survives broad world-list filtering.
    # This is only a discovery hint, never evidence of spoken language.
    metadata = " ".join((entry.get("group", ""), entry.get("name", ""), entry.get("tvg_id", "")))
    if re.search(r"(?i)(?:\b(?:tur|aze|az|tr)\b|\[(?:TR|AZ)\]|(?:turkish|azerbaijani|türkçe|azerice))", metadata):
        return True
    return False

def cy_turkish_metadata(entry):
    """Require explicit Turkish language or Turkish-Cypriot identity; no country fallback."""
    from v2.owner_metadata_filter import only_target_languages, TURKISH_LANGUAGES
    language = entry.get("language")
    if language:
        return only_target_languages(language, TURKISH_LANGUAGES)
    fields = " ".join(str(entry.get(k, "")) for k in ("name", "group", "tvg_id"))
    return bool(re.search(r"(?i)\b(?:KKTC|TRNC|Kıbrıs Türk|Kibris Turk|BRTK)\b", fields))


def candidate_language_hint(entry, scope):
    """Report metadata-based language hints, never claim verified audio."""
    fields = " ".join(str(entry.get(k, "")) for k in ("group", "tvg_id", "name"))
    if scope == "AZ" or re.search(r"(?i)(?:azerice|azeri|azerbaijani|azərbaycan|azerbaycan|azerbaijan|(?:^|[. _-])az(?:[. _-]|$))", fields):
        return "az_candidate"
    if scope == "TR" or re.search(r"(?i)(?:türk|turk|turkish|türkiye|turkiye|turkey|trt|(?:^|[. _-])tr(?:[. _-]|$))", fields):
        return "tr_candidate"
    return "unknown"


def key(entry):
    return (entry["tvg_id"].casefold(), entry["name"].casefold())

def excluded_claim(entry):
    return entry.get("policy_excluded") is True or excluded_metadata({**entry, "categories": entry.get("group", "")})


def candidate_pool(source_texts, live_text, scopes, *, blocked=frozenset(), backup_text=None, program_indexes=None, program_proofs=None, claim_filter=None):
    """One read-only pool; conflicting claims never inherit first-source authority."""
    if blocked is None:
        raise ValueError("Missing authenticated exclusion index")
    # Header-only inputs are allowed only for isolated candidate fixtures;
    # production entrypoints additionally require nonempty inventories.
    def inventory_rows(content):
        return [] if content.strip()=="#EXTM3U" else parse_exclusion_inventory(content)
    existing = {normalized_url(e["url"]) for e in inventory_rows(live_text)}
    if backup_text is not None:
        existing.update(normalized_url(e["url"]) for e in inventory_rows(backup_text))
    by_url = defaultdict(list)
    for source, content in source_texts:
        for entry in entries(content):
            url = normalized_url(entry["url"])
            if url is not None:
                by_url[url].append((source, entry))

    candidates, review = [], []
    for url, claims in by_url.items():
        if claim_filter is not None and not all(claim_filter(source, entry) for source, entry in claims):
            continue  # A conflicting excluded scope must not borrow another source claim.
        target = [(source, entry) for source, entry in claims
                  if turkish_candidate(entry, scopes.get(source, "candidate"))
                  and (source != "iptv-org-cy-turkish-filtered" or cy_turkish_metadata(entry))
                  and not excluded_claim(entry)]
        if not target:
            continue
        # Preserve distinct program claims for review even when the shared URL
        # is already present. They are NOT admitted without program proof.
        review.extend({**entry, "source": source} for source, entry in claims)
        if url in existing or any(url_hashes(entry["url"]) & blocked for _, entry in claims):
            continue
        identities = {(label(entry["name"]), label(entry["tvg_id"]), entry.get("program_number"))
                      for source, entry in claims}
        # Every claim must pass the same source-specific gate, including
        # the stricter Turkish-Cypriot filter; no cross-source borrowing.
        if len(identities) != 1 or len(target) != len(claims):
            continue
        source, entry = target[0]
        if entry.get("program_number") is not None:
            continue  # Program claims require separate program-bound proof even on a fresh URL.
        candidates.append({"source": source, "source_ids": list(dict.fromkeys(source for source, _ in target)),
                           **entry})
    if program_proofs is not None:
        if program_indexes is None or backup_text is None:
            raise ValueError("Both authenticated program archives and backup inventory required")
        from v2.mpts_program_evidence import verified_program_candidates, valid_program
        existing_rows=list(entries(live_text))+list(entries(backup_text))
        # Never let ordinary URL candidates bypass explicit program review.
        candidates=[r for r in candidates if not valid_program(r.get("program_number"))]
        claims=[]
        for row in review:
            # Preserve conflicting same-program claims for the program gate to reject.
            if url_hashes(row["url"]) & blocked:
                continue
            claims.append(dict(row,source_ids=[row["source"]]))
        candidates.extend(verified_program_candidates(claims,existing_rows,program_indexes,program_proofs))
    return candidates, review


def public_candidates(pool, live_text, scopes):
    existing_keys = {key(e) for e in entries(live_text) if e["tvg_id"]}
    candidates = []
    for entry in pool:
        scope = scopes.get(entry["source"], "candidate")
        candidates.append({
            **{name: entry[name] for name in ("name", "tvg_id", "group", "source", "source_ids", "logo")},
            "existing_channel_alternative": bool(entry["tvg_id"] and key(entry) in existing_keys),
            "language_hint": candidate_language_hint(entry, scope),
            "language_verified": False,
            "program_number": entry.get("program_number"),
            "url_sha256": hashlib.sha256(entry["url"].encode()).hexdigest(),
            **identity_metadata(entry, scope),
        })
    return candidates


def discover(source_texts, live_text, scopes):
    pool, _ = candidate_pool(source_texts, live_text, scopes)
    return public_candidates(pool, live_text, scopes)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--offline", action="store_true", help="Do not access external sources")
    p.add_argument("--deleted-broken-archive", type=pathlib.Path)
    p.add_argument("--dedup-archive", type=pathlib.Path)
    p.add_argument("--offline-source", action="append", default=[], metavar="ID=PATH",
                   help="Use a saved catalogue in the configured source scope without network access")
    p.add_argument("--offline-report", type=pathlib.Path, help="New output file for local snapshot results")
    p.add_argument("--snapshot-output", action="store_true", help="Write private ephemeral playback snapshot")
    p.add_argument("--limit", type=int, default=0, help="Maximum candidate count; 0 means no limit")
    p.add_argument("--previous-report", type=pathlib.Path, help="Previous discovery JSON for source-loss audit")
    args = p.parse_args()
    if args.limit < 0:
        p.error("--limit must be zero or positive")
    local = {}
    if args.offline_source:
        if not args.offline or args.offline_report is None:
            p.error("--offline-source requires --offline and a new --offline-report")
        for spec in args.offline_source:
            sid, separator, path = spec.partition("=")
            if not sid or not separator or not path or sid in local:
                p.error("Use distinct configured source IDs as ID=PATH")
            local[sid] = pathlib.Path(path)
    elif args.offline_report:
        p.error("--offline-report requires --offline-source")
    if args.offline and args.snapshot_output:
        p.error("--snapshot-output cannot be used with --offline")
    if args.offline and not local and args.previous_report:
        p.error("--previous-report requires source data")
    if args.previous_report:
        output = args.offline_report or OUTPUT
        same_path = args.previous_report.resolve() == output.resolve()
        same_inode = args.previous_report.exists() and output.exists() and args.previous_report.samefile(output)
        if same_path or same_inode:
            p.error("--previous-report must be a separate saved baseline, not the current report")
        # Freeze the comparison baseline before reading any sources.
        previous = json.loads(args.previous_report.read_text(encoding="utf-8"))
    blocked = frozenset()
    if not args.offline:
        from v2.package7_manual_discovery import require_owner_context
        require_owner_context(os.environ,json.loads((ROOT/"v2/tasks/state.json").read_text()))
        if not (args.deleted_broken_archive and args.dedup_archive):
            p.error("Both authenticated exclusion archives are required for online candidates")
        from v2.package_a_transaction import authenticated_blocks
        from v2.secure_archive import _read_regular_bounded
        blocked = authenticated_blocks(_read_regular_bounded(args.deleted_broken_archive,64*1024*1024),
                                       _read_regular_bounded(args.dedup_archive,64*1024*1024),
                                       os.environ.get("V2_ARCHIVE_PASSPHRASE"))
    live = LIVE.read_text(encoding="utf-8-sig")
    backup_text = None
    if not args.offline:
        from v2.secure_archive import _read_regular_bounded
        backup_text = _read_regular_bounded(BACKUPS, MAX_BYTES).decode("utf-8-sig")
        parse_exclusion_inventory(live)
        parse_exclusion_inventory(backup_text)  # Reject incomplete exclusion inputs before network I/O.
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))["sources"]
    if DYNAMIC.exists() and not local:
        try:
            dynamic = json.loads(DYNAMIC.read_text(encoding="utf-8"))
            for item in dynamic.get("sources", [])[:240]:
                url = item.get("url", "")
                if url.startswith("https://") and not any(s["url"] == url for s in sources):
                    sources.append({"id": "github-auto-" + hashlib.sha256(url.encode("utf-8")).hexdigest()[:20], "url": url, "scope": "candidate", "connector": "github-raw"})
        except (OSError, ValueError, TypeError) as exc:
            raise SystemExit('Dynamic discovery inventory unreadable: ' + type(exc).__name__) from exc
    validate_sources(sources)
    if local:
        if not set(local) <= {source["id"] for source in sources}:
            p.error("Unknown offline source ID")
        sources = [source for source in sources if source["id"] in local]
    loaded, errors, source_audit = [], [], []
    connector_cooldowns = {}
    scopes = {source['id']: source.get('scope', 'candidate') for source in sources}
    for source in sources:
        if args.offline and not local:
            continue
        try:
            if local:
                content, parsed = read_local_inventory(local[source["id"]])
            elif source.get("connector"):
                from v2.package2_connectors import read_catalogue
                content, parsed = read_catalogue(source["connector"], source["url"], cooldowns=connector_cooldowns)
            else:
                raise ValueError("Approved source connector required")
            loaded.append((source["id"], content))
            source_audit.append({"source": source["id"], "entries": len(parsed),
                                 "distinct_stream_urls": len({e["url"] for e in parsed}),
                                 "status": "PARSED_NOT_PLAYBACK_VERIFIED"})
        except Exception as exc:
            errors.append({"source": source["id"], "error": type(exc).__name__})
            source_audit.append({"source": source["id"], "status": "FETCH_FAILED",
                                 "error": type(exc).__name__})
    # A private playback snapshot must never be created before source-loss review.
    if args.snapshot_output and args.previous_report:
        audit = compare(previous, {"source_audit": source_audit})
        if audit["findings"]:
            raise SystemExit("Snapshot blocked: source-loss regression requires review")
    if args.snapshot_output and (errors or not loaded):
        raise SystemExit("Snapshot incomplete: no successful full source set; refusing private snapshot output")
    pool, source_claims = candidate_pool(loaded, live, scopes, blocked=blocked, backup_text=backup_text)
    if args.snapshot_output:
        private = ROOT / "v2/reports/private-playback-snapshot.json"
        private.parent.mkdir(parents=True, exist_ok=True)
        private.write_text(json.dumps({"schema": 1, "sources": source_audit, "candidates": pool}, ensure_ascii=False), encoding="utf-8")
        private.chmod(0o600)
        if errors:
            raise SystemExit("Snapshot incomplete: " + str(len(errors)) + " source(s) failed; no playback permitted")
    result = {"schema": 1, "mode": "read-only", "configured_and_discovered_sources": len(sources), "source_count": len(loaded), "errors": errors, "source_audit": source_audit, "candidates": public_candidates(pool, live, scopes)}
    # Preserve shared-URL different-label evidence in a read-only sidecar.
    # Downstream scanners still require a unique URL hash per candidate;
    # do not promote, delete or silently claim separate broadcasts.
    review_entries = [{**item, "source": "MAIN_PLAYLIST"} for item in entries(live)]
    review_entries.extend(source_claims)
    result["shared_url_identity_review"] = summarize_shared_urls(review_entries)
    result["total_unique_candidates"] = len(result["candidates"])
    if args.previous_report:
        result["source_loss_audit"] = compare(previous, result)
        if result["source_loss_audit"]["findings"]:
            print("WARNING: source loss requires review; see source_loss_audit in report")
    result["candidate_limit"] = args.limit
    result["candidates_truncated"] = args.limit > 0 and len(result["candidates"]) > args.limit
    if args.limit > 0:
        result["candidates"] = result["candidates"][:args.limit]
    if local:
        result.update(mode="offline-source-snapshots", channel_search_ran=False,
                      stream_requested=False, production_accepted=False)
        try:
            with args.offline_report.open("x", encoding="utf-8") as handle:
                json.dump(result, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
        except OSError:
            p.error("Cannot create offline report. Use a new path in an existing directory")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8")
    print(f"Sources: {len(loaded)} | Candidates: {len(result['candidates'])} | Errors: {len(errors)}")
    if result.get("source_loss_audit", {}).get("findings"):
        raise SystemExit("Source-loss regression detected; report preserved for review")
    if local and errors:
        raise SystemExit("Offline source snapshots incomplete; report preserved for review")
    if not args.offline and not loaded:
        raise SystemExit("No sources with a usable channel inventory")

if __name__ == "__main__":
    main()
