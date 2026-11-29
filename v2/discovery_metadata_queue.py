"""Authenticated, read-only discovery handoff. URLs never enter public reports."""
import hashlib
import json
from urllib.parse import urlsplit
from v2.secure_archive import encrypt, decrypt, atomic_write

def sha(url):
    return hashlib.sha256(url.encode("utf-8")).hexdigest()

def queue_candidates(candidates, playlist_urls, checkpoint, observations, previous=(), archived=()):
    known = {sha(u) for u in playlist_urls} | {sha(u) for u in checkpoint} | set(observations) | set(archived)
    pending = {}
    for row in previous:
        url = row["url"]
        if row["url_sha256"] != sha(url) or row["status"] != "AV_UNVERIFIED":
            raise ValueError("Invalid pending record")
        if sha(url) not in known:
            pending[sha(url)] = row
    for url in candidates:
        try:
            p = urlsplit(url)
            if p.scheme not in ("http", "https") or not p.hostname or p.username or p.password or any(ord(c)<32 for c in url):
                continue
        except (ValueError, TypeError):
            continue
        key = sha(url)
        if key not in known:
            pending.setdefault(key, {"url":url,"url_sha256":key,"status":"AV_UNVERIFIED"})
    return [pending[k] for k in sorted(pending)]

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

def write_queue(path, rows, secret):
    payload = json.dumps({"schema":1,"pending":rows},sort_keys=True).encode()
    atomic_write(path, encrypt(payload,secret))

def read_queue(path, secret):
    if path.is_symlink() or not path.is_file() or path.stat().st_size>64*1024*1024:
        raise ValueError("Invalid encrypted queue file")
    doc=json.loads(decrypt(path.read_bytes(),secret))
    if doc.get("schema")!=1 or not isinstance(doc.get("pending"),list):
        raise ValueError("Invalid queue")
    rows=doc["pending"]
    if len(rows)>200000:
        raise ValueError("Queue row limit")
    validated=queue_candidates([],[],{}, {},rows)
    if len(validated)!=len(rows):
        raise ValueError("Duplicate queue identity")
    return validated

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
    if len(blob)>65*1024*1024 or hashlib.sha256(blob).hexdigest()!=expected_digest:
        raise ValueError("Queue artifact digest mismatch")
    with ZipFile(io.BytesIO(blob)) as archive:
        if archive.namelist()!=["discovery-queue.enc"]:
            raise ValueError("Unexpected queue artifact contents")
        member=archive.getinfo("discovery-queue.enc")
        if member.file_size>64*1024*1024:
            raise ValueError("Queue artifact size limit")
        cipher=archive.read(member)
    doc=json.loads(decrypt(cipher,secret))
    if doc.get("schema")!=1 or not isinstance(doc.get("pending"),list) or len(doc["pending"])>200000:
        raise ValueError("Invalid queue artifact")
    rows=queue_candidates([],[],{}, {},doc["pending"])
    if len(rows)!=len(doc["pending"]):
        raise ValueError("Duplicate queue identity")
    atomic_write(destination,cipher)
    return len(rows)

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
        if item.get("expired") or not str(item.get("digest","")).startswith("sha256:"):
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
    count=restore_queue_zip(a.archive.read_bytes(),a.digest,a.destination,secret)
    print(json.dumps({"restored_pending":count}))

if __name__=="__main__":
    main()
