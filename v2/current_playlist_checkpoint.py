"""Read-only acceptance of the checked-out canonical playlist and physical parts."""
import hashlib
import json
import re
from pathlib import Path
from v2.playlist_parts_manager import split_records, category, logical

ROOT=Path(__file__).resolve().parents[1]
def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify(raw, parts=None):
    parts=Path(parts) if parts is not None else ROOT/"v2/playlists/parts"
    manifest=json.loads((parts/"manifest.json").read_text(encoding="utf-8"))
    entries=manifest["entries"]
    names=[e["file"] for e in entries]
    if not names or len(set(names))!=len(names) or set(names)!={p.name for p in parts.glob("*.m3u")}:
        raise ValueError("Parts inventory mismatch")
    chunks=[]
    for e in entries:
        name=e["file"]
        if not re.fullmatch(r"[0-9]{4}\.m3u",name):
            raise ValueError("Invalid part name")
        path=parts/name
        if path.is_symlink() or not path.is_file() or path.stat().st_size>500000:
            raise ValueError("Invalid part file")
        data=path.read_bytes()
        header,records=split_records(data)
        labels = list(dict.fromkeys(logical(category(record)) for record in records))
        if (header or sha(data) != e["sha256"] or len(records) != e["records"]
                or labels != e.get("groups", [e["group"]]) or labels[0] != e["group"]):
            raise ValueError("Part integrity mismatch")
        chunks.append(data)
    rebuilt=bytes.fromhex(manifest["header_hex"])+b"".join(chunks)
    if rebuilt!=raw or len(split_records(raw)[1])!=manifest["total_records"]:
        raise ValueError("Canonical playlist and parts differ")
    digest = sha(raw)
    if "source_sha256" in manifest and manifest["source_sha256"] != digest:
        raise ValueError("Manifest source digest mismatch")
    return digest
