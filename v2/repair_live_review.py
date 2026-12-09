"""Authenticated existing-stream review; no discovery or publication."""
from functools import partial
from v2.repair_solution_a import url_proposal, terminal_classification, approved_headers
from v2.repair_clear_formats import review_fmp4, review_clear_dash
from v2.repair_retry_probe import retry_probe
from v2.shared_url_identity import url_hashes
from v2.playlist_parts_manager import checksum
from v2.safe_dash_review import fetch_complete

def review_existing(url,blocked,*,evidence,authenticate,probe=retry_probe,read=fetch_complete):
    if blocked is None or not authenticate(evidence) or evidence.get("origin")!="TR" or evidence.get("url_sha256")!=checksum(url.encode()) or evidence.get("multiprogram") is not False:
        raise ValueError("Authenticated existing source required")
    fixed=url_proposal(url)
    if fixed!=url or url_hashes(fixed)&blocked:
        raise ValueError("URL proposal requires separate approval")
    results=[probe(fixed,blocked) for _ in range(2)]
    statuses=[x.get("status") for x in results]
    multi=any(x.get("mpegts_program_count",0)>1 or x.get("status")=="MULTIPROGRAM_REQUIRES_SELECTION" for x in results)
    if multi:
        return dict(classification="PROTECTED_MPTS",multiprogram=True)
    if all(x.get("decoded_video") is True and x.get("decoded_audio") is True and x.get("mpegts_program_count")==1 for x in results):
        return dict(classification="WORKING",multiprogram=False)
    stop=terminal_classification(statuses)
    if stop!="UNVERIFIED":
        return dict(classification=stop,multiprogram=None)
    # Format-specific evidence is advisory: it does not establish program identity.
    if all(x=="FMP4_UNSUPPORTED" for x in statuses):
        media=review_fmp4(read(fixed,256000),fixed,blocked,read=read)
        return dict(classification="FORMAT_REVIEW",multiprogram=None,tracks=media["tracks"])
    if all(x=="XML_OR_DASH_UNSUPPORTED" for x in statuses):
        media=review_clear_dash(fixed,blocked,read=read)
        return dict(classification="FORMAT_REVIEW",multiprogram=None,tracks=media["tracks"])
    return dict(classification="UNVERIFIED",multiprogram=None)
