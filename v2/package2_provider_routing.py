"""Package 2 reviewed source routing. Metadata only; explicit release required.

No automatic provider search, media request, playlist write or scheduler.
Unknown provider APIs are not guessed; reviewed direct catalogue paths remain usable.
"""
import json
import re
import time
from urllib.parse import urlsplit, urlencode
from urllib.error import HTTPError
from v2.package2_connectors import registry, allowed_source, read_catalogue, approved_catalogue_hints
from v2.private_source_clients import provider_search, api_read, required, QUERIES
from v2.package_a_transaction import authenticated_blocks
from v2.discover import parse_inventory
from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before
from v2.package7_manual_discovery import require_owner_context

SEARCH = {
    "github":"github", "gitlab":"gitlab", "codeberg":"codeberg", "brave-search":"brave",
}
# Known API-compatible implementations only, fixed HTTPS endpoints.
FORGES = {
    "gitea":("https://gitea.com/api/v1/repos/search","GITEA_READ_API_TOKEN"),
    "disroot":("https://git.disroot.org/api/v1/repos/search","DISROOT_READ_API_TOKEN"),
    "forgejo":(None,"FORGEJO_READ_API_TOKEN"),
}
GITLAB = {
    "framagit":("https://framagit.org/api/v4/projects","FRAMAGIT_READ_API_TOKEN"),
    "gitgud":("https://gitgud.io/api/v4/projects","GITGUD_READ_API_TOKEN"),
}
DIRECT_ONLY = frozenset({
    "gist","gitlab-snippets","codefloe","notabug","bitbucket","sourceforge","sourcehut",
    "hugging-face","gitflic","gitverse","launchpad","gitee","internet-archive",
    "github-pages","gitlab-pages","codeberg-pages","cloudflare-pages",
    "pastebin","rentry","dpaste","github-raw","githubusercontent","jsdelivr","statically",
    "google-custom-search","official-broadcasters","other-authorized-tv-directories",
    "iptv-org","free-tv","legal-iptv","sphinxroot-iptv","onureroz-catalogue",
})
INSTANCE = frozenset({"forgejo","searxng","official-broadcasters","other-authorized-tv-directories"})

def approved_instance(provider, env):
    if provider not in INSTANCE:
        raise ValueError("Provider has fixed origin")
    value=required(env,"V2_"+provider.upper().replace("-","_")+"_ORIGIN")
    p=urlsplit(value)
    if (p.scheme!="https" or not p.hostname or p.username is not None or p.password is not None
            or p.port not in (None,443) or p.path not in ("","/") or p.query or p.fragment
            or not re.fullmatch(r"[a-z0-9][a-z0-9.-]*",p.hostname)
            or any(c.isspace() or c=="\\" for c in value)):
        raise ValueError("Invalid reviewed instance origin")
    return "https://"+p.hostname

def capability_plan():
    """Pure inventory: a configured URL does not imply a functioning search API."""
    result={}
    for provider,row in registry().items():
        if row["mode"]=="retired":
            mode="RETIRED"
        elif provider in SEARCH or provider in FORGES or provider in GITLAB or provider in {"youtube","searxng"}:
            mode="SCOPED_API"
        elif provider in DIRECT_ONLY:
            mode="REVIEWED_CATALOGUE_ONLY"
        else:
            raise ValueError("Unclassified provider")
        result[provider]={"item":row["item"],"mode":mode,"instance_required":provider in INSTANCE,
                          "live_verified":False}
    return result

def _json_read(endpoint, params, headers, read):
    raw=read(endpoint+"?"+urlencode(params),headers)
    if not isinstance(raw,bytes) or not 0<len(raw)<=2_000_000:
        raise ValueError("Invalid API response bytes")
    return json.loads(raw)

def _token(env,key):
    token=required(env,key)
    if len(token)>4096:
        raise ValueError("Oversized API token")
    return token

def _rows(rows, predicate):
    if not isinstance(rows,list) or len(rows)>100 or any(not isinstance(row,dict) for row in rows):
        raise ValueError("Invalid result shape")
    return [row for row in rows if predicate(row)]

def search_metadata(provider,query,env,state,*,cooldowns,clock=time.time,read=api_read):
    require_owner_context(env,state)
    if query not in QUERIES:
        raise ValueError("Unapproved target query")
    plan=capability_plan()
    if provider not in plan or plan[provider]["mode"]!="SCOPED_API":
        raise ValueError("No reviewed search API")
    deadline=cooldowns.get(provider,0)
    if type(deadline) is not int or deadline<0:
        raise ValueError("Invalid cooldown")
    if deadline>clock():
        return {"status":"COOLDOWN_ACTIVE","rows":[]}
    try:
        if provider in SEARCH:
            rows=provider_search(SEARCH[provider],query,env,read=read)
        elif provider in FORGES:
            endpoint,key=FORGES[provider]
            endpoint=endpoint or approved_instance(provider,env)+"/api/v1/repos/search"
            doc=_json_read(endpoint,{"q":query,"limit":50},{"Authorization":"token "+_token(env,key)},read)
            if doc.get("ok") is not True:
                raise ValueError("Incomplete forge response")
            rows=_rows(doc["data"],lambda r:r.get("private") is False and r.get("archived") is False)
        elif provider in GITLAB:
            endpoint,key=GITLAB[provider]
            doc=_json_read(endpoint,{"search":query,"visibility":"public","per_page":50},{"PRIVATE-TOKEN":_token(env,key)},read)
            rows=_rows(doc,lambda r:r.get("visibility")=="public" and r.get("archived") is False)
        elif provider=="youtube":
            # Official channel identities only, never extract stream addresses.
            key=_token(env,"YOUTUBE_DATA_API_KEY")
            doc=_json_read("https://www.googleapis.com/youtube/v3/search",
                           {"part":"snippet","type":"channel","q":query,"maxResults":50,"key":key},{},read)
            rows=_rows(doc["items"],lambda r:isinstance(r.get("id"),dict)
                       and r["id"].get("kind")=="youtube#channel"
                       and bool(re.fullmatch(r"UC[A-Za-z0-9_-]{22}",str(r["id"].get("channelId","")))))
        else:
            endpoint=approved_instance(provider,env)+"/search"
            doc=_json_read(endpoint,{"q":query,"format":"json"},{},read)
            rows=_rows(doc["results"],lambda r:isinstance(r.get("url"),str)
                       and urlsplit(r["url"]).scheme=="https")
    except HTTPError as exc:
        details=http_error_details(exc)
        if provider_rate_limited(details):
            cooldowns[provider]=retry_not_before(details,now=int(clock()))
            return {"status":"RATE_LIMITED","rows":[]}
        return {"status":"HTTP_"+str(exc.code),"rows":[]}
    # Metadata from any API is not a trusted catalogue or stream.
    return {"status":"METADATA_PAGE_ONLY","rows":rows,"channel_acceptance":False,
            "publication_allowed":False,"pagination_complete":False}

def configured_candidates(provider,url,scope,raw,backup_raw,*,deleted,dedup,secret,env,state,cooldowns,reader=None):
    """Single reviewed catalogue route, mandatory inputs before any network I/O."""
    require_owner_context(env,state)
    blocked=authenticated_blocks(deleted,dedup,secret)
    if not isinstance(raw,bytes) or not isinstance(backup_raw,bytes):
        raise ValueError("Both playlist inventories required")
    live=raw.decode("utf-8-sig")
    backup=backup_raw.decode("utf-8-sig")
    parse_inventory(live)
    parse_inventory(backup)
    if not allowed_source(provider,url):
        raise ValueError("Approved catalogue required")
    text,_=read_catalogue(provider,url,cooldowns=cooldowns,reader=reader)
    return approved_catalogue_hints(provider,url,text,live,scope,blocked,backup_text=backup)
