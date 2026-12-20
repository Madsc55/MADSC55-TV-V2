"""Permanent owner policy: only independently verified clear Turkish/Turkic streams.
No key retrieval or decryption. Unknown encryption status fails admission.
"""
import re
from hashlib import sha256
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

def manifest_status(data):
    if not isinstance(data,bytes) or not data or len(data)>2_000_000:
        return "UNKNOWN"
    try:
        text=data.decode("utf-8-sig")
    except UnicodeError:
        return "UNKNOWN"
    if text.lstrip().startswith("#EXTM3U"):
        for line in text.splitlines():
            if line.strip().upper().startswith(("#EXT-X-KEY:","#EXT-X-SESSION-KEY:")):
                attrs=line.split(":",1)[1]
                methods=re.findall(r'(?:^|,)\s*METHOD\s*=\s*([^,]+)',attrs,re.I)
                if methods!=["NONE"] or "KEYFORMAT" in attrs.upper():
                    return "ENCRYPTED"
        if "#EXT-X-STREAM-INF:" in text or "#EXT-X-MEDIA:" in text:
            return "UNKNOWN"
        return "CLEAR" if "#EXTINF:" in text else "UNKNOWN"
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        return "UNKNOWN"
    try:
        root=ET.fromstring(text)
    except ET.ParseError:
        return "UNKNOWN"
    if root.tag.rsplit("}",1)[-1]!="MPD":
        return "UNKNOWN"
    if any(x.tag.rsplit("}",1)[-1] in ("ContentProtection","pssh","default_KID") or
           any(k.rsplit("}",1)[-1]=="default_KID" for k in x.attrib) for x in root.iter()):
        return "ENCRYPTED"
    return "UNKNOWN" # DASH clear status requires independent media evidence.

def encrypted(row):
    return (any(row.get(k) is True for k in ("encrypted","drm","drm_protected")) or
            row.get("encryption_status") in ("ENCRYPTED","DRM","HLS_ENCRYPTION_DECLARED") or
            row.get("classification") in ("ENCRYPTED_HLS_UNSUPPORTED","DRM_PROTECTED"))

def clear_verified(row):
    return (not encrypted(row) and row.get("encryption_status")=="CLEAR" and
            row.get("encryption_evidence_verified") is True and
            row.get("encryption_url_sha256")==row.get("url_sha256") and
            isinstance(row.get("url_sha256"),str) and
            bool(re.fullmatch(r"[a-f0-9]{64}",row["url_sha256"])))

def reject_encrypted_candidates(rows, ledger, secret):
    """Persist only exact URL hashes in authenticated blacklist; never add a channel record."""
    import json
    from v2.shared_url_identity import url_hashes
    from v2.secure_archive import encrypt,decrypt
    if not ledger or not secret:
        raise ValueError("Authenticated DELETED_BROKEN_ARCHIVE required")
    from v2.package3_common_engine import unique_checkpoint_keys
    doc=json.loads(decrypt(ledger,secret), object_pairs_hook=unique_checkpoint_keys)
    if doc.get("schema")!=1 or not isinstance(doc.get("entries"),dict):
        raise ValueError("Invalid archive")
    blocked=doc.setdefault("stream_policy_blocks",{})
    # The old hash-only ledger cannot be upgraded by guessing URLs. Only
    # a new or already normalized index can certify complete alias coverage.
    if not blocked:
        doc["stream_policy_url_identity_version"] = 1
    for row in rows:
        if not encrypted(row):
            continue
        url=row.get("url")
        if not isinstance(url,str) or urlsplit(url).scheme not in ("http","https"):
            continue
        h=sha256(url.encode()).hexdigest()
        if row.get("url_sha256")!=h:
            raise ValueError("Unbound encryption evidence")
        for identity in url_hashes(url):
            blocked[identity] = "ENCRYPTED_STREAM"
    return encrypt(json.dumps(doc,sort_keys=True).encode(),secret)
