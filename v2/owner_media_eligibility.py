"""One fixed read-only HTML eligibility check for existing OWNER media tasks.

Never requests a manifest, segment, caption resource, stream, or new candidate.
The exact MAIN push guard prevents continuous publisher scans.
"""
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit
from urllib.error import HTTPError

from v2.owner_media_engine_acceptance import OfficialPage, label_key, sha, PLAYLIST_SHA
from v2.source_setup_failure import setup_failure_reason
from v2.step7_existing_health import scope_selection
from v2.stream_health_monitor import category_key, QUARANTINE

BASE = "74cd525bbf6642c21a7910f24f66b3af013ac312"
PAGES = (
    ("tgrt haber", "https://www.tgrthaber.com/canli"),
    ("haberturk", "https://www.haberturk.com/canliyayin/"),
    ("diyanet tv", "https://www.diyanet.tv/"),
)
LIMIT = 2_000_000


def read_html(url, *, max_bytes=LIMIT):
    """Fixed HTML only: validate headers before reading; no redirect or media."""
    from v2.shared_url_safe_probe import vetted_target, PinnedHTTPS
    if url not in {page for _,page in PAGES} or max_bytes!=LIMIT:
        raise ValueError("Unregistered page or size")
    scheme,host,port,ip,path=vetted_target(url,prefer_ipv4=True)
    if scheme!="https" or port!=443:
        raise ValueError("HTTPS required")
    connection=PinnedHTTPS(host,port,ip,10)
    try:
        connection.request("GET",path,headers={"Accept":"text/html","Accept-Encoding":"identity",
                                              "User-Agent":"MADSC55-TV-V2 metadata"})
        response=connection.getresponse()
        if response.status!=200:
            raise HTTPError(url,response.status,"Page request failed",response.headers,None)
        mime=response.getheader("Content-Type","").split(";",1)[0].strip().lower()
        if mime!="text/html" or response.getheader("Content-Encoding","identity").lower()!="identity":
            return mime,b""
        length=response.getheader("Content-Length")
        if length is not None and (not length.isdecimal() or int(length)>max_bytes):
            raise ValueError("HTML byte limit")
        body=response.read(max_bytes+1)
        if length is not None and len(body)!=int(length):
            raise ValueError("Truncated HTML")
        if not 0<len(body)<=max_bytes:
            raise ValueError("HTML byte limit")
        return mime,body
    finally:
        connection.close()


def observe_page(target, rows, reader=read_html):
    name, page = target
    if target not in PAGES:
        raise ValueError("Unregistered official page")
    result = {"publisher": name, "page": page, "manifest_requested": False,
              "media_requested": False, "subtitle_requested": False,
              "live_accepted": False, "publication_authorized": False}
    selected = []
    for row in rows:
        key = label_key(row["channel"])
        if not (key == name or key.startswith(name + " ")):
            continue
        if category_key(row["category"]) == QUARANTINE:
            continue
        address = row["_url"]
        u = urlsplit(address)
        if (u.scheme == "https" and u.hostname and not u.username and not u.password
                and not u.query and not u.fragment and u.path.lower().endswith((".m3u8", ".mpd"))
                and sha(address.encode()) == row["url_sha256"]):
            selected.append(row)
    result["eligible_existing_metadata_rows"] = len(selected)
    try:
        mime, body = reader(page, max_bytes=LIMIT)
        if mime != "text/html" or not isinstance(body,bytes) or not 0 < len(body) <= LIMIT:
            return dict(result,status="NOT_BOUNDED_HTML")
        text = html.unescape(body.decode("utf-8","strict")).replace(r"\/", "/")
        parser = OfficialPage(page)
        parser.feed(text)
        if name not in label_key(" ".join(parser.title)):
            return dict(result,status="PUBLISHER_TITLE_UNVERIFIED",page_sha256=sha(body))
        matches = []
        for row in selected:
            address = row["_url"]
            # Exact source attribute or a quoted exact literal, not a host or URL substring.
            if address in parser.streams or re.search(r'["\x27]'+re.escape(address)+r'["\x27]', text):
                matches.append({"position":row["position"],"record_sha256":row["record_sha256"],
                                "url_sha256":row["url_sha256"],"transport_hint":
                                "DASH" if urlsplit(address).path.lower().endswith(".mpd") else "HLS"})
        return dict(result,status="OFFICIAL_HTML_OBSERVED",page_sha256=sha(body),
                    exact_existing_links=matches,
                    page_subtitle_markup_hint=bool(re.search(
                        r'<track\b[^>]*\bkind\s*=\s*["\x27](?:captions|subtitles)["\x27]',text,re.I)))
    except HTTPError as exc:
        exc.close()
        return dict(result,status="HTTP_"+str(exc.code))
    except Exception as exc:
        return dict(result,status="READ_UNVERIFIED",reason=setup_failure_reason(exc))


def run_if_authorized(root, env, *, reader=read_html):
    from v2.playlist_parts_manager import PLAYLIST
    if any(env.get(k)!=v for k,v in {"GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2",
            "GITHUB_EVENT_NAME":"push","GITHUB_REF":"refs/heads/main",
            "GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTOR":"Madsc55","GITHUB_TRIGGERING_ACTOR":"Madsc55"}.items()):
        return None
    event=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    if event.get("before")!=BASE or event.get("after")!=env.get("GITHUB_SHA"):
        return None
    state=json.loads((root/"v2/tasks/state.json").read_bytes())
    plan=state["owner_nine_step_plan_20261223"]
    if any(plan.get(k) is not False for k in
            ("channel_search_enabled","automatic_merge_enabled","physical_channel_writes_enabled")):
        raise ValueError("Owner read-only scope changed")
    raw=(root/PLAYLIST.name).read_bytes()
    _,rows,_=scope_selection(raw,expected_sha=PLAYLIST_SHA,active_count=374,quarantine_count=141)
    with ThreadPoolExecutor(max_workers=3) as executor:
        results=list(executor.map(lambda target:observe_page(target,rows,reader),PAGES))
    return {"scope":"EXISTING_RECORD_OFFICIAL_PAGE_METADATA_ONLY",
            "head":env["GITHUB_SHA"],"playlist_sha256":sha(raw),
            "results":results,"channel_discovery":False,"playlist_modified":False,
            "manifest_requested":False,"media_requested":False,"subtitle_requested":False,
            "live_accepted":False,"publication_authorized":False}
