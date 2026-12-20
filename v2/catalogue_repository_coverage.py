"""Four named catalogue families; transport is not repository provenance."""
from urllib.parse import urlsplit
from v2.source_metadata_adapters import CATALOGUE_REPOSITORIES


def catalogue_family(row):
    """Use only exact reviewed repository/path ownership, never suggest new URLs."""
    url=row.get("url")
    if not isinstance(url,str):
        return None
    try:
        p=urlsplit(url)
        if p.scheme!="https" or p.username is not None or p.password is not None or p.port not in (None,443) or p.query or p.fragment:
            return None
    except ValueError:
        return None
    if url=="https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8" and row.get("connector")=="github-raw":
        return "free-tv"
    if row.get("connector")=="iptv-org" and p.netloc=="iptv-org.github.io" and p.path.startswith("/iptv/") and p.path.endswith(".m3u"):
        return "iptv-org"
    if row.get("connector")=="github-raw" and p.netloc=="raw.githubusercontent.com" and p.path in ("/iptv-org/iptv/master/streams/tr.m3u","/iptv-org/iptv/master/streams/az.m3u"):
        return "iptv-org"
    # Third-party forks, passive aliases, Legal-IPTV and blocked SphinxRoot do not inherit catalogue acceptance.
    return None


def named_catalogue_coverage(sources, statuses, repository_statuses=None):
    """Retain missing families; never interpret a repository identity as a playable catalogue."""
    if not isinstance(statuses,dict):
        raise ValueError("Catalogue observation map required")
    result={family:{"repository":repo,"catalogue_ids":[],"catalogue_statuses":{},
                    "repository_status":(repository_statuses or {}).get(family,"NOT_CHECKED"),
                    "full_integration_accepted":False,"publication_allowed":False}
            for family,repo in CATALOGUE_REPOSITORIES.items()}
    seen=set()
    for row in sources:
        sid=row["id"]
        if sid in seen:
            raise ValueError("Duplicate source identity")
        seen.add(sid)
        family=catalogue_family(row)
        if family:
            result[family]["catalogue_ids"].append(sid)
            result[family]["catalogue_statuses"][sid]=statuses.get(sid,"NOT_CHECKED")
    for row in result.values():
        observed=row["catalogue_statuses"]
        row["catalogue_document_observed"]=bool(observed) and all(
            v in {"PARSED_NOT_PLAYBACK_VERIFIED","CATALOGUE_DOCUMENT_OBSERVED"} for v in observed.values())
        row["approved_catalogue_pending"]=not bool(observed)
        row["distribution_rights_verified"]=False
        row["content_freshness_verified"]=False
    return result
