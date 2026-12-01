"""Fail-closed media ingress: validate each URL and decode only local bytes."""
from urllib.parse import urljoin,urlsplit
from v2.shared_url_safe_probe import vetted_target,bounded_get
import subprocess

def checked_fetch(url,limit=256000,timeout=6):
    vetted_target(url)
    return bounded_get(url,limit=limit,timeout=timeout)

def child_url(parent,reference):
    if not isinstance(reference,str) or not reference.strip() or any(ord(c)<32 for c in reference):
        raise ValueError("Invalid media reference")
    target=urljoin(parent,reference)
    if urlsplit(target).scheme not in ("https","http"):
        raise ValueError("Unsupported media scheme")
    vetted_target(target)
    return target

def decode_bytes(data,format,executable="/usr/bin/ffmpeg",runner=subprocess.run):
    if format not in ("mpegts","mp4","matroska") or not isinstance(data,bytes) or not 0<len(data)<=3000000:
        raise ValueError("Untrusted media input")
    if executable!="/usr/bin/ffmpeg":
        raise ValueError("Unapproved decoder")
    return runner([executable,"-nostdin","-v","error","-protocol_whitelist","pipe","-f",format,"-i","pipe:0","-t","10","-f","null","-"],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20,check=False)

def fetch_children(parent,references,fetch=checked_fetch):
    if len(references)>32:
        raise ValueError("Reference limit")
    targets=[child_url(parent,r) for r in references]
    return [fetch(u) for u in targets]
