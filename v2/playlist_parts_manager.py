#!/usr/bin/env python3
"""Lossless, bounded-size category parts for the one canonical IBO playlist."""
# Re-trigger the approved main-branch playlist parts initialization.
import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYLIST = ROOT / "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
PARTS = ROOT / "v2/playlists/parts"
MANIFEST = PARTS / "manifest.json"
GROUP = re.compile(rb'group-title="([^"]*)"')
MAX_BYTES = 500_000
MAX_MANIFEST_BYTES = 256 * 1024

def split_records(data):
    offsets = [m.start() for m in re.finditer(rb"(?m)^#EXTINF:", data)]
    if not offsets:
        raise ValueError("No EXTINF records")
    return data[:offsets[0]], [data[a:(offsets[i+1] if i+1 < len(offsets) else len(data))]
                                  for i, a in enumerate(offsets)]

def category(record):
    m = GROUP.search(record.splitlines()[0])
    if not m:
        raise ValueError("Missing group-title")
    return m.group(1).decode("utf-8")

def logical(name):
    upper = name.upper()
    if "YEDEKLER" in upper:
        return "YEDEKLER"
    if "ANA ARŞİV" in upper:
        return "ANA ARŞİV"
    return name

def checksum(data):
    return hashlib.sha256(data).hexdigest()

def inventory(records):
    return Counter(logical(category(r)) for r in records)

def write_parts():
    from v2.setup_scope_guard import require_setup_release
    require_setup_release("physical")
    if MANIFEST.exists():
        raise ValueError("Parts already initialized; refusing to overwrite")
    original = PLAYLIST.read_bytes()
    header, records = split_records(original)
    counts = inventory(records)
    if len(records) != 18337 or counts["YEDEKLER"] != 1107 or counts["ANA ARŞİV"] != 15703:
        raise ValueError("Unexpected source inventory; refusing migration")
    # Reorder whole archive without altering any record bytes.
    archive = [r for r in records if logical(category(r)) == "ANA ARŞİV"]
    remaining = [r for r in records if logical(category(r)) != "ANA ARŞİV"]
    insert = max(i for i, r in enumerate(remaining) if logical(category(r)) == "YEDEKLER") + 1
    ordered = remaining[:insert] + archive + remaining[insert:]
    if Counter(ordered) != Counter(records):
        raise ValueError("Record preservation failure")
    PARTS.mkdir(parents=True, exist_ok=True)
    entries = []
    chunks = []
    current = []
    current_size = 0
    current_group = None
    for record in ordered:
        group = logical(category(record))
        if current and (group != current_group or current_size + len(record) > MAX_BYTES):
            chunks.append((current_group, b"".join(current), len(current)))
            current, current_size = [], 0
        if len(record) > MAX_BYTES:
            raise ValueError("Single record exceeds max part size")
        current_group = group
        current.append(record)
        current_size += len(record)
    if current:
        chunks.append((current_group, b"".join(current), len(current)))
    for index, (group, content, count) in enumerate(chunks):
        name = f"{index:04d}.m3u"
        (PARTS / name).write_bytes(content)
        entries.append({"file": name, "group": group, "records": count, "sha256": checksum(content)})
    manifest = {"version": 1, "header_hex": header.hex(), "source_sha256": checksum(original),
                "total_records": len(records), "entries": entries}
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return build()

def _read_part_file(path, limit):
    """Read a bounded regular file without following a final symlink."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise ValueError("Invalid or oversized playlist input")
        data = stream.read(limit + 1)
        if len(data) > limit:
            raise ValueError("Oversized playlist input")
        return data


def verified_parts(parts_dir):
    """Validate and reconstruct canonical parts without writing any files."""
    from v2.setup_scope_guard import _unique
    parts_dir=Path(parts_dir)
    if any(p.is_symlink() for p in (parts_dir,*parts_dir.parents)):
        raise ValueError("Symlinked parts directory")
    manifest = json.loads(_read_part_file(parts_dir / "manifest.json", MAX_MANIFEST_BYTES).decode("utf-8"), object_pairs_hook=_unique)
    if (not isinstance(manifest,dict) or set(manifest)!={"version","header_hex","source_sha256","total_records","entries"}
            or type(manifest["version"]) is not int or manifest["version"]!=1
            or not isinstance(manifest["source_sha256"],str) or not re.fullmatch(r"[a-f0-9]{64}",manifest["source_sha256"])
            or type(manifest["total_records"]) is not int or manifest["total_records"]<=0
            or not isinstance(manifest["header_hex"],str) or not isinstance(manifest["entries"],list)):
        raise ValueError("Invalid manifest schema")
    entries = manifest["entries"]
    for entry in entries:
        if (not isinstance(entry,dict) or set(entry) not in ({"file","group","records","sha256"},{"file","group","groups","records","sha256"})
                or not isinstance(entry["file"],str) or type(entry["records"]) is not int or entry["records"]<=0
                or not isinstance(entry["sha256"],str) or not re.fullmatch(r"[a-f0-9]{64}",entry["sha256"])
                or not isinstance(entry["group"],str) or not entry["group"]):
            raise ValueError("Invalid part manifest entry")
    if [e["file"] for e in entries]!=[f"{i:04d}.m3u" for i in range(len(entries))]:
        raise ValueError("Noncontiguous manifest part ordering")
    if not entries or len(set(e["file"] for e in entries)) != len(entries):
        raise ValueError("Invalid manifest")
    parts = []
    for entry in entries:
        filename = entry["file"]
        if not re.fullmatch(r"[0-9]{4}\.m3u", filename):
            raise ValueError("Unsafe part path")
        data = _read_part_file(parts_dir / filename, MAX_BYTES)
        if checksum(data) != entry["sha256"]:
            raise ValueError("Part checksum mismatch: " + filename)
        _, records = split_records(data) if data.startswith(b"#EXTINF:") else (None, None)
        if records is None or len(records) != entry["records"]:
            raise ValueError("Part record count mismatch: " + filename)
        actual_groups = list(dict.fromkeys(logical(category(r)) for r in records))
        if actual_groups != entry.get("groups", [entry["group"]]) or actual_groups[0] != entry["group"]:
            raise ValueError("Part category mismatch: " + filename)
        parts.append(data)
    if set(p.name for p in parts_dir.glob("*.m3u")) != set(e["file"] for e in entries):
        raise ValueError("Unexpected/missing part files")
    data = bytes.fromhex(manifest["header_hex"]) + b"".join(parts)
    _, records = split_records(data)
    counts = inventory(records)
    if len(records) != manifest["total_records"]:
        raise ValueError("Playlist record count changed")
    if sum(e["records"] for e in entries) != len(records):
        raise ValueError("Parts manifest record conservation failed")
    # Channel operations are owner-authorized and can change category counts.
    # The manifest hashes every part; never assume the initial 1,107/15,703
    # figures remain valid after a reviewed transfer.
    groups = [logical(category(r)) for r in records]
    if "YEDEKLER" not in groups or "ANA ARŞİV" not in groups:
        raise ValueError("Required archive categories missing")
    y = max(i for i, g in enumerate(groups) if g == "YEDEKLER")
    count = counts["ANA ARŞİV"]
    if groups[y+1:y+1+count] != ["ANA ARŞİV"] * count:
        raise ValueError("ANA ARŞİV must follow YEDEKLER")
    if sum(1 for g in groups if g == "ANA ARŞİV") != count:
        raise ValueError("ANA ARŞİV inventory mismatch")
    return data, manifest


def _publish_rebuilt_playlist(path, original, result):
    """Keep a durable, exact local recovery copy before atomic replacement."""
    path = Path(path)
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Symlinked canonical playlist")
    limit = 64 * 1024 * 1024
    if _read_part_file(path, limit) != original:
        raise ValueError("Canonical playlist changed before backup")
    backup = path.with_name("." + path.name + ".before-" + checksum(original) + ".bak")
    if not backup.exists() and not backup.is_symlink():
        # Use the standard library only: the builder does not encrypt data or
        # need the archive crypto runtime to preserve an existing playlist.
        backup_fd, backup_temporary = tempfile.mkstemp(prefix=".canonical-backup-", dir=path.parent)
        try:
            with os.fdopen(backup_fd, "wb") as stream:
                stream.write(original)
                stream.flush()
                os.fsync(stream.fileno())
            try:
                os.link(backup_temporary, backup)  # Atomic no-clobber publication.
            except FileExistsError:
                pass  # A concurrent retry is accepted only if bytes match below.
            directory = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            if os.path.exists(backup_temporary):
                os.unlink(backup_temporary)
    if _read_part_file(backup, limit) != original:
        raise ValueError("Existing recovery backup does not match canonical source")
    fd, temporary = tempfile.mkstemp(prefix=".canonical-build-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), stat.S_IMODE(path.stat().st_mode))
            stream.write(result)
            stream.flush()
            os.fsync(stream.fileno())
        if _read_part_file(Path(temporary), limit) != result:
            raise ValueError("Staged canonical playlist mismatch")
        if _read_part_file(path, limit) != original:
            raise ValueError("Canonical playlist changed before promotion")
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        if _read_part_file(path, limit) != result:
            raise ValueError("Canonical playlist readback mismatch; recovery backup retained")
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def build():
    data, manifest = verified_parts(PARTS)
    original = _read_part_file(PLAYLIST, 64 * 1024 * 1024)
    if original != data:
        from v2.setup_scope_guard import require_setup_release
        require_setup_release("physical")
        # Never turn stale part files into an unreviewed overwrite of MAIN.
        if manifest["source_sha256"] != checksum(original):
            raise ValueError("Parts are not bound to the current canonical source")
        _publish_rebuilt_playlist(PLAYLIST, original, data)
    return data

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["init", "build", "auto", "apply-owner"])
    args = parser.parse_args()
    if args.command == "apply-owner":
        import subprocess
        import sys
        subprocess.run([sys.executable, str(ROOT / "scripts/apply_owner_manifest.py")], cwd=ROOT, check=True)
        verified_parts(PARTS)
    elif args.command == "init" or (args.command == "auto" and not MANIFEST.exists()):
        write_parts()
    else:
        build()
