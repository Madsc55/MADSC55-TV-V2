"""Source setup only: fixed metadata contracts, no discovery or playlist writes."""
import hashlib
from http.client import HTTPException
from v2.shared_url_safe_probe import SafeFetchError
import json
from urllib.error import HTTPError
from v2.source_provider_setup import read_fixture, FIXTURES, response_matches
from v2.source_metadata_adapters import ADAPTERS, CATALOGUE_REPOSITORIES, verify
from v2.source_setup_metadata_search import observe as observe_metadata
from v2.source_setup_pinned_file import ENDPOINTS as PINNED_ENDPOINTS, check_pinned
from v2.source_pages_setup import FIXTURES as PAGES, MAX_PAGE_BYTES, check as check_pages
from v2.discovery_provider_requests import http_error_details,provider_rate_limited,retry_not_before

# Map each setup requirement to its already reviewed, bounded neutral routes.
# A site/document probe is explicitly not an API acceptance result.
ITEMS={
13:("github-api","github-gist-api"),
14:("gitlab-api","gitlab-snippets-docs"),
15:("codeberg-repository","codeberg"),
16:("gitea-current-repository","gitea-owned","disroot-owned","disroot-forgejo-version","codefloe-public-page","notabug-connection"),
17:("bitbucket-project","sourceforge","sourcehut-scdoc"),
18:("hugging-face-api","gitflic-public-page","gitverse-connection","framagit-project","gitgud-public-page","launchpad-ubuntu-identity","pagure"),
19:("gitee","internet-archive"),
20:("github-pages","gitlab-pages","codeberg-pages","cloudflare-pages"),
21:("pastebin","rentry","dpaste"),
22:("github-raw","githubusercontent-connection","jsdelivr","statically"),
23:(),
24:(),
25:(),
26:(),
27:tuple(CATALOGUE_REPOSITORIES),
}
from v2.source_setup_metadata_search import FIXTURES as SEARCH_FIXTURES

# Share the longest known delay across fixed requests to a single API.
API_GROUPS = (
    ("github", "github-api", "github-gist-api", "gist", *CATALOGUE_REPOSITORIES),
    ("codeberg-repository", "codeberg"),
    ("gitea-current-repository", "gitea-owned", "gitea"),
    ("disroot", "disroot-owned", "disroot-forgejo-version"),
)


def check_fixed(name,reader,*,clock=None):
    endpoint,mode,field,expected=FIXTURES[name]
    try:
        kind,body=reader(endpoint,max_bytes=192000)
        if not body or len(body)>192000 or not response_matches(mode,field,expected,kind,body):
            return dict(provider=name,status="UNEXPECTED_RESPONSE")
        return dict(provider=name,status="NEUTRAL_FIXTURE_OK",sha256=hashlib.sha256(body).hexdigest())
    except HTTPError as exc:
        details=http_error_details(exc)
        if provider_rate_limited(details):
            return dict(provider=name,status="RATE_LIMITED",retry_not_before=retry_not_before(details, now=clock() if clock else None))
        return dict(provider=name,status="HTTP_BLOCKED",http_status=exc.code)
    except (ValueError,OSError,TypeError,HTTPException,SafeFetchError):
        return dict(provider=name,status="READ_ERROR")

def setup_item(item,*,reader=read_fixture,cooldowns=None,clock=None):
    if type(item) is not int or item not in ITEMS:
        raise ValueError("Unknown setup item")
    if item in {23,24,25,26}:
        from v2.source_setup_special import setup_special
        return dict(item=item,results=[setup_special(item)],setup_only=True,full_provider_acceptance=False,channel_search_ran=False,stream_requested=False,playlist_modified=False,archives_modified=False,scheduler_enabled=False,pending_external_configuration=True)
    import time
    clock=clock or time.time
    cooldowns=dict(cooldowns or {})
    families = {name: next((group for group in API_GROUPS if name in group), (name,))
                for name in ITEMS[item]}
    if any(type(cooldowns.get(key, 0)) is not int or cooldowns.get(key, 0) < 0
           for group in families.values() for key in group):
        raise ValueError("Invalid provider cooldown")
    results=[]
    for name in ITEMS[item]:
        group = families[name]
        deadline = max(cooldowns.get(key, 0) for key in group)
        if deadline>clock():
            results.append(dict(provider=name,status="COOLDOWN_ACTIVE",retry_not_before=deadline))
            continue
        if item == 17 and name == "sourcehut-scdoc":
            from v2.sourcehut_head_setup import check_sourcehut_head
            results.append(check_sourcehut_head(reader))
        elif item == 20 and name in PAGES:
            results.append(check_pages(name, lambda url: reader(url, max_bytes=MAX_PAGE_BYTES)))
        elif item == 22 and name in PINNED_ENDPOINTS:
            results.append(check_pinned(name, reader))
        elif name in SEARCH_FIXTURES:
            results.extend(observe_metadata([name],cooldowns=cooldowns,reader=reader,clock=clock)["results"])
        elif name in ADAPTERS:
            row = verify(name, read=lambda endpoint: reader(endpoint, max_bytes=192000),
                         clock=clock, group_cooldown=len(group) > 1)
            results.append(row)
        elif name in FIXTURES:
            results.append(check_fixed(name,reader,clock=clock))
        else:
            raise ValueError("Unregistered setup route")
        if results[-1]["status"] in {"RATE_LIMITED", "SERVICE_COOLDOWN"}:
            cooldowns.update(dict.fromkeys(group, results[-1]["retry_not_before"]))
    return dict(item=item,results=results,setup_only=True,full_provider_acceptance=False,
                channel_search_ran=False,stream_requested=False,playlist_modified=False,
                archives_modified=False,scheduler_enabled=False,
                pending_external_configuration=not bool(ITEMS[item]))
