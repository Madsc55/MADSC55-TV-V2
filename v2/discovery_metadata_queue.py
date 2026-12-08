"""Authenticated, read-only discovery handoff. URLs never enter public reports."""
import hashlib
from itertools import islice
import json
import re
from v2.owner_metadata_filter import valid_stream_url
from v2.shared_url_identity import normalized_url, url_hashes
from v2.secure_archive import encrypt, decrypt, atomic_write, _read_regular_bounded

MAX_QUEUE_BYTES = 64 * 1024 * 1024
MAX_QUEUE_ROWS = 200000
MAX_QUEUE_ZIP_BYTES = 65 * 1024 * 1024
SHA256 = re.compile(r"[a-f0-9]{64}")

def sha(url):
    return hashlib.sha256(url.encode("utf-8")).hexdigest()

def queue_candidates(candidates, playlist_urls, checkpoint, observations, previous=(), archived=()):
    known = set(observations) | set(archived)
    for url in (*playlist_urls, *checkpoint):
        known.update(url_hashes(url))
    pending = {}
    seen = set()
    for row in previous:
        url = row.get("url") if isinstance(row, dict) else None
        if not valid_stream_url(url):
            raise ValueError("Invalid pending record")
        key = normalized_url(url)
        if key is None or row.get("url_sha256") != sha(url) or row.get("status") != "AV_UNVERIFIED":
            raise ValueError("Invalid pending record")
        digest = sha(url)
        if digest in seen:
            raise ValueError("Duplicate queue identity")
        seen.add(digest)
        if not (url_hashes(url) & known):
            if key not in pending or url < pending[key]["url"]:
                pending[key] = row
    for url in sorted(u for u in candidates if valid_stream_url(u)):
        key = normalized_url(url)
        if key is not None and not (url_hashes(url) & known):
            pending.setdefault(key, {"url": url, "url_sha256": sha(url), "status": "AV_UNVERIFIED"})
    return sorted(pending.values(), key=lambda row: row["url_sha256"])

def positive_av(rows):
    """Only three independently timed, fully decoded 60-second AV rounds."""
    result = set()
    for row in rows:
        rounds = row.get("rounds", [])
        key = row.get("url_sha256", "")
        if not isinstance(key,str) or len(key)!=64 or any(c not in "0123456789abcdef" for c in key):
            continue
        if row.get("classification") not in ("AV_60S_VERIFIED","AV_60S_LATE_START_VERIFIED") or len(rounds)!=3:
            continue
        if all(r.get("healthy_60s") is True and any(e.get("full_sample") is True and e.get("video") is True and e.get("audio") is True and not e.get("quality_flags") for e in r.get("evidence",[])) for r in rounds) and all(b["started"]-a["finished"]>=120 for a,b in zip(rounds,rounds[1:])):
            result.add(key)
    return result

def validated_queue(doc):
    if (not isinstance(doc, dict) or type(doc.get("schema")) is not int or doc["schema"] != 1
            or not isinstance(doc.get("pending"), list)):
        raise ValueError("Invalid queue")
    if len(doc["pending"]) > MAX_QUEUE_ROWS:
        raise ValueError("Queue row limit")
    return queue_candidates((), (), {}, {}, doc["pending"])


def decode_queue(cipher, secret):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate queue JSON key")
            result[key] = value
        return result

    return validated_queue(json.loads(decrypt(cipher, secret), object_pairs_hook=unique_keys))


def write_queue(path, rows, secret):
    doc = {"schema": 1, "pending": list(islice(rows, MAX_QUEUE_ROWS + 1))}
    validated_queue(doc)
    payload = json.dumps(doc, sort_keys=True).encode()
    cipher = encrypt(payload, secret)
    if len(cipher) > MAX_QUEUE_BYTES:
        raise ValueError("Queue artifact size limit")
    atomic_write(path, cipher)


def read_queue(path, secret):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Invalid encrypted queue file")
    return decode_queue(_read_regular_bounded(path, MAX_QUEUE_BYTES), secret)


def authenticated_history(bundle, historical_playlist, secret):
    from v2.import_fresh_decisions import verify, read_reports, CHECKPOINT, OBSERVATIONS, RECEIPT
    from v2.scan_checkpoint import read_progress_rows
    receipt = verify(bundle,historical_playlist,secret)
    if json.loads((bundle/RECEIPT).read_bytes()) != receipt:
        raise ValueError("Decision receipt mismatch")
    checkpoint=read_progress_rows(bundle/CHECKPOINT,secret,worldwide=True)
    observations=read_reports(decrypt((bundle/OBSERVATIONS).read_bytes(),secret),historical_playlist)
    return checkpoint, observations

def restore_queue_zip(blob, expected_digest, destination, secret):
    """Authenticate transport and encrypted contents before no-clobber publication."""
    import io
    from zipfile import ZipFile
    if len(blob) > MAX_QUEUE_ZIP_BYTES or hashlib.sha256(blob).hexdigest() != expected_digest:
        raise ValueError("Queue artifact digest mismatch")
    with ZipFile(io.BytesIO(blob)) as archive:
        if archive.namelist()!=["discovery-queue.enc"]:
            raise ValueError("Unexpected queue artifact contents")
        member=archive.getinfo("discovery-queue.enc")
        if member.file_size > MAX_QUEUE_BYTES:
            raise ValueError("Queue artifact size limit")
        with archive.open(member) as stream:
            cipher = stream.read(MAX_QUEUE_BYTES + 1)
        if len(cipher) != member.file_size or len(cipher) > MAX_QUEUE_BYTES:
            raise ValueError("Queue artifact size mismatch")
    rows = decode_queue(cipher, secret)
    atomic_write(destination,cipher)
    return len(rows)

def restore_queue_file(source, expected_digest, destination, secret):
    """Apply the transport size limit before loading a local queue artifact."""
    if not isinstance(expected_digest, str) or not SHA256.fullmatch(expected_digest):
        raise ValueError("Invalid queue artifact digest")
    blob = _read_regular_bounded(source, MAX_QUEUE_ZIP_BYTES)
    return restore_queue_zip(blob, expected_digest, destination, secret)


def select_previous_artifact(runs, current_run, artifacts_for):
    """Use only earlier completed owner main push runs, including partial live failures."""
    for run in sorted(runs,key=lambda r:int(r["id"]),reverse=True):
        if (int(run["id"])>=current_run or run.get("event")!="push"
                or run.get("head_branch")!="main" or run.get("status")!="completed"
                or run.get("actor",{}).get("login")!="Madsc55"):
            continue
        matches=[a for a in artifacts_for(run["id"]) if a.get("name")=="encrypted-discovery-queue"]
        if not matches:
            continue
        if len(matches)!=1:
            raise ValueError("Ambiguous queue artifact")
        item=matches[0]
        digest = item.get("digest")
        if (item.get("expired") or not isinstance(digest, str)
                or not digest.startswith("sha256:") or not SHA256.fullmatch(digest[7:])):
            raise ValueError("Previous queue unavailable; refusing reset")
        return item
    return None

def main():
    import argparse
    import os
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument("archive",type=Path)
    p.add_argument("digest")
    p.add_argument("destination",type=Path)
    a=p.parse_args()
    secret=os.environ.pop("V2_ARCHIVE_PASSPHRASE","")
    count=restore_queue_file(a.archive,a.digest,a.destination,secret)
    print(json.dumps({"restored_pending":count}))

if __name__=="__main__":
    main()
