"""Offline setup contracts for items 23–26. No network or discovery execution."""
import re
from urllib.parse import urlencode,urlsplit
from v2.official_youtube_links import PUBLISHERS,channel_url,ChannelLinks

def search_request(provider,*,approved_instance=None,engine_id=None):
    """Fixed neutral setup query; credentials supplied separately, never in URLs."""
    query="Python programming language documentation"
    if provider=="brave-search":
        return {"endpoint":"https://api.search.brave.com/res/v1/web/search?"+urlencode({"q":query,"count":1}),"credential_header":"X-Subscription-Token"}
    if provider=="searxng":
        if not isinstance(approved_instance,str) or not approved_instance or any(c.isspace() or c=="\\" for c in approved_instance):
            raise ValueError("Approved instance required")
        p=urlsplit(approved_instance)
        if p.scheme!="https" or not p.hostname or p.username is not None or p.password is not None or p.port not in (443,None) or p.path not in ("","/") or p.query or p.fragment:
            raise ValueError("Invalid instance origin")
        return {"endpoint":approved_instance.rstrip("/")+"/search?"+urlencode({"q":query,"format":"json"}),"credential_header":None}
    if provider=="google-custom-search":
        if not isinstance(engine_id,str) or not re.fullmatch(r"[A-Za-z0-9:_-]{1,128}",engine_id):
            raise ValueError("Existing approved search engine required")
        return {"endpoint":"https://customsearch.googleapis.com/customsearch/v1?"+urlencode({"q":query,"cx":engine_id,"num":1}),"credential_header":"X-Goog-Api-Key"}
    raise ValueError("Unregistered provider")

def validate_search_response(provider,doc):
    if not isinstance(doc,dict) or any(k in doc for k in ("error","errors")):
        raise ValueError("Invalid search envelope")
    if provider=="brave-search":
        rows=doc.get("web",{}).get("results") if isinstance(doc.get("web"),dict) else None
    elif provider=="searxng":
        rows=doc.get("results")
    elif provider=="google-custom-search":
        rows=doc.get("items")
    else:
        raise ValueError("Unregistered provider")
    if not isinstance(rows,list) or not 1<=len(rows)<=20 or any(not isinstance(row,dict) for row in rows):
        raise ValueError("Invalid neutral search response")
    # Only metadata shape; never follow returned links.
    field="link" if provider=="google-custom-search" else "url"
    seen=set()
    for row in rows:
        value=row.get(field)
        if not isinstance(value,str) or not 0<len(value)<=8192 or any(c.isspace() or ord(c)<32 or ord(c)==127 or c=="\\" for c in value):
            raise ValueError("Invalid result identity")
        p=urlsplit(value)
        if p.scheme!="https" or not p.hostname or p.username is not None or p.password is not None or p.port not in (443,None):
            raise ValueError("Invalid result identity")
        identity=(p.hostname.lower(),p.path or "/",p.query)
        if identity in seen:
            raise ValueError("Duplicate result identity")
        seen.add(identity)
    return {"status":"FIXTURE_SHAPE_OK","result_count":len(rows),"live_acceptance":False}

def publisher_identity(label,body):
    rows=[r for r in PUBLISHERS if r[0]==label]
    if len(rows)!=1 or not isinstance(body,bytes) or not 0<len(body)<=2_000_000:
        raise ValueError("Unregistered publisher or oversized fixture")
    _,page,expected=rows[0]
    parser=ChannelLinks()
    parser.feed(body.decode("utf-8"))
    return {"publisher":label,"first_party_page":page,"channel_identity":channel_url(expected),
            "link_verified":channel_url(expected) in parser.links,"stream_authorized":False}

def directory_contract(row,approved):
    """Only explicit approved identity, scope and catalogue endpoint; no list fetch."""
    if not isinstance(row,dict) or not isinstance(approved,dict):
        raise ValueError("Approved directory required")
    identity=row.get("id")
    if not isinstance(identity,str) or approved.get(identity)!=row or row.get("scope") not in {"TR","AZ","CY-NORTH","TM","KZ","UZ","KG","WORLD"} or row.get("kind")!="m3u":
        raise ValueError("Unapproved directory")
    url=row.get("url","")
    if not isinstance(url,str) or any(c.isspace() or c=="\\" for c in url):
        raise ValueError("Invalid catalogue endpoint")
    p=urlsplit(url)
    if p.scheme!="https" or not p.hostname or p.username is not None or p.password is not None or p.fragment:
        raise ValueError("Invalid catalogue endpoint")
    return {"id":identity,"host":p.hostname,"scope":row["scope"],"catalogue_fetch_authorized":False}

def setup_special(item):
    if item==23:
        return {"providers":["brave-search","searxng","google-custom-search"],"pending":"Approved credentials or instance"}
    if item==24:
        return {"publishers":[r[0] for r in PUBLISHERS],"pending":"Official channel API acceptance"}
    if item==25:
        return {"publisher_pages":[r[1] for r in PUBLISHERS],"pending":"First-party identity and distribution evidence"}
    if item==26:
        return {"pending":"Explicit approved directory registry","catalogue_fetch_authorized":False}
    raise ValueError("Unknown special setup item")
