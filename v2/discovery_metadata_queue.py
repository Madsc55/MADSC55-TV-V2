"""Authenticated, read-only discovery handoff. URLs never enter public reports."""
import hashlib
import json
from urllib.parse import urlsplit
from v2.secure_archive import encrypt, decrypt, atomic_write

def sha(url):
    return hashlib.sha256(url.encode("utf-8")).hexdigest()

def queue_candidates(candidates, playlist_urls, checkpoint, observations, previous=()):
    known = {sha(u) for u in playlist_urls} | {sha(u) for u in checkpoint} | set(observations)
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
    doc=json.loads(decrypt(path.read_bytes(),secret))
    if doc.get("schema")!=1 or not isinstance(doc.get("pending"),list):
        raise ValueError("Invalid queue")
    return doc["pending"]

def authenticated_history(bundle, historical_playlist, secret):
    from v2.import_fresh_decisions import verify, read_reports, CHECKPOINT, OBSERVATIONS, RECEIPT
    from v2.scan_checkpoint import read_progress_rows
    receipt = verify(bundle,historical_playlist,secret)
    if json.loads((bundle/RECEIPT).read_bytes()) != receipt:
        raise ValueError("Decision receipt mismatch")
    checkpoint=read_progress_rows(bundle/CHECKPOINT,secret,worldwide=True)
    observations=read_reports(decrypt((bundle/OBSERVATIONS).read_bytes(),secret),historical_playlist)
    return checkpoint, observations
