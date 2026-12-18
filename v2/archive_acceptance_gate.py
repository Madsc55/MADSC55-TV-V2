#!/usr/bin/env python3
"""Fail closed before network discovery until durable private archive is approved."""
import json
import hashlib
import re
import os
import stat

MAX_EVIDENCE_BYTES = 1024 * 1024

def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("Duplicate archive evidence field")
        fields[key] = value
    return fields

def open_regular(path):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    stream = os.fdopen(os.open(path, flags), "rb")
    if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
        stream.close()
        raise ValueError("Expected a regular file")
    return stream

def check(env=None):
    env = os.environ if env is None else env
    if env.get("V2_ARCHIVE_RESTORE_APPROVED") != "true":
        raise RuntimeError("Durable encrypted archive restore has not been approved")
    path = env.get("V2_ARCHIVE_RESTORE_EVIDENCE", "")
    if not path:
        raise RuntimeError("Missing independent archive restore evidence path")
    try:
        with open_regular(path) as stream:
            data = stream.read(MAX_EVIDENCE_BYTES + 1)
        if not 0 < len(data) <= MAX_EVIDENCE_BYTES:
            raise ValueError("Invalid archive evidence size")
        evidence = json.loads(data.decode("utf-8"), object_pairs_hook=unique_fields)
        if not isinstance(evidence, dict):
            raise ValueError("Expected archive evidence object")
    except (OSError, ValueError) as exc:
        raise RuntimeError("Invalid independent archive restore evidence") from exc
    required = ("encrypted", "durable", "restore_test_passed", "integrity_verified")
    if not all(evidence.get(k) is True for k in required):
        raise RuntimeError("Archive evidence missing required passed checks")
    if not evidence.get("backup_location") or not evidence.get("restore_sha256"):
        raise RuntimeError("Archive evidence lacks backup location or restore checksum")
    digest = evidence["restore_sha256"]
    if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
        raise RuntimeError("Invalid restore SHA256 digest")
    restored = evidence.get("restored_file")
    if not isinstance(restored, str) or not restored:
        raise RuntimeError("No restored archive file provided for independent integrity check")
    try:
        with open_regular(restored) as stream:
            if os.fstat(stream.fileno()).st_size == 0:
                raise ValueError("Restored archive is empty")
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
    except FileNotFoundError:
        raise RuntimeError("Restored archive file not found") from None
    except (OSError, ValueError) as exc:
        raise RuntimeError("Invalid restored archive file") from exc
    if actual != digest:
        raise RuntimeError("Restored archive integrity mismatch")
    return True

if __name__ == "__main__":
    check()
    print("Encrypted durable archive acceptance: PASS")
