"""Read-only daily stream-health adapter; no playlist mutation or publishing.

The raw URL is confined to in-process transport. Reports carry only host/hash,
category and sanitized display name. No unchecked URL is given to FFmpeg.
External identity proof and durable history are deliberately separate.
"""
import datetime as dt
import http.client
import json
import re
import socket
import ssl
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

from v2 import stream_health_monitor as policy

MAX_ROOT_BODY = 256_000
MAX_URLS = 3000
MAX_TRIES = 3
WORKERS = 8
PER_HOST = 2
HEADER = re.compile(rb'^#EXTINF:((?:[^",\r\n]|"[^"\r\n]*")*),(.*)$')
FIELD = re.compile(rb'(?<![^\s"])([a-z][a-z0-9_-]*)="([^"]*)"', re.I)
TARGET_ORIGINS = {"TR", "CY-NORTH", "AZ", "TM", "KZ", "UZ", "KG"}
TARGET_LANGUAGES = {"tr", "tur", "turkish", "türkçe", "az", "aze", "tk", "tuk", "kk", "kaz", "uz", "uzb", "ky", "kir"}

def metadata_scope(record):
    # Reuse the repository's existing exclusion policy, including encrypted
    # streams, radio and non-TV attributes. Unknown claims are not identities.
    from v2.owner_metadata_filter import excluded_record
    return not excluded_record(record)

def inventory(raw, *, eligible=metadata_scope):
    """Select existing occurrences only. Keep duplicates, but don't infer IDs."""
    from v2.playlist_parts_manager import split_records
    rows, skipped = [], Counter()
    category_counts = Counter()
    for position, record in enumerate(split_records(raw)[1], 1):
        try:
            lines = record.splitlines()
            header = HEADER.fullmatch(lines[0])
            if not header:
                raise ValueError("Malformed header")
            attrs = {}
            for field in FIELD.finditer(header[1]):
                name = field[1].lower()
                if name in attrs:
                    raise ValueError("Ambiguous attribute")
                attrs[name] = field[2].decode("utf-8")
            group = attrs["group-title".encode()]
            category_counts[group] += 1
            key = policy.category_key(group)
            if key not in policy.ACTIVE | policy.FAVORITES | {policy.QUARANTINE}:
                skipped["OUTSIDE_SCOPE"] += 1
                continue
            group = policy.safe_label(group)
            label = policy.safe_label(header[2].decode("utf-8").strip())
            # Direct URL only; any auxiliary directives or malformed URL are
            # conservatively deferred, never classified as dead.
            if len(lines) != 2 or not eligible(record):
                skipped["PROTECTED_OR_COMPLEX_RECORD"] += 1
                continue
            country = attrs.get(b"tvg-country", attrs.get(b"country", "")).strip().upper()
            language = attrs.get(b"tvg-language", attrs.get(b"language", "")).strip().casefold()
            if (country and country not in TARGET_ORIGINS
                    or language and not set(re.split(r"[,;|\s]+", language)) <= TARGET_LANGUAGES):
                skipped["EXPLICIT_NON_TARGET_METADATA"] += 1
                continue
            url = lines[1].decode("utf-8")
            parsed = urlsplit(url)
            if parsed.fragment:
                skipped["UNSUPPORTED_URL_FRAGMENT"] += 1
                continue  # Preserve MPTS/player selectors; never strip them.
            if (parsed.scheme not in ("http", "https") or not parsed.hostname
                    or parsed.username is not None or parsed.password is not None
                    or len(url) > 4096
                    or any(ord(c) <= 32 or ord(c) == 127 or c == "\\" for c in url)):
                raise ValueError("Unsupported URL")
            host = policy.safe_host(parsed.hostname)
            # Exact URL, not normalized equivalence, is the history key.
            rows.append(dict(position=position, category_position=category_counts[group],
                             record_sha256=policy.digest(record),
                             url_sha256=policy.digest(url.encode()), host=host,
                             channel=label, category=group, alternative_verified=False,
                             _url=url))
        except (ValueError, KeyError, UnicodeError, IndexError):
            skipped["INVALID_OR_UNSAFE_RECORD"] += 1
    return rows, dict(skipped)

def root_http(url, *, vetted, http, https, timeout=6):
    """Direct root only, no redirect, no segment errors promoted to DEAD."""
    scheme, host, port, ip, path = vetted(url)
    connection = (https if scheme == "https" else http)(host, port, ip, timeout)
    try:
        connection.request("GET", path, headers={"Accept-Encoding": "identity",
                            "User-Agent": "MADSC55-TV-V2-HealthReadOnly/1.0"})
        response = connection.getresponse()
        status = policy.classify_http(response.status)
        if status is not None:
            return status
        if response.status != 200:
            return policy.outcome(policy.UNCERTAIN, "incomplete_sample")
        expected = urlsplit(url).path.lower().endswith((".m3u8", ".m3u"))
        if not expected:
            return None  # Decode a bounded local sample separately.
        if response.getheader("Content-Encoding", "identity").lower() != "identity":
            return policy.outcome(policy.UNCERTAIN, "unsupported")
        length = response.getheader("Content-Length")
        if length is not None and (not length.isdecimal() or int(length) > MAX_ROOT_BODY):
            return policy.outcome(policy.UNCERTAIN, "incomplete_sample")
        body = response.read(MAX_ROOT_BODY + 1)
        if len(body) > MAX_ROOT_BODY or (length is not None and len(body) != int(length)):
            return policy.outcome(policy.UNCERTAIN, "incomplete_sample")
        # No explicit length: a read below the limit only proves EOF if the
        # HTTP client closed the response (including a complete chunked body).
        complete = length is not None or response.isclosed()
        decision = policy.classify_manifest(body, manifest_expected=True, complete=complete)
        if decision["status"] == policy.DEAD:
            return decision
        if complete and body.lstrip(b"\xef\xbb\xbf \t\r\n").startswith(b"#EXTM3U") and decision["reason"] == "incomplete_sample":
            return None
        return decision
    finally:
        connection.close()

def production_probe(url, blocked, *, archive_complete, extended=False):
    """Network boundary: only vetted/pinned public IP; no stream URL in logs."""
    # The existing decoder imports the same top-level safe transport module.
    from shared_url_safe_probe import (owner_iptv_scope, vetted_target,
                                       PinnedHTTP, PinnedHTTPS, SafeFetchError)
    from v2.full_playlist_av_decode import decode_url
    try:
        if blocked is None:
            return policy.outcome(policy.UNCERTAIN, "unsupported")
        with owner_iptv_scope(url, blocked, {url}, active_audit=True,
                              diagnostic_current_root=True):
            result = root_http(url, vetted=vetted_target, http=PinnedHTTP, https=PinnedHTTPS,
                               timeout=15 if extended else 6)
            if result is not None:
                return result
            # Root-only checking is allowed in diagnostic mode; without both
            # archive inputs do not follow CDN/manifest media subresources.
            if archive_complete is not True:
                return policy.outcome(policy.UNCERTAIN, "unsupported")
            if extended:
                return bounded_extended_probe(url)
            evidence = decode_url(url, follow_manifest_redirect=True, fetch_timeout=6,
                                  process_timeout=8)
            if (evidence.get("status") == "VIDEO_AND_AUDIO_DECODED"
                    and evidence.get("decoded_video") is True
                    and evidence.get("decoded_audio") is True
                    and type(evidence.get("mpegts_program_count")) is int
                    and 0 <= evidence["mpegts_program_count"] <= 1):
                return policy.outcome(policy.OK, "decoded_av")
            # A decoder status can describe a variant, segment, redirect or
            # decoding failure. It can never create a root DEAD decision.
            return policy.outcome(policy.UNCERTAIN, "incomplete_sample")
    except SafeFetchError as exc:
        kind = "dns" if str(exc) == "DNS_UNVERIFIED" else "unsupported"
        return policy.outcome(policy.UNCERTAIN, kind)
    except socket.gaierror:
        return policy.classify_exception("dns")
    except ssl.SSLError:
        return policy.classify_exception("ssl")
    except TimeoutError:
        return policy.classify_exception("timeout")
    except (ConnectionError, OSError, http.client.HTTPException):
        return policy.classify_exception("connection")
    except Exception:
        return policy.classify_exception("ambiguous")

def bounded_extended_probe(url, *, inspector=None, decoder=None):
    """Existing safe multi-segment collector; no uncertain/partial sample is DEAD."""
    from v2.yedekler_quality_review import inspect, get_quality_decoder
    from shared_url_safe_probe import program_table
    inspector = inspector or inspect
    decoder = decoder or get_quality_decoder()
    if not decoder:
        return policy.outcome(policy.UNCERTAIN, "unsupported")

    def single_program(data, fmt):
        if fmt != "mpegts":
            return {"single_clear_program": False}
        programs = program_table(data)
        return {"single_clear_program": len(programs) == 1
                and bool(programs[0]["video_pids"]) and bool(programs[0]["audio_pids"])}

    rows = inspector(url, decoder, timeout=15, seconds=20, language_probe=single_program)
    if len(rows) == 1:
        row = rows[0]
        if (row.get("video") is True and row.get("audio") is True
                and row.get("full_sample") is True
                and row.get("contiguous_timestamps") is True
                and not row.get("quality_flags")
                and row.get("language_review", {}).get("single_clear_program") is True):
            return policy.outcome(policy.OK, "decoded_av")
    return policy.outcome(policy.UNCERTAIN, "incomplete_sample")


def run_day(read_playlist, *, expected_sha256, today, blocked, archive_complete,
            probe=production_probe, eligible=metadata_scope):
    """No file writer. Re-read canonical input before returning an observation."""
    policy.day(today)
    policy.require_hash(expected_sha256)
    raw = read_playlist()
    if not isinstance(raw, bytes) or policy.digest(raw) != expected_sha256:
        raise ValueError("Playlist input mismatch")
    rows, skipped = inventory(raw, eligible=eligible)
    by_url = {}
    gates = {}
    for row in rows:
        identity = row["url_sha256"]
        if identity in by_url and by_url[identity]["_url"] != row["_url"]:
            raise ValueError("URL hash collision")
        by_url[identity] = row
        gates.setdefault(row["host"], threading.BoundedSemaphore(PER_HOST))
    if not by_url or len(by_url) > MAX_URLS:
        raise ValueError("Empty or oversized health scope")
    if blocked is None:
        raise ValueError("Verified exclusion input required")
    def inspect(pair):
        identity, row = pair
        results = []
        with gates[row["host"]]:
            for _ in range(MAX_TRIES):
                try:
                    value = policy.validate_observation(probe(row["_url"], blocked,
                                                   archive_complete=archive_complete))
                except Exception:
                    value = policy.outcome(policy.UNCERTAIN, "ambiguous")
                results.append(value)
                if value["status"] != policy.DEAD:
                    break
        # A DEAD day requires three same-reason root failures. Mixed
        # outcomes cannot qualify, including OK after two DEAD attempts.
        result = policy.aggregate(results)
        if len(results) != MAX_TRIES and results[0]["status"] == policy.DEAD:
            result = policy.outcome(policy.UNCERTAIN, "inconsistent")
        return identity, {"host":row["host"], "samples":results, "day_result":result}
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        observations = dict(pool.map(inspect, sorted(by_url.items())))
    if policy.digest(read_playlist()) != expected_sha256:
        raise ValueError("Playlist changed during health check")
    report_rows = [{k:v for k,v in row.items() if k != "_url"} for row in rows]
    return {"version":1, "date":today, "playlist_sha256":expected_sha256,
            "archive_complete":archive_complete is True,
            "dry_run":True, "automatic_move_allowed":False, "automatic_merge_allowed":False,
            "scope_records":len(rows), "unique_urls":len(by_url), "skipped":skipped,
            "status_counts":dict(Counter(v["day_result"]["status"] for v in observations.values())),
            "observations":observations, "records":report_rows,
            "candidate_count":0, "candidate_generation":"DURABLE_HISTORY_REQUIRED",
            "warning":"Yurt dışı IP kısıtlaması olabilir; kesin cihaz kabulü gerekir."}

def encode_report(report):
    return json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",",":")).encode("utf-8")
