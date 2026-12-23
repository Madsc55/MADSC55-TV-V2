"""Package 2 reviewed source routing. Metadata only; explicit release required.

No automatic provider search, media request, playlist write or scheduler.
Unknown provider APIs are not guessed; reviewed direct catalogue paths remain usable.
"""
import json
import http.client
from v2.shared_url_safe_probe import SafeFetchError
import re
import time
from urllib.parse import urlsplit, urlencode, quote, parse_qsl
from urllib.error import HTTPError
from v2.package2_connectors import registry, allowed_source, read_catalogue, approved_catalogue_hints
from v2.private_source_clients import provider_search, api_read, required, QUERIES, decode_metadata_json
from v2.discover import parse_inventory, parse_exclusion_inventory
from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before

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
    "official-broadcasters","other-authorized-tv-directories",
    "iptv-org","free-tv","legal-iptv","sphinxroot-iptv","onureroz-catalogue",
})
INSTANCE = frozenset({"forgejo","searxng","official-broadcasters","other-authorized-tv-directories"})

def reviewed_default_instance(provider):
    from pathlib import Path
    fixed = {"forgejo": "https://code.forgejo.org", "searxng": "https://search.rhscz.eu"}
    if provider not in fixed:
        return None
    rows=json.loads((Path(__file__).parent/"config/catalogue_access_inventory.json").read_text())["providers"]
    row=next(r for r in rows if r["provider"]==provider)
    origin=row.get("reviewed_default_origin")
    if origin!=fixed[provider] or not any(c.get("origin")==origin for c in row.get("reviewed_instance_candidates", [])):
        raise ValueError("Unregistered reviewed default instance")
    return origin

def provider_cooldown_family(provider, env):
    from v2.source_setup_contracts import api_family
    family=api_family(provider)
    if provider in {"codeberg", "forgejo"} and approved_instance("forgejo",env)=="https://codeberg.org":
        return tuple(set(api_family("codeberg")) | {"forgejo"})
    return family

def approved_instance(provider, env):
    if provider not in INSTANCE:
        raise ValueError("Provider has fixed origin")
    value=env.get("V2_"+provider.upper().replace("-","_")+"_ORIGIN") or reviewed_default_instance(provider)
    if not value:
        raise ValueError("Reviewed instance required")
    p=urlsplit(value)
    if (p.scheme!="https" or not p.hostname or p.username is not None or p.password is not None
            or p.port not in (None,443) or p.path not in ("","/") or p.query or p.fragment
            or not re.fullmatch(r"[a-z0-9][a-z0-9.-]*",p.hostname)
            or any(c.isspace() or c=="\\" for c in value)):
        raise ValueError("Invalid reviewed instance origin")
    return "https://"+p.hostname

# Credential policy describes the implemented route, not a claim about provider pricing.
REQUIRED_KEYS = {
    "github": ("GITHUB_READ_API_TOKEN",),
    "gitlab": ("GITLAB_READ_API_TOKEN",),
    "gitlab-snippets": ("GITLAB_READ_API_TOKEN",),
    "codeberg": ("CODEBERG_READ_API_TOKEN",),
    "brave-search": ("BRAVE_SEARCH_API_KEY",),
    "youtube": ("YOUTUBE_DATA_API_KEY",),
    "gitee": ("GITEE_READ_API_TOKEN",),
    **{p:(key,) for p,(_,key) in {**FORGES,**GITLAB}.items() if p!="forgejo"},
}

def capability_plan():
    """Pure inventory: a configured URL does not imply a functioning search API."""
    result={}
    for provider,row in registry().items():
        if row["mode"]=="retired":
            mode="RETIRED"
        elif provider in SEARCH or provider in FORGES or provider in GITLAB or provider in {"youtube","searxng","google-custom-search"}:
            mode="SCOPED_API"
        elif provider in {"gitee","hugging-face","internet-archive"}:
            mode="PAGINATED_METADATA"
        elif provider in {"gist","gitlab-snippets"}:
            mode="REVIEWED_SNIPPET"
        elif provider in DIRECT_ONLY:
            mode="REVIEWED_CATALOGUE_ONLY"
        else:
            raise ValueError("Unclassified provider")
        keys=REQUIRED_KEYS.get(provider,())
        access=("RETIRED" if mode=="RETIRED" else "PRIVATE_CONFIGURATION_REQUIRED" if keys
                else "REVIEWED_PUBLIC_INSTANCE_CONFIGURED" if reviewed_default_instance(provider) else "REVIEWED_INSTANCE_REQUIRED" if provider in INSTANCE
                else "APPROVED_CATALOGUE_REQUIRED" if mode=="REVIEWED_CATALOGUE_ONLY"
                else "PUBLIC_METADATA")
        result[provider]={"item":row["item"],"mode":mode,"instance_required":provider in INSTANCE and not reviewed_default_instance(provider),
                          "live_verified":False,"access":access,"required_keys":keys,
                          "acceptance_status":"İPTAL" if mode=="RETIRED" else "API Anahtarı / Canlı Kabul Bekliyor" if keys else "Canlı Kabul Bekliyor"}
    return result

def _json_read(endpoint, params, headers, read):
    raw=read(endpoint+"?"+urlencode(params),headers)
    if not isinstance(raw,bytes) or not 0<len(raw)<=2_000_000:
        raise ValueError("Invalid API response bytes")
    return decode_metadata_json(raw)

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
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(env,state)
    if query not in QUERIES:
        raise ValueError("Unapproved target query")
    plan=capability_plan()
    if provider not in plan or plan[provider]["mode"]!="SCOPED_API":
        raise ValueError("No reviewed search API")
    deadline=max(cooldowns.get(k,0) for k in provider_cooldown_family(provider,env))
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
            headers={} if provider=="forgejo" and not env.get(key) else {"Authorization":"token "+_token(env,key)}
            doc=_json_read(endpoint,{"q":query,"limit":50},headers,read)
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
                           {"part":"snippet","type":"channel","q":query,"maxResults":50},{"X-Goog-Api-Key":key},read)
            rows=_rows(doc["items"],lambda r:isinstance(r.get("id"),dict)
                       and r["id"].get("kind")=="youtube#channel"
                       and bool(re.fullmatch(r"UC[A-Za-z0-9_-]{22}",str(r["id"].get("channelId","")))))
        elif provider=="google-custom-search":
            engine=required(env,"GOOGLE_CUSTOM_SEARCH_ENGINE_ID")
            if not re.fullmatch(r"[A-Za-z0-9:_-]{1,128}",engine):
                raise ValueError("Invalid reviewed search engine")
            doc=_json_read("https://customsearch.googleapis.com/customsearch/v1",{"q":query,"cx":engine,"num":10},{"X-Goog-Api-Key":_token(env,"GOOGLE_CUSTOM_SEARCH_API_KEY")},read)
            if not isinstance(doc,dict) or "error" in doc or "errors" in doc:
                raise ValueError("Invalid search envelope")
            rows=_rows(doc.get("items",[]),lambda r:isinstance(r.get("link"),str) and urlsplit(r["link"]).scheme=="https" and urlsplit(r["link"]).hostname is not None and urlsplit(r["link"]).username is None and urlsplit(r["link"]).password is None)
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
        until=service_retry_not_before(details,now=clock())
        if until:
            cooldowns[provider]=until
        return {"status":"HTTP_"+str(exc.code),"rows":[]}
    except (OSError, http.client.HTTPException, SafeFetchError):
        return {"status":"TRANSPORT_INCOMPLETE","rows":[],"publication_allowed":False,"pagination_complete":False}
    # Metadata from any API is not a trusted catalogue or stream.
    return {"status":"METADATA_PAGE_ONLY","rows":rows,"channel_acceptance":False,
            "publication_allowed":False,"pagination_complete":False}

def configured_candidates(provider,url,scope,raw,backup_raw,*,deleted,dedup,secret,env,state,cooldowns,reader=None,decisions=None):
    """Single reviewed catalogue route, mandatory inputs before any network I/O."""
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(env,state)
    from v2.package_a_transaction import authenticated_blocks
    blocked=authenticated_blocks(deleted,dedup,secret)
    if not isinstance(decisions,dict) or any(not isinstance(k,str) or not re.fullmatch(r"[a-f0-9]{64}",k) or v!="REJECT" for k,v in decisions.items()):
        raise ValueError("Permanent decision index required")
    blocked=blocked | set(decisions)
    if not isinstance(raw,bytes) or not isinstance(backup_raw,bytes):
        raise ValueError("Both playlist inventories required")
    live=raw.decode("utf-8-sig")
    backup=backup_raw.decode("utf-8-sig")
    parse_exclusion_inventory(live)
    parse_exclusion_inventory(backup)
    if not allowed_source(provider,url):
        raise ValueError("Approved catalogue required")
    text,_=read_catalogue(provider,url,cooldowns=cooldowns,reader=reader)
    return approved_catalogue_hints(provider,url,text,live,scope,blocked,backup_text=backup)


# Fixed provider endpoints; never follow a provider-supplied next URL.
MAX_PAGES=10
PAGE_SIZE=50
EXTRA_APIS={
    "gitee":("https://gitee.com/api/v5/search/repositories","GITEE_READ_API_TOKEN","access_token"),
    "hugging-face":("https://huggingface.co/api/datasets","HUGGING_FACE_READ_API_TOKEN","bearer"),
    "internet-archive":("https://archive.org/advancedsearch.php",None,None),
    "gist":("https://api.github.com/gists/public","GITHUB_READ_API_TOKEN","bearer"),
}
PAGINATED_PROVIDERS = frozenset({"github","gitlab","codeberg","youtube","brave-search",*FORGES,*GITLAB,"gitee","hugging-face","internet-archive"})

def _huggingface_next(link, endpoint, params):
    """Accept only a scoped HTTPS cursor on the original dataset endpoint."""
    if link is None:
        return None
    if not isinstance(link, str) or not link or len(link) > 16384:
        raise ValueError("Invalid Hugging Face Link")
    # The Hub emits one or more RFC 8288 link values.
    targets = []
    for value in re.split(r",\s*(?=<)", link):
        match = re.fullmatch(r'\s*<([^<>]+)>\s*;\s*rel\s*=\s*(?:"([^"]+)"|([a-zA-Z]+))\s*', value)
        if not match:
            raise ValueError("Invalid Hugging Face Link")
        if "next" in (match[2] or match[3]).split():
            targets.append(match[1])
    if not targets:
        return None
    if len(targets) != 1:
        raise ValueError("Ambiguous Hugging Face cursor")
    target = targets[0]
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 or c == "\\" for c in target):
        raise ValueError("Invalid Hugging Face cursor URL")
    parsed = urlsplit(target)
    original = urlsplit(endpoint)
    if (parsed.scheme, parsed.netloc, parsed.path) != (original.scheme, original.netloc, original.path) or parsed.fragment:
        raise ValueError("Unapproved Hugging Face cursor origin")
    pairs = parse_qsl(parsed.query, keep_blank_values=True, strict_parsing=True, max_num_fields=4)
    values = dict(pairs)
    expected = {key: str(value) for key, value in params.items()}
    if (len(pairs) != len(values) or set(values) != set(expected) | {"cursor"}
            or any(values[key] != value for key, value in expected.items())
            or not values["cursor"] or len(values["cursor"]) > 8192):
        raise ValueError("Unapproved Hugging Face cursor scope")
    return target, values["cursor"]


def paginated_metadata(provider,query,env,state,*,cooldowns,max_pages=MAX_PAGES,clock=time.time,read=api_read):
    """Bounded, scoped metadata pages; partial results never certify coverage."""
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(env,state)
    if query not in QUERIES or type(max_pages) is not int or not 1<=max_pages<=MAX_PAGES:
        raise ValueError("Invalid query or page budget")
    if provider not in PAGINATED_PROVIDERS:
        raise ValueError("No reviewed pagination contract")
    until=max(cooldowns.get(k,0) for k in provider_cooldown_family(provider,env))
    if type(until) is not int or until<0:
        raise ValueError("Invalid cooldown")
    if until>clock():
        return {"status":"COOLDOWN_ACTIVE","rows":[],"pagination_complete":False}
    headers={}
    params={}
    kind=provider
    if provider=="github":
        endpoint="https://api.github.com/search/repositories"
        headers["Authorization"]="Bearer "+_token(env,"GITHUB_READ_API_TOKEN")
        params={"q":query,"per_page":PAGE_SIZE}
    elif provider in {"gitlab",*GITLAB}:
        endpoint,key=GITLAB.get(provider,("https://gitlab.com/api/v4/projects","GITLAB_READ_API_TOKEN"))
        headers["PRIVATE-TOKEN"]=_token(env,key)
        params={"search":query,"visibility":"public","per_page":PAGE_SIZE}
        kind="gitlab"
    elif provider in {"codeberg",*FORGES}:
        endpoint,key=FORGES.get(provider,("https://codeberg.org/api/v1/repos/search","CODEBERG_READ_API_TOKEN"))
        endpoint=endpoint or approved_instance(provider,env)+"/api/v1/repos/search"
        if provider!="forgejo" or env.get(key):
            headers["Authorization"]="token "+_token(env,key)
        params={"q":query,"limit":PAGE_SIZE}
        kind="forge"
    elif provider=="youtube":
        endpoint="https://www.googleapis.com/youtube/v3/search"
        # API key in header, never URL or error receipts.
        headers["X-Goog-Api-Key"]=_token(env,"YOUTUBE_DATA_API_KEY")
        params={"part":"snippet","type":"channel","q":query,"maxResults":PAGE_SIZE}
    elif provider=="google-custom-search":
        endpoint="https://customsearch.googleapis.com/customsearch/v1"
        engine=required(env,"GOOGLE_CUSTOM_SEARCH_ENGINE_ID")
        if not re.fullmatch(r"[A-Za-z0-9:_-]{1,128}",engine):
            raise ValueError("Invalid reviewed search engine")
        headers["X-Goog-Api-Key"]=_token(env,"GOOGLE_CUSTOM_SEARCH_API_KEY")
        params={"q":query,"cx":engine,"num":10}
    elif provider=="brave-search":
        endpoint="https://api.search.brave.com/res/v1/web/search"
        headers["X-Subscription-Token"]=_token(env,"BRAVE_SEARCH_API_KEY")
        params={"q":query,"count":20}
    else:
        endpoint,key,auth=EXTRA_APIS[provider]
        if key and env.get(key):
            token=_token(env,key)
            if auth=="bearer":
                headers["Authorization"]="Bearer "+token
            else:
                params[auth]=token
        elif provider=="gitee":
            raise ValueError("Gitee API token required")
        if provider=="gist":
            # Public Gist listing does not implement a query; never bulk crawl it.
            raise ValueError("Gist requires individually reviewed identifiers")
        if provider=="gitee":
            params.update(q=query,per_page=PAGE_SIZE)
        elif provider=="hugging-face":
            params.update(search=query,limit=PAGE_SIZE)
        else:
            params.update(q='title:"'+query+'" AND mediatype:collection',output="json",rows=PAGE_SIZE)
    seen=set()
    rows=[]
    cursor=None
    cursors=set()
    page_tokens=set()
    complete=False
    pages=0
    advertised_total=None
    provider_identities=set()
    provider_names=set()
    for page in range(1,max_pages+1):
        p=dict(params)
        if provider=="youtube":
            if cursor:
                p["pageToken"]=cursor
        elif provider=="google-custom-search":
            p["start"]=1+(page-1)*10
        elif provider=="brave-search":
            p["offset"]=page-1
        elif provider!="hugging-face":
            p["page"]=page
        try:
            if provider=="hugging-face":
                url=cursor or endpoint+"?"+urlencode(p)
                response=read(url,headers,with_headers=True)
                if (not isinstance(response,tuple) or len(response)!=2
                        or not isinstance(response[0],bytes) or not 0<len(response[0])<=2_000_000
                        or not isinstance(response[1],dict)):
                    return {"status":"METADATA_PAGES_PARTIAL","rows":[],"pages":pages,
                            "pagination_complete":False,"publication_allowed":False,"channel_acceptance":False}
                doc=decode_metadata_json(response[0])
                link=response[1].get("link")
            else:
                doc=_json_read(endpoint,p,headers,read)
        except HTTPError as exc:
            details=http_error_details(exc)
            if provider_rate_limited(details):
                cooldowns[provider]=retry_not_before(details,now=int(clock()))
                status="RATE_LIMITED"
            else:
                until=service_retry_not_before(details,now=clock())
                if until:
                    cooldowns[provider]=until
                status="HTTP_"+str(exc.code)
            return {"status":status,"rows":[],"pages":pages,"pagination_complete":False}
        except (OSError, http.client.HTTPException, SafeFetchError):
            return {"status":"TRANSPORT_INCOMPLETE","rows":[],"pages":pages,"pagination_complete":False,"publication_allowed":False}
        pages+=1
        if kind=="github":
            if doc.get("incomplete_results") is not False:
                raise ValueError("Incomplete GitHub results")
            batch=doc["items"]
            valid=lambda r:r.get("private") is False and r.get("archived") is False and r.get("disabled") is False
        elif kind=="gitlab":
            batch=doc
            valid=lambda r:r.get("visibility")=="public" and r.get("archived") is False
        elif kind=="forge":
            if doc.get("ok") is not True:
                raise ValueError("Incomplete forge page")
            batch=doc["data"]
            valid=lambda r:r.get("private") is False and r.get("archived") is False
        elif provider=="youtube":
            batch=doc["items"]
            valid=lambda r:isinstance(r.get("id"),dict) and r["id"].get("kind")=="youtube#channel" and bool(re.fullmatch(r"UC[A-Za-z0-9_-]{22}",str(r["id"].get("channelId",""))))
        elif provider=="google-custom-search":
            if not isinstance(doc,dict) or "error" in doc or "errors" in doc or not isinstance(doc.get("queries"),dict):
                raise ValueError("Invalid Google search envelope")
            batch=doc.get("items",[])
            valid=lambda r:isinstance(r.get("link"),str) and urlsplit(r["link"]).scheme=="https" and urlsplit(r["link"]).hostname is not None and urlsplit(r["link"]).username is None and urlsplit(r["link"]).password is None
        elif provider=="brave-search":
            batch=doc["web"]["results"]
            valid=lambda r:isinstance(r.get("url"),str) and urlsplit(r["url"]).scheme=="https"
        elif provider=="internet-archive":
            response=doc.get("response") if isinstance(doc,dict) else None
            if not isinstance(response,dict) or "error" in response:
                raise ValueError("Invalid archive search envelope")
            batch=response.get("docs")
            valid=lambda r:r.get("mediatype")=="collection" and "access-restricted-item" not in r and "is_dark" not in r
        elif provider=="gitee":
            batch=doc
            valid=lambda r:r.get("private") is False and r.get("public") is True and r.get("archived") is not True
        else:
            batch=doc
            valid=lambda r:r.get("private") is False and r.get("gated") is False
        selected=_rows(batch,valid)
        if provider in {"gitee","internet-archive"}:
            if len(batch)>PAGE_SIZE:
                break
            ids=[]
            names=[]
            for row in batch:
                if provider=="gitee":
                    key=row.get("id")
                    name=row.get("full_name")
                    if (type(key) is not int or key<=0 or not isinstance(name,str)
                            or not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+",name)
                            or name.split("/")[-1] in (".","..")):
                        raise ValueError("Invalid Gitee result identity")
                    names.append(name.casefold())
                else:
                    key=row.get("identifier")
                    if not isinstance(key,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",key):
                        raise ValueError("Invalid archive result identity")
                ids.append(key)
            if (len(set(ids))!=len(ids) or provider_identities.intersection(ids)
                    or len(set(names))!=len(names) or provider_names.intersection(names)):
                break
            provider_identities.update(ids)
            provider_names.update(names)
        signature=json.dumps(batch,sort_keys=True)
        if batch and signature in cursors:
            break
        cursors.add(signature)
        for row in selected:
            identity=json.dumps(row,sort_keys=True)
            if identity not in seen:
                seen.add(identity)
                rows.append(row)
        if provider=="youtube":
            next_cursor=doc.get("nextPageToken")
            if next_cursor is None:
                complete=True
                break
            if not isinstance(next_cursor,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,512}",next_cursor) or next_cursor in page_tokens:
                break
            page_tokens.add(next_cursor)
            cursor=next_cursor
        elif provider=="google-custom-search":
            next_page=doc["queries"].get("nextPage")
            total=doc.get("searchInformation",{}).get("totalResults")
            if not isinstance(total,str) or not total.isdecimal():
                break
            total=int(total)
            if advertised_total is not None and total!=advertised_total:
                break
            advertised_total=total
            if len(batch)!=max(0,min(10,total-(page-1)*10)):
                break
            if next_page is None:
                complete=total<=page*10
                break
            if (not isinstance(next_page,list) or len(next_page)!=1
                    or not isinstance(next_page[0],dict)
                    or next_page[0].get("startIndex")!=1+page*10):
                break
        elif provider=="brave-search":
            if doc.get("query",{}).get("more_results_available") is False:
                complete=True
                break
            if not batch:
                break
        elif provider=="hugging-face":
            try:
                next_page=_huggingface_next(link,endpoint,params)
            except ValueError:
                break
            if next_page is None:
                complete=True
                break
            next_url,next_token=next_page
            if next_token in page_tokens or not batch:
                break
            page_tokens.add(next_token)
            cursor=next_url
        elif kind=="github" or provider=="internet-archive":
            # Short pages alone do not prove coverage when totals are advertised.
            total=(doc.get("total_count") if kind=="github"
                   else doc["response"].get("numFound"))
            if total is not None:
                if type(total) is not int or total<0:
                    raise ValueError("Invalid metadata result total")
                if advertised_total is not None and total != advertised_total:
                    break
                advertised_total=total
                if page*PAGE_SIZE>=total and len(batch)==max(0,min(PAGE_SIZE,total-(page-1)*PAGE_SIZE)):
                    complete=True
                    break
                if len(batch)<PAGE_SIZE:
                    break
            elif advertised_total is not None or provider=="internet-archive":
                break
            elif len(batch)<PAGE_SIZE:
                # Legacy fixtures without totals remain bounded metadata only.
                complete=True
                break
        elif len(batch)<PAGE_SIZE:
            complete=True
            break
    return {"status":"METADATA_PAGES_COMPLETE" if complete else "METADATA_PAGES_PARTIAL",
            "rows":rows if complete else [],"pages":pages,"pagination_complete":complete,
            "channel_acceptance":False,"publication_allowed":False}

def reviewed_snippet(provider,identifier,env,state,*,read=api_read):
    """Fetch one public reviewed identity, never enumerate arbitrary pastes."""
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(env,state)
    if provider=="gist":
        if not isinstance(identifier,str) or not re.fullmatch(r"[0-9a-fA-F]{1,64}",identifier):
            raise ValueError("Invalid Gist identity")
        endpoint="https://api.github.com/gists/"+identifier
        headers={}
        if env.get("GITHUB_READ_API_TOKEN"):
            headers["Authorization"]="Bearer "+_token(env,"GITHUB_READ_API_TOKEN")
        doc=_json_read(endpoint,{},headers,read)
        if (not isinstance(doc, dict) or doc.get("public") is not True or doc.get("id")!=identifier or not isinstance(doc.get("files"),dict)):
            raise ValueError("Unverified Gist")
    elif provider=="gitlab-snippets":
        if not isinstance(identifier,str) or not re.fullmatch(r"[1-9][0-9]{0,18}",identifier):
            raise ValueError("Invalid snippet identity")
        endpoint="https://gitlab.com/api/v4/snippets/"+identifier
        doc=_json_read(endpoint,{},{"PRIVATE-TOKEN":_token(env,"GITLAB_READ_API_TOKEN")},read)
        if (not isinstance(doc, dict) or doc.get("visibility")!="public" or str(doc.get("id"))!=identifier):
            raise ValueError("Unverified snippet")
    else:
        raise ValueError("Unreviewed snippet API")
    return {"status":"PUBLIC_IDENTITY_ONLY","provider":provider,"identifier":identifier,
            "channel_acceptance":False}


def identity_providers():
    from v2.source_metadata_adapters import CATALOGUE_REPOSITORIES
    return frozenset({"github", "gitlab", "bitbucket", "gitee", "hugging-face",
                      "codeberg", "internet-archive", "launchpad", *FORGES,
                      *GITLAB, *CATALOGUE_REPOSITORIES})


def identity_route(provider, identifier):
    """Validate a reviewed metadata identifier without network or credentials."""
    from v2.source_metadata_adapters import CATALOGUE_REPOSITORIES
    if not isinstance(identifier, str):
        raise ValueError("Invalid metadata identity")
    if provider == "internet-archive":
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", identifier):
            raise ValueError("Invalid collection identity")
        return "collection"
    if provider == "launchpad":
        if identifier != "https://api.launchpad.net/1.0/ubuntu":
            raise ValueError("Unreviewed distribution")
        return "collection"
    if provider not in identity_providers():
        raise ValueError("No reviewed identity route")
    if (not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", identifier)
            or len(identifier) > 256 or identifier.split("/")[-1] in (".", "..")):
        raise ValueError("Invalid repository identity")
    if provider in CATALOGUE_REPOSITORIES and identifier != CATALOGUE_REPOSITORIES[provider]:
        raise ValueError("Unreviewed catalogue repository")
    return "repository"


def reviewed_repository_identity(provider, identifier, env, state, *, read=api_read):
    """Fixed public repository identity adapters; no listing or catalogue fetch."""
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(env,state)
    from v2.source_metadata_adapters import bitbucket_repository, github_catalogue_repository
    from v2.source_metadata_adapters import forge_repository, CATALOGUE_REPOSITORIES, CATALOGUE_REPOSITORY_IDS, gitlab_repository, gitee_repository, huggingface_model
    if identity_route(provider, identifier) != "repository":
        raise ValueError("Invalid repository identity")
    headers={}
    if provider=="bitbucket":
        endpoint="https://api.bitbucket.org/2.0/repositories/"+identifier
        validate=bitbucket_repository
    elif provider=="github" or provider in CATALOGUE_REPOSITORIES:
        endpoint="https://api.github.com/repos/"+identifier
        validate=github_catalogue_repository
        if env.get("GITHUB_READ_API_TOKEN"):
            headers["Authorization"]="Bearer "+_token(env,"GITHUB_READ_API_TOKEN")
    elif provider in {"gitlab",*GITLAB}:
        search,key=GITLAB.get(provider,("https://gitlab.com/api/v4/projects","GITLAB_READ_API_TOKEN"))
        endpoint=search+"/"+quote(identifier,safe="")
        headers["PRIVATE-TOKEN"]=_token(env,key)
        validate=gitlab_repository
    elif provider=="gitee":
        endpoint="https://gitee.com/api/v5/repos/"+identifier
        validate=gitee_repository
    elif provider=="hugging-face":
        endpoint="https://huggingface.co/api/models/"+identifier
        validate=huggingface_model
    elif provider in {"codeberg",*FORGES}:
        origin={"codeberg":"https://codeberg.org","gitea":"https://gitea.com","disroot":"https://git.disroot.org"}.get(provider)
        origin=origin or approved_instance(provider,env)
        endpoint=origin+"/api/v1/repos/"+identifier
        validate=forge_repository
    else:
        raise ValueError("No reviewed repository identity adapter")
    doc=_json_read(endpoint,{},headers,read)
    if not isinstance(doc,dict):
        raise ValueError("Invalid repository response")
    identity=validate(doc,identifier)
    status="PUBLIC_IDENTITY_ONLY"
    if provider in CATALOGUE_REPOSITORIES:
        pinned=CATALOGUE_REPOSITORY_IDS.get(provider)
        if pinned is None:
            status="METADATA_IDENTITY_UNPINNED"
        elif identity.get("repository_id")!=pinned:
            raise ValueError("Catalogue repository ID changed")
    return dict(identity,status=status,channel_acceptance=False,
                publication_allowed=False)


def reviewed_collection_identity(provider,identifier,env,state,*,read=api_read):
    """Fixed collection/distribution metadata, never enumerate files."""
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(env,state)
    from v2.source_metadata_adapters import archive_collection, launchpad_distribution
    if identity_route(provider, identifier) != "collection":
        raise ValueError("Invalid collection identity")
    if provider=="internet-archive":
        endpoint="https://archive.org/metadata/"+identifier
        validate=archive_collection
    elif provider=="launchpad":
        endpoint=identifier
        validate=launchpad_distribution
    else:
        raise ValueError("Unreviewed collection adapter")
    doc=_json_read(endpoint,{}, {},read)
    if not isinstance(doc,dict):
        raise ValueError("Invalid collection metadata")
    return dict(validate(doc,identifier),status="PUBLIC_IDENTITY_ONLY",
                channel_acceptance=False,publication_allowed=False)


def reviewed_source_contract(provider,url,approved_sources,env):
    """Pure exact configuration check for all reviewed direct sources.

    Host rules alone are not authorization; require the exact reviewed URL.
    No network I/O, no candidate extraction, no discovery release.
    """
    from v2.stage1_metadata_refresh import public_asset
    from v2.source_setup_special import directory_contract
    if provider not in DIRECT_ONLY or not isinstance(approved_sources,dict):
        raise ValueError("No direct source contract")
    row=approved_sources.get(provider)
    if not isinstance(row,dict) or row.get("url")!=url or not public_asset(url):
        raise ValueError("Exact reviewed source required")
    if provider in INSTANCE:
        p=urlsplit(url)
        if "https://"+p.hostname!=approved_instance(provider,env) or p.port not in (None,443):
            raise ValueError("Unreviewed instance")
    elif not allowed_source(provider,url):
        raise ValueError("Provider host/path mismatch")
    if row.get("kind")=="m3u":
        directory_contract(row,{row.get("id"):row})
    return {"provider":provider,"status":"CONFIGURATION_VALIDATED",
            "live_verified":False,"channel_acceptance":False,
            "publication_allowed":False}
