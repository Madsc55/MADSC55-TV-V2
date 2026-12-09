"""Existing-channel repair proposals only; no discovery or publication."""
import re
import unicodedata
from urllib.parse import urlsplit, urlunsplit, quote, urljoin
from v2.shared_url_identity import normalized_url, url_hashes
from v2.playlist_parts_manager import checksum
from v2.clear_stream_policy import clear_verified

def url_proposal(value):
    """Repair only unambiguous syntax; never guess host, token or credentials."""
    if not isinstance(value,str) or len(value)>4096:
        raise ValueError("Invalid address")
    value=value.strip()
    if any(unicodedata.category(c) in {"Cc","Cf","Cs"} for c in value) or "\\" in value:
        raise ValueError("Unsafe address")
    value=re.sub(r"^(https?://)\1",r"\1",value,flags=re.I)
    p=urlsplit(value)
    if p.scheme not in {"http","https"} or not p.hostname or p.username is not None or p.password is not None or p.fragment:
        raise ValueError("Unsafe authority")
    if any(c.isspace() for c in p.netloc) or "%" in p.netloc or not p.netloc.isascii():
        raise ValueError("Ambiguous authority")
    if re.search(r"%(?![0-9a-fA-F]{2})|%0[ad]|%00",p.path+"?"+p.query,re.I):
        raise ValueError("Unsafe escape")
    # Never rewrite signed query values or encoded path separators.
    if any(c.isspace() or not c.isascii() for c in p.query):
        raise ValueError("Ambiguous query")
    result=urlunsplit((p.scheme,p.netloc,quote(p.path,safe="/%:@!$&'()*+,;=-._~"),p.query,""))
    if not normalized_url(result):
        raise ValueError("Invalid proposal")
    return result

def redirect_proposal(source, location, *, blocked, vet):
    """Only vetted same-origin redirects; no downgrade or credential forwarding."""
    if blocked is None:
        raise ValueError("Missing exclusions")
    source=url_proposal(source)
    target=url_proposal(urljoin(source,location))
    a,b=urlsplit(source),urlsplit(target)
    if (a.scheme,a.hostname,a.port)!=(b.scheme,b.hostname,b.port) or url_hashes(target)&blocked:
        raise ValueError("Unapproved redirect")
    vet(target)
    return target

def terminal_classification(statuses):
    """Two consistent observations stop automatic retry, not permanent deletion."""
    if len(statuses)<2:
        return "UNVERIFIED"
    if all(x=="HTTP_401" for x in statuses):
        return "UNAUTHORIZED_STOP"
    if all(x=="HTTP_404" for x in statuses):
        return "NOT_FOUND_STOP"
    if all(x=="DNS_UNVERIFIED" for x in statuses):
        return "DNS_UNRESOLVED_STOP"
    if all(x=="HTTP_403" for x in statuses):
        return "ACCESS_DENIED_STOP"
    return "UNVERIFIED"

def identity_key(value):
    return " ".join(unicodedata.normalize("NFKC",value).casefold().split())

def verify_replacement(old_name, old_id, candidate, evidence, *, blocked, trusted_receipt):
    """Called only by repair preflight; receipt verifier must authenticate source."""
    if blocked is None or not normalized_url(candidate) or url_hashes(candidate)&blocked:
        raise ValueError("Protected replacement")
    if not isinstance(evidence,dict) or not trusted_receipt(evidence):
        raise ValueError("Independent authenticated receipt required")
    if (not old_name or not old_id or evidence.get("origin")!="TR"
            or evidence.get("url_sha256")!=checksum(candidate.encode())
            or identity_key(evidence.get("observed_name",""))!=identity_key(old_name)
            or evidence.get("publisher_channel_id")!=old_id
            or evidence.get("observed_stream_channel_id")!=old_id
            or evidence.get("independent_publisher_verified") is not True
            or evidence.get("decoded_video") is not True or evidence.get("decoded_audio") is not True
            or evidence.get("multiprogram") is not False or not clear_verified(evidence)):
        raise ValueError("Replacement identity not verified")
    return {"identity_verified":True,"publication_authorized":False}
