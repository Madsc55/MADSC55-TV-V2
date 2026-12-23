#!/usr/bin/env python3
"""Probe actual stream audio/video codecs using ffprobe; HTTP 200 is not proof."""
import argparse
import json
import ipaddress
import socket
import os
import shutil
import subprocess
from urllib.parse import urlsplit
if __package__:
    from .shared_url_safe_probe import sample_transport_stream, bounded_get
else:
    from shared_url_safe_probe import sample_transport_stream, bounded_get

def _public_http_url(url):
    """Reject unsafe initial targets; FFmpeg still needs OS egress isolation.

    This is deliberately NOT a live retry authorization. FFmpeg may follow
    redirects or HLS child manifests, so the outer network sandbox remains
    mandatory even after an initial URL passes.
    """
    if (not isinstance(url, str) or not 0 < len(url) <= 4096 or
            any(ord(c) <= 32 or ord(c) == 127 or c == "\\" for c in url)):
        return False
    try:
        parsed = urlsplit(url)
        if ("%" in parsed.netloc or parsed.scheme not in ("http", "https") or
                not parsed.hostname or parsed.username is not None or
                parsed.password is not None or parsed.fragment or parsed.port == 0):
            return False
        hostname = parsed.hostname
        if (hostname.lower() in ("localhost", "localhost.localdomain") or
                hostname.lower().endswith((".localhost", ".local", ".internal", ".home.arpa"))):
            return False
        try:
            literal = ipaddress.ip_address(hostname)
        except ValueError:
            # Check every answer, not only the first. DNS may still rebind
            # after this preflight: never lift the outer FFmpeg security hold.
            answers = socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
            if not answers or len(answers) > 32:
                return False
            addresses = [ipaddress.ip_address(row[4][0]) for row in answers]
        else:
            addresses = [literal]
        return all(a.is_global and not a.is_multicast and not a.is_reserved
                   and not a.is_unspecified and not a.is_loopback
                   and not a.is_link_local and
                   getattr(a, "ipv4_mapped", None) is None for a in addresses)
    except (ValueError, OSError, UnicodeError, TypeError, IndexError):
        return False


def probe(url, timeout=25, ffprobe='ffprobe'):
    if not isinstance(url, str) or not url.strip():
        return {'status': 'INVALID_URL', 'video': False, 'audio': False}
    if not _public_http_url(url):
        return {'status': 'INVALID_URL', 'video': False, 'audio': False}
    executable = shutil.which(ffprobe)
    if not executable:
        return {'status': 'PROBE_UNAVAILABLE', 'video': False, 'audio': False}
    try:
        sample = sample_transport_stream(url, fetch=lambda target, limit: bounded_get(target, limit, timeout=min(timeout, 10)))
    except Exception:
        return {'status': 'PROBE_FAILED', 'video': False, 'audio': False}
    command = [executable, '-v', 'error', '-protocol_whitelist', 'pipe', '-f', 'mpegts', '-probesize', '1500000',
               '-analyzeduration', '3000000', '-rw_timeout', str(int(timeout * 1000000)),
               '-show_entries', 'stream=codec_type,codec_name,width,height:program=program_id,program_num',
               '-show_programs', '-of', 'json', 'pipe:0']
    try:
        result = subprocess.run(command, input=sample, capture_output=True, timeout=timeout + 5,
                                check=False, env={**os.environ, 'AV_LOG_FORCE_NOCOLOR': '1'})
    except subprocess.TimeoutExpired:
        return {'status': 'TIMEOUT', 'video': False, 'audio': False}
    except OSError:
        return {'status': 'PROBE_FAILED', 'video': False, 'audio': False}
    if result.returncode != 0:
        return {'status': 'PROBE_FAILED', 'video': False, 'audio': False}
    try:
        payload = json.loads(result.stdout)
        if not isinstance(payload, dict):
            return {'status': 'INVALID_PROBE_RESULT', 'video': False, 'audio': False}
        streams = payload.get('streams', [])
    except (ValueError, TypeError):
        return {'status': 'INVALID_PROBE_RESULT', 'video': False, 'audio': False}
    if not isinstance(streams, list) or any(not isinstance(x, dict) for x in streams):
        return {'status': 'INVALID_PROBE_RESULT', 'video': False, 'audio': False}
    video = any(x.get('codec_type') == 'video' and x.get('codec_name') not in (None, 'unknown') for x in streams)
    audio = any(x.get('codec_type') == 'audio' and x.get('codec_name') not in (None, 'unknown') for x in streams)
    # MPEG-TS PAT/PMT program numbers are machine-read evidence of multiple
    # services, not confirmation that each program is independently playable.
    # HLS quality variants must not be mistaken for different broadcasters.
    raw_programs = payload.get('programs', [])
    numbers = set()
    if isinstance(raw_programs, list):
        for program in raw_programs[:256]:
            if not isinstance(program, dict):
                continue
            value = program.get('program_num', program.get('program_id'))
            if type(value) is int and 0 <= value <= 65535:
                numbers.add(value)
            elif isinstance(value, str) and value.isdecimal() and len(value) <= 5:
                number = int(value)
                if number <= 65535:
                    numbers.add(number)
    program_numbers = sorted(numbers)
    # Resolution is measured only from ffprobe video-stream metadata, never from a channel label.
    dimensions = [(s.get('width'), s.get('height')) for s in streams
                  if s.get('codec_type') == 'video' and s.get('codec_name') not in (None, 'unknown')]
    dimensions = [(w, h) for w, h in dimensions
                  if type(w) is int and type(h) is int and 0 < w <= 16384 and 0 < h <= 16384]
    width, height = max(dimensions, key=lambda pair: pair[0] * pair[1]) if dimensions else (None, None)
    # ffprobe discovers declared streams, but does not prove decoded video frames or audible samples.
    return {'streams': streams, 'status': 'AV_STREAMS_PRESENT' if video and audio else ('VIDEO_ONLY' if video else ('AUDIO_ONLY' if audio else 'NO_MEDIA')),
            'evidence_level': 'ffprobe_stream_metadata', 'decoded_av_verified': False,
            'video': video, 'audio': audio, 'width': width, 'height': height,
            'mpegts_program_numbers': program_numbers,
            'mpegts_multiple_programs_detected': len(program_numbers) > 1,
            'mpegts_programs_playback_verified': False,
            'resolution_verified': bool(video and width and height)}


def verify_decoded_av(url, timeout=25, ffmpeg='ffmpeg'):
    """Require at least one actually decoded frame from both video and audio."""
    if not _public_http_url(url):
        return {'decoded_av_verified': False, 'decode_status': 'INVALID_URL'}
    executable = shutil.which(ffmpeg)
    if not executable:
        return {'decoded_av_verified': False, 'decode_status': 'DECODER_UNAVAILABLE'}
    try:
        sample = sample_transport_stream(url, fetch=lambda target, limit: bounded_get(target, limit, timeout=min(timeout, 10)))
    except Exception:
        return {'decoded_av_verified': False, 'decode_status': 'DECODE_FAILED'}
    for selector in ('v:0', 'a:0'):
        command = [executable, '-nostdin', '-hide_banner', '-v', 'error',
                   '-protocol_whitelist', 'pipe', '-f', 'mpegts', '-i', 'pipe:0',
                   '-map', '0:' + selector, '-frames:' + selector[0], '1',
                   '-f', 'framemd5', '-']
        try:
            result = subprocess.run(command, input=sample, capture_output=True,
                                    timeout=timeout + 5, check=False)
        except subprocess.TimeoutExpired:
            return {'decoded_av_verified': False, 'decode_status': 'TIMEOUT'}
        except OSError:
            return {'decoded_av_verified': False, 'decode_status': 'DECODE_FAILED'}
        # framemd5 emits a non-comment CSV line only for an actual decoded frame.
        frames = [line for line in (result.stdout.decode('utf-8', errors='replace') if isinstance(result.stdout, bytes) else result.stdout).splitlines()
                  if line.strip() and not line.lstrip().startswith('#')
                  and len(line.split(',')) == 6
                  and all(part.strip() for part in line.split(','))]
        if result.returncode != 0 or not frames:
            return {'decoded_av_verified': False, 'decode_status': 'NO_DECODED_FRAME'}
    return {'decoded_av_verified': True, 'decode_status': 'DECODED_AV'}


def main():
    from v2.setup_scope_guard import require_setup_release
    require_setup_release("media")
    parser = argparse.ArgumentParser()
    parser.add_argument('url')
    parser.add_argument('--timeout', type=float, default=25)
    args = parser.parse_args()
    if not 1 <= args.timeout <= 120:
        parser.error('timeout must be 1..120 seconds')
    outcome = probe(args.url, args.timeout)
    if outcome['status'] == 'AV_STREAMS_PRESENT':
        outcome.update(verify_decoded_av(args.url, args.timeout))
        if outcome['decoded_av_verified']:
            outcome['status'] = 'AV_VERIFIED'
    print(json.dumps(outcome))
    if outcome['status'] != 'AV_VERIFIED':
        raise SystemExit(2)

if __name__ == '__main__':
    main()
