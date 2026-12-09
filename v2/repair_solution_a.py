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

def approved_headers(root, publisher_origin, *, verified, user_agent="MADSC55-TV-V2/1.0"):
    """Use only publisher-authorized same-origin metadata, never spoof access."""
    a,b=urlsplit(root),urlsplit(publisher_origin)
    if verified is not True or a.scheme!="https" or (a.scheme,a.hostname,a.port)!=(b.scheme,b.hostname,b.port) or b.username or b.password or b.query or b.fragment or b.path not in ("","/"):
        raise ValueError("Verified same-origin publisher required")
    if user_agent not in {"MADSC55-TV-V2/1.0","VLC/3.0.21 LibVLC/3.0.21"}:
        raise ValueError("Unsupported user agent")
    origin=urlunsplit((b.scheme,b.netloc,"","",""))
    return {"Referer":origin+"/","Origin":origin,"User-Agent":user_agent}

def prepare_replacement(raw,state,env,position,candidate,evidence,*,blocked,trusted_receipt):
    """No mutation: exact existing occurrence and all ordinary repair holds."""
    from v2.active_target_tv_audit import ACTIVE,BACKUP,require_manual
    from v2.playlist_parts_manager import split_records,category
    from v2.channel_command_engine import key,record_url
    from v2.discover import entries,excluded_claim
    from v2.owner_metadata_filter import excluded_record
    from v2.mpts_program_evidence import record_program
    require_manual(env,state)
    plan=state["owner_system_first_plan_20261208"]
    if env.get("GITHUB_EVENT_NAME")!="workflow_dispatch" or plan.get("repair_publication_enabled") is not False or plan.get("existing_turkish_repair_enabled") is not True:
        raise ValueError("Repair hold")
    records=split_records(raw)[1]
    if type(position) is not int or not 1<=position<=len(records):
        raise ValueError("Invalid position")
    record=records[position-1]
    if key(category(record)) not in ACTIVE|{BACKUP} or excluded_record(record) or record_program(record) is not None:
        raise ValueError("Protected record")
    rows=list(entries(record.decode()))
    if len(rows)!=1 or excluded_claim(rows[0]) or rows[0].get("country","TR").upper()!="TR":
        raise ValueError("Invalid existing identity")
    old=record_url(record)
    if blocked is None or url_hashes(old)&blocked or sum(normalized_url(record_url(x))==normalized_url(old) for x in records)!=1:
        raise ValueError("Shared or protected existing URL")
    if any(normalized_url(record_url(x))==normalized_url(candidate) for x in records):
        raise ValueError("Existing shared replacement URL")
    if evidence.get("playlist_sha256")!=checksum(raw) or evidence.get("record_sha256")!=checksum(record):
        raise ValueError("Stale receipt")
    return verify_replacement(rows[0]["name"],rows[0]["tvg_id"],candidate,evidence,blocked=blocked,trusted_receipt=trusted_receipt)
