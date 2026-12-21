#!/usr/bin/env python3
"""Bounded read-only IPTV MPEG-TS sampling with pinned public IP egress.

URLs are untrusted playlist input. No URL or token is written to reports/logs.
FFmpeg is never given a URL. This module does not verify broadcaster identity.
"""
import http.client
from contextlib import contextmanager
from contextvars import ContextVar
from hashlib import sha256
import ipaddress
import socket
import ssl
import zlib
from urllib.parse import urlsplit, urljoin

MAX_MANIFEST = 256_000
ACTIVE_MANIFEST_LIMIT = 1_000_000
_active_audit = ContextVar("active_audit", default=False)
MAX_SAMPLE = 3_000_000
ALLOWED_PORTS = {80, 443, 8000, 8080, 8443}
OWNER_IPTV_PORTS = frozenset({2082, 2086, 8880, 25461})
_owner_scope = ContextVar("owner_iptv_scope", default=None)
_diagnostic_current_root = ContextVar("diagnostic_current_root", default=False)

@contextmanager
def owner_iptv_scope(root, blocked, catalogue_urls, *, active_audit=False, diagnostic_current_root=False):
    """Opt-in only for an already selected target channel; never widen other scans."""
    if blocked is None:
        raise SafeFetchError("EXCLUSIONS_REQUIRED")
    if diagnostic_current_root and not active_audit:
        raise SafeFetchError("RETRY_SCOPE_REQUIRED")
    diagnostic_token = _diagnostic_current_root.set(diagnostic_current_root is True)
    token = _owner_scope.set((root, frozenset(blocked), frozenset(catalogue_urls)))
    active_token = _active_audit.set(active_audit is True)
    try:
        yield
    finally:
        _diagnostic_current_root.reset(diagnostic_token)
        _active_audit.reset(active_token)
        _owner_scope.reset(token)

def _check_owner_target(url, parsed):
    scope = _owner_scope.get()
    if scope is None:
        return
    root, blocked, catalogue_urls = scope
    from v2.shared_url_identity import url_hashes
    if url_hashes(url) & blocked and not (_diagnostic_current_root.get() and url == root):
        raise SafeFetchError("PROTECTED_URL")
    if parsed.hostname != urlsplit(root).hostname and url not in catalogue_urls:
        # Only the existing-channel audit may follow a public TLS CDN origin.
        # Each request still passes the DNS/IP pin, TLS hostname and port checks.
        if not (_active_audit.get() and parsed.scheme=="https" and
                parsed.port in (None,443)):
            raise SafeFetchError("UNVERIFIED_REDIRECT_ORIGIN")

VIDEO_TYPES = {0x01, 0x02, 0x10, 0x1B, 0x24, 0x42, 0xD1}
AUDIO_TYPES = {0x03, 0x04, 0x0F, 0x11, 0x81, 0x87}


class SafeFetchError(Exception):
    """Only a fixed error code may be exposed in reports or console."""


def vetted_target(url, *, prefer_ipv4=False):
    if (not isinstance(url, str) or not 0 < len(url) <= 4096
            or any(ord(c) <= 32 or ord(c) == 127 or c == "\\" for c in url)
            or any(bad in url.lower() for bad in ("%0a", "%0d", "%00"))):
        raise SafeFetchError("INVALID_URL")
    try:
        parsed = urlsplit(url)
        if (parsed.scheme not in ("http", "https") or not parsed.hostname
                or parsed.username is not None or parsed.password is not None
                or parsed.fragment or "%" in parsed.netloc):
            raise SafeFetchError("INVALID_URL")
        port = parsed.port if parsed.port is not None else (443 if parsed.scheme == "https" else 80)
        _check_owner_target(url, parsed)
        if port not in ALLOWED_PORTS and not (_owner_scope.get() is not None and (port in OWNER_IPTV_PORTS or (1024 <= port <= 65535 and any((parsed.hostname, port) == (urlsplit(u).hostname, urlsplit(u).port) for u in (_owner_scope.get()[2] | {_owner_scope.get()[0]}))))):
            raise SafeFetchError("UNSUPPORTED_PORT")
        host = parsed.hostname
        if (host.lower() in ("localhost", "localhost.localdomain")
                or host.lower().endswith((".local", ".localhost", ".internal", ".home.arpa"))):
            raise SafeFetchError("PRIVATE_HOST")
        addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        if not addresses or len(addresses) > 32:
            raise SafeFetchError("DNS_UNVERIFIED")
        ips = {item[4][0] for item in addresses}
        def public_unicast(value):
            addr = ipaddress.ip_address(value)
            if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped:
                addr = addr.ipv4_mapped
            return addr.is_global and not (addr.is_multicast or addr.is_reserved or addr.is_loopback or addr.is_link_local or addr.is_unspecified)
        if not all(public_unicast(ip) for ip in ips):
            raise SafeFetchError("PRIVATE_IP")
        # Return only vetted numeric IPs; never reconnect using the DNS name.
        # A lexical minimum can pick an unreachable IPv6 address on IPv4-only
        # setup runners. Select only after the entire answer set passed policy.
        candidates = [ip for ip in ips if ":" not in ip] if prefer_ipv4 else []
        ip = min(candidates or ips)
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query
        return parsed.scheme, host, port, ip, path
    except SafeFetchError:
        raise
    except (OSError, ValueError, UnicodeError, TypeError, IndexError):
        raise SafeFetchError("DNS_UNVERIFIED") from None


class PinnedHTTP(http.client.HTTPConnection):
    def __init__(self, host, port, ip, timeout):
        super().__init__(host, port, timeout=timeout)
        self.pinned_ip = ip

    def connect(self):
        self.sock = socket.create_connection(
            (self.pinned_ip, self.port), timeout=self.timeout
        )


class PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self, host, port, ip, timeout):
        super().__init__(host, port, timeout=timeout,
                         context=ssl.create_default_context())
        self.pinned_ip = ip

    def connect(self):
        raw = socket.create_connection(
            (self.pinned_ip, self.port), timeout=self.timeout
        )
        try:
            self.sock = self._context.wrap_socket(raw, server_hostname=self.host)
        except Exception:
            raw.close()
            raise


def decode_bounded_manifest(data, encoding, limit):
    """Bound both wire and expanded bytes; reject incomplete/stacked encodings."""
    if encoding not in ("gzip","deflate") or len(data)>limit:
        raise SafeFetchError("ENCODING_BLOCKED")
    modes=(31,) if encoding=="gzip" else (zlib.MAX_WBITS,-zlib.MAX_WBITS)
    for mode in modes:
        try:
            decoder=zlib.decompressobj(mode)
            expanded=decoder.decompress(data,limit+1)
            if len(expanded)>limit or decoder.unconsumed_tail:
                raise SafeFetchError("DECOMPRESSED_LIMIT")
            if not decoder.eof or decoder.unused_data:
                raise SafeFetchError("ENCODING_INCOMPLETE")
            if not expanded.lstrip().startswith(b"#EXTM3U"):
                raise SafeFetchError("COMPRESSED_NON_MANIFEST")
            return expanded
        except zlib.error:
            continue
    raise SafeFetchError("ENCODING_INVALID")


def bounded_get(url, limit=MAX_SAMPLE, timeout=6, *, report_http_status=False, return_final=False, retry_profile=False):
    """Pin each hop; redirects are opt-in only within the owner scope."""
    if retry_profile and not _active_audit.get():
        raise SafeFetchError("RETRY_SCOPE_REQUIRED")
    current = url
    for hop in range(3):
        scheme, host, port, ip, path = vetted_target(current)
        connection = (PinnedHTTPS if scheme == "https" else PinnedHTTP)(
            host, port, ip, timeout
        )
        try:
            headers={"Accept-Encoding": "gzip, deflate" if _active_audit.get() else "identity",
                         "Range": f"bytes=0-{limit - 1}",
                         "User-Agent": ("Mozilla/5.0 (compatible; MADSC55-TV-V2/1.0)" if _owner_scope.get() is not None else "MADSC55-TV-V2-IdentityAudit/1.0")}
            if _diagnostic_current_root.get():
                headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            if retry_profile:
                headers.update({"Accept":"*/*","User-Agent":"VLC/3.0.21 LibVLC/3.0.21","Accept-Encoding":"identity"})
                headers.pop("Range",None)
            connection.request("GET",path,headers=headers)
            response = connection.getresponse()
            if response.status in (301, 302, 303, 307, 308):
                if _owner_scope.get() is None:
                    raise SafeFetchError("REDIRECT_BLOCKED")
                location = response.getheader("Location")
                if not location or hop == 2:
                    raise SafeFetchError("REDIRECT_LIMIT")
                target = urljoin(current, location)
                next_scheme, *_ = vetted_target(target)
                if scheme == "https" and next_scheme != "https":
                    raise SafeFetchError("HTTPS_DOWNGRADE_BLOCKED")
                current = target
                continue
            if response.status not in (200, 206):
                if _diagnostic_current_root.get() and response.status in (403, 404, 410, 451):
                    raise SafeFetchError("HTTP_" + str(response.status))
                if report_http_status and response.status in (404, 410):
                    raise SafeFetchError("HTTP_" + str(response.status))
                if retry_profile and 400 <= response.status <= 599:
                    raise SafeFetchError("HTTP_"+str(response.status))
                raise SafeFetchError("HTTP_UNAVAILABLE")
            encoding=response.getheader("Content-Encoding","identity").strip().lower()
            if encoding!="identity" and (not _active_audit.get() or encoding not in ("gzip","deflate")):
                raise SafeFetchError("ENCODING_BLOCKED")
            data=response.read(limit+1)
            if encoding!="identity":
                data=decode_bounded_manifest(data,encoding,limit)
            elif len(data)>limit:
                data=data[:limit]
            if not data:
                raise SafeFetchError("EMPTY_RESPONSE")
            return (data, current) if return_final else data
        except SafeFetchError:
            raise
        except ConnectionRefusedError:
            raise SafeFetchError("CONNECTION_REFUSED" if _diagnostic_current_root.get() else "FETCH_FAILED") from None
        except (OSError, ValueError, TimeoutError, ssl.SSLError,
                http.client.HTTPException):
            raise SafeFetchError("FETCH_FAILED") from None
        finally:
            connection.close()


    raise SafeFetchError("REDIRECT_LIMIT")

def sample_transport_stream(url, fetch=bounded_get, *, sampling_metadata=None):
    """Resolve at most two HLS manifests; no keys, redirects, or nested schemes."""
    current = url
    for _ in range(3):
        response = fetch(current, MAX_SAMPLE)
        if isinstance(response,tuple) and _active_audit.get():
            chunk,current=response
        else:
            chunk=response
        from v2.clear_stream_policy import manifest_status
        if manifest_status(chunk) == "ENCRYPTED":
            raise SafeFetchError("ENCRYPTED_HLS_UNSUPPORTED")
        if not chunk.lstrip().startswith(b"#EXTM3U"):
            # DASH is not a local MPEG-TS sample. Do not follow MPD BaseURL or
            # templates, and never hand a manifest to a network-enabled decoder.
            if chunk.lstrip().startswith(b"<") or b"<MPD" in chunk[:4096]:
                raise SafeFetchError("XML_OR_DASH_UNSUPPORTED")
            return chunk
        if len(chunk) > (ACTIVE_MANIFEST_LIMIT if _active_audit.get() else MAX_MANIFEST):
            raise SafeFetchError("HLS_MANIFEST_TOO_LARGE")
        text = chunk.decode("utf-8-sig", errors="replace")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        from v2.clear_stream_policy import manifest_status
        if manifest_status(chunk) == "ENCRYPTED":
            raise SafeFetchError("ENCRYPTED_HLS_UNSUPPORTED")
        if any(line.startswith("#EXT-X-MAP:") for line in lines):
            raise SafeFetchError("FMP4_UNSUPPORTED")
        urls = [urljoin(current, line) for line in lines
                if not line.startswith("#")]
        if not urls:
            raise SafeFetchError("HLS_WITHOUT_SEGMENTS")
        if any(line.startswith("#EXT-X-STREAM-INF:") for line in lines):
            if sampling_metadata is not None:
                sampling_metadata["hls_master_sampled"] = True
            current = urls[0]
            continue
        if not any(line.startswith("#EXTINF:") for line in lines):
            raise SafeFetchError("UNKNOWN_HLS_FORMAT")
        # Sample the most recent media segment of a live window.
        segment=fetch(urls[-1], MAX_SAMPLE)
        return segment[0] if isinstance(segment,tuple) and _active_audit.get() else segment
    raise SafeFetchError("HLS_DEPTH_LIMIT")


def ts_sections(data, pids):
    """Reassemble bounded PSI sections across MPEG-TS packets (188 bytes)."""
    offset = next((i for i in range(min(188, len(data)))
                   if i + 376 < len(data)
                   and data[i] == data[i + 188] == data[i + 376] == 0x47),
                  None)
    if offset is None:
        return []
    buffers = {}
    sections = []
    for start in range(offset, len(data) - 187, 188):
        packet = data[start:start + 188]
        if packet[0] != 0x47:
            continue
        pid = ((packet[1] & 0x1F) << 8) | packet[2]
        if pid not in pids or packet[1] & 0x80:
            continue
        adaptation = (packet[3] >> 4) & 0x03
        if not (adaptation & 1):
            continue
        pos = 4
        if adaptation & 2:
            pos += 1 + packet[4]
        if pos >= 188:
            continue
        payload = packet[pos:]
        if packet[1] & 0x40:
            if not payload:
                continue
            pointer = payload[0]
            if pointer + 1 > len(payload):
                continue
            buffers[pid] = bytearray()
            payload = payload[1 + pointer:]
        if pid not in buffers:
            continue
        buffers[pid].extend(payload)
        while len(buffers[pid]) >= 3:
            b = buffers[pid]
            if b[0] == 0xFF:
                break
            total = 3 + (((b[1] & 0x0F) << 8) | b[2])
            if total < 12 or total > 4096:
                buffers[pid] = bytearray()
                break
            if len(b) < total:
                break
            sections.append((pid, bytes(b[:total])))
            buffers[pid] = bytearray(b[total:])
    return sections


def program_table(data):
    """Return real PAT/PMT video/audio PID evidence, not channel-name proof."""
    pat = {}
    for _, section in ts_sections(data, {0}):
        if section[0] != 0x00:
            continue
        for i in range(8, len(section) - 4, 4):
            if i + 4 > len(section) - 4:
                break
            service = (section[i] << 8) | section[i + 1]
            pmt_pid = ((section[i + 2] & 0x1F) << 8) | section[i + 3]
            if service:
                pat[service] = pmt_pid
    if not pat:
        return []
    programs = {}
    for pid, section in ts_sections(data, set(pat.values())):
        if section[0] != 0x02 or len(section) < 16:
            continue
        service = (section[3] << 8) | section[4]
        if pat.get(service) != pid:
            continue
        info_len = ((section[10] & 0x0F) << 8) | section[11]
        i = 12 + info_len
        videos, audios = set(), set()
        end = len(section) - 4
        while i + 5 <= end:
            typ = section[i]
            elem_pid = ((section[i + 1] & 0x1F) << 8) | section[i + 2]
            desc_len = ((section[i + 3] & 0x0F) << 8) | section[i + 4]
            if typ in VIDEO_TYPES:
                videos.add(elem_pid)
            if typ in AUDIO_TYPES:
                audios.add(elem_pid)
            i += 5 + desc_len
        programs[service] = {
            "program_number": service,
            "video_pids": sorted(videos),
            "audio_pids": sorted(audios),
        }
    return sorted(programs.values(), key=lambda x: x["program_number"])


def inspect_url(url, fetch=bounded_get):
    try:
        sample = sample_transport_stream(url, fetch)
        programs = program_table(sample)
        video_programs = [p for p in programs if p["video_pids"]]
        if len(video_programs) > 1 and len({
                tuple(p["video_pids"]) for p in video_programs}) > 1:
            status = "MULTIPLE_VIDEO_SERVICE_PIDS_OBSERVED"
        elif len(video_programs) == 1:
            status = "ONE_VIDEO_SERVICE_OBSERVED"
        elif programs:
            status = "PROGRAMS_WITHOUT_VIDEO_EVIDENCE"
        else:
            status = "NO_MPEGTS_PROGRAM_EVIDENCE"
        return {
            "status": status, "sample_bytes": len(sample),
            "programs": programs,
            "distinct_broadcasters_verified": False,
            "audio_video_decoded_verified": False,
        }
    except SafeFetchError as exc:
        return {
            "status": str(exc), "sample_bytes": 0, "programs": [],
            "distinct_broadcasters_verified": False,
            "audio_video_decoded_verified": False,
        }


def review_selected_media(row,blocked,*,protocol,review_hls,review_dash=None):
    """Dispatch only independently reviewed selected media; never accept it for publication."""
    from v2.block3_turkic_admission import ORIGINS
    from v2.shared_url_identity import url_hashes,normalized_url
    if (blocked is None or not normalized_url(row.get("url")) or url_hashes(row["url"]) & blocked
            or row.get("origin") not in ORIGINS or any(row.get(k) is not True for k in
            ("origin_review_verified","identity_evidence_verified","distribution_rights_verified"))):
        raise ValueError("Unreviewed media")
    if protocol=="dash":
        if review_dash is None:
            from v2.safe_dash_review import review_selected_dash
            review_dash=review_selected_dash
        return review_dash(row,blocked)
    if protocol=="hls":
        return review_hls(row,blocked)
    raise ValueError("Unsupported media protocol")
