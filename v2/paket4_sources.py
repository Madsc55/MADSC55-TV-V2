"""Bounded six-source discovery hints. Only independently corroborated official
clear streams enter the existing three-round AV admission. No YouTube extraction
or access-control bypass; no foreign stream probes or automatic main writes.
"""
import json
import re
from collections import defaultdict, Counter
from hashlib import sha256
import os
import time
from urllib.parse import quote, urlencode, urlsplit, urljoin
from v2.stage1_metadata_refresh import fetch, directory_match, PublisherPage, normalized_label, public_asset, metadata_failure_reason
from v2.discovery_provider_requests import _retry_after_seconds
from v2.discover import entries
from v2.federated_m3u_source_discovery import discover_provider
from v2.discovery_34 import TARGET_IPTV_QUERIES
from v2.targeted_discovery_queries import require_target_plan
from v2.youtube_discovery import search
from v2.block3_turkic_admission import PROVIDERS
from v2.shared_url_safe_probe import vetted_target, PinnedHTTPS, SafeFetchError

QUERIES=("turkish tv m3u","Türkiye TV m3u","TRT canlı yayın m3u","Türkiye IPTV M3U8","Türkiye TR IPTV playlist","turkish live TV m3u8","KKTC TV m3u","Azərbaycan TV m3u","Türkmenistan TV m3u","Қазақстан TV m3u","O‘zbekiston TV m3u","Кыргызстан TV m3u","Turkish diaspora TV M3U","Türkçe Avrupa TV IPTV","EURO D EURO STAR SHOW TÜRK ATV AVRUPA TV") + TARGET_IPTV_QUERIES
from v2.owner_metadata_filter import TARGET, TURKISH_LANGUAGES, only_target_languages, target_channel
SOURCE_GROUPS = {
    "official_tv": ("official broadcaster pages",),
    "youtube": ("official public live channels",),
    "code_platforms": ("github.com", "gist.github.com", "gitlab.com", "gitlab.com snippets", "codeberg.org", "gitea.com", "codefloe.com", "notabug.org", "git.disroot.org", "bitbucket.org", "sourceforge.net", "git.sr.ht", "*.github.io", "*.gitlab.io", "*.codeberg.page", "*.pages.dev"),
    "playlist_text": ("Türk IPTV", "TR IPTV", "TR M3U", "TR M3U8", "Türkiye M3U", "pastebin.com", "rentry.co", "dpaste.org"),
    "general_live_tv": ("worldwide authorized public live-TV sites",),
}
SOURCE_GROUPS.update({
    "additional_public_repositories": ("huggingface.co", "gitflic.ru", "gitverse.ru", "framagit.org", "gitgud.io", "launchpad.net", "pagure.io", "gitee.com", "archive.org"),
    "authorized_cdn_mirrors": ("githubusercontent.com", "raw.githubusercontent.com", "cdn.jsdelivr.net", "cdn.statically.io"),
    "candidate_iptv_projects": ("iptv-org/iptv:tr.m3u", "iptv-org/iptv:az.m3u", "Free-TV/IPTV", "UzunMuhalefet/Legal-IPTV", "SphinxRoot/IPTV"),
})
# Inventory is not evidence that an adapter is implemented or accessible.
PENDING_SOURCE_GROUPS = ("additional_code_platforms", "playlist_text", "general_live_tv", "worldwide_web_search", "additional_public_repositories", "authorized_cdn_mirrors", "candidate_iptv_projects")


DIASPORA_NAMES = {"euro d", "euro star", "show türk", "atv avrupa", "kanal 7 avrupa", "tv8 int", "trt türk", "trt avaz", "tgrt eu", "yol tv", "can tv", "arti tv", "artı tv", "türkshow", "rumeli tv", "balkan türk"}

def diaspora_hint(channel):
    """Names are discovery hints only, never proof of language."""
    alternates = channel.get("alt_names")
    if isinstance(alternates, str):
        alternates = (alternates,)
    elif not isinstance(alternates, (list, tuple, set)):
        alternates = ()
    names = (channel.get("name"), *alternates)
    for name in names:
        if not isinstance(name, str):
            continue
        label = " ".join(name.casefold().split())
        if label in DIASPORA_NAMES or re.search(r"(?<!\w)(?:tr|turk|turkish|türk|türkçe|avrupa|euro)(?!\w)", label) or re.search(r"[ğüşıöçİ]", name):
            return True
    return False


def feed_language_index(index, feeds):
    """Join language evidence only to the exact unique catalogue feed URL.
    Never transfer Turkish language from one feed to its sibling feeds."""
    by_feed = defaultdict(list)
    for row in feeds:
        if isinstance(row, dict) and isinstance(row.get("channel"), str) and isinstance(row.get("id"), str):
            by_feed[(row["channel"], row["id"])].append(row)
    result = {}
    for url, claims in index[1].items():
        if len(claims) != 1:
            continue
        cid, fid = next(iter(claims))
        rows = by_feed.get((cid, fid), [])
        if fid and len(rows) == 1:
            result[url] = rows[0]
        elif fid and len(rows) > 1:
            # Keep conflicting claims distinct from a missing feed entry.
            result[url] = {"ambiguous_catalogue_feed": True}
    return result

def target_stream(channel, url, feed_metadata=None):
    from v2.owner_metadata_filter import excluded_metadata
    feed = (feed_metadata or {}).get(url, {})
    if feed.get("ambiguous_catalogue_feed") or excluded_metadata(feed):
        return False
    languages = feed.get("languages") or feed.get("language")
    if languages:
        return target_channel({"country": channel.get("country"), "languages": languages})
    return target_channel(channel)

def get_json(url):
    """Bounded query support only for the existing GitHub metadata API."""
    p = urlsplit(url)
    if (p.scheme != "https" or p.hostname != "api.github.com"
            or p.username or p.password or p.fragment
            or p.port not in (None, 443)
            or not (p.path in ("/search/repositories", "/gists/public")
                    or re.fullmatch(r"/repos/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/git/trees/[^/]+", p.path))):
        raise ValueError("Unapproved metadata endpoint")
    scheme, host, port, ip, path = vetted_target(url)
    if scheme != "https" or host != "api.github.com" or port != 443:
        raise ValueError("Unapproved metadata transport")
    conn = PinnedHTTPS(host, port, ip, 8)
    try:
        headers = {"Accept": "application/vnd.github+json",
                   "Accept-Encoding": "identity", "User-Agent": "MADSC55-TV-V2-Metadata/1.0"}
        token = os.environ.get("PACKAGE_A_GIST_READ_TOKEN") if p.path == "/gists/public" else os.environ.get("PACKAGE_A_GITHUB_READ_TOKEN")
        # Repository-scoped Actions tokens do not grant Gist permissions.
        # Use a separately provisioned Gist credential if available; otherwise public access.
        if token:
            headers["Authorization"] = "Bearer " + token
        conn.request("GET", path, headers=headers)
        res = conn.getresponse()
        if res.status != 200:
            if res.status in (403, 429):
                remaining = res.getheader("X-RateLimit-Remaining")
                retry_after = res.getheader("Retry-After")
                if res.status == 429 or remaining == "0" or retry_after:
                    raise ValueError("API_RATE_LIMITED")
                if p.path == "/gists/public":
                    raise ValueError("GIST_AUTH_FORBIDDEN" if token else "GIST_PUBLIC_FORBIDDEN")
            raise ValueError("API_HTTP_" + str(res.status))
        if res.getheader("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("API_ENCODING_UNSUPPORTED")
        length = res.getheader("Content-Length")
        if length is not None and (not length.isdecimal() or int(length) > 2_000_000):
            raise ValueError("Metadata response too large")
        data = res.read(2_000_001)
        if not data or len(data) > 2_000_000 or (length is not None and len(data) != int(length)):
            raise ValueError("Incomplete metadata response")
        return json.loads(data)
    finally:
        conn.close()

def feed_urls(url,host):
    p=urlsplit(url)
    if p.scheme!="https" or p.hostname!=host or p.username or p.password:
        raise ValueError("Unapproved source host")
    return filtered_list_urls(fetch(url,2_000_000,8).decode("utf-8-sig"))

def filtered_list_urls(text):
    """Metadata list only; reject media manifests and excluded per-record flags."""
    from v2.owner_metadata_filter import excluded_record
    if not text.lstrip().startswith("#EXTM3U") or re.search(r"(?im)^#EXT-X-", text):
        raise ValueError("NOT_CHANNEL_LIST")
    return {row["url"] for block in re.split(r"(?m)(?=^#EXTINF:)", text)[1:]
            if not excluded_record(block.encode())
            for row in entries("#EXTM3U\n" + block)}

def error_reason(exc):
    # Never disclose raw URL, token or upstream response body in receipts.
    value = str(exc)
    if isinstance(exc, ValueError) and re.fullmatch(r"(?:API_HTTP_[0-9]{3}|API_ENCODING_UNSUPPORTED|ASSET_[A-Z0-9_]+|[A-Z_]{3,48})", value):
        return value
    return type(exc).__name__


def observation(urls, failures, attempted):
    return urls, {"status": "INCOMPLETE" if failures or not attempted else "OBSERVED",
                  "requests_attempted": attempted, "errors": dict(failures)}


def github():
    urls, failures, attempted = set(), Counter(), 0
    for query in require_target_plan(QUERIES):
        attempted += 1
        try:
            data = get_json("https://api.github.com/search/repositories?" + urlencode({"q":query,"per_page":3}))
            if not isinstance(data, dict) or not isinstance(data.get("items"), list):
                raise ValueError("INVALID_SEARCH_RESPONSE")
            items = data["items"][:3]
            if data.get("incomplete_results") or data.get("total_count", 0) > len(items):
                failures["search:INCOMPLETE_COVERAGE"] += 1
        except Exception as exc:
            failures["search:" + error_reason(exc)] += 1
            if error_reason(exc) in ("API_HTTP_403", "API_HTTP_429", "API_RATE_LIMITED"):
                break
            continue
        for item in items:
            if not isinstance(item, dict):
                failures["search:INVALID_REPOSITORY_ROW"] += 1
                continue
            name = item.get("full_name", "")
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",name) or item.get("private") or item.get("archived"):
                continue
            default_branch = item.get("default_branch") or "main"
            if not isinstance(default_branch, str):
                failures["search:INVALID_DEFAULT_BRANCH"] += 1
                continue
            branch = quote(default_branch,safe="")
            attempted += 1
            try:
                doc = get_json("https://api.github.com/repos/"+name+"/git/trees/"+branch+"?recursive=1")
                paths = []
                for entry in doc["tree"]:
                    if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
                        failures["tree:INVALID_TREE_ROW"] += 1
                        continue
                    if entry.get("type") == "blob" and re.search(r"(?i)\.(m3u8?|txt)$", entry["path"]):
                        paths.append(entry["path"])
                if doc.get("truncated"):
                    failures["tree:TRUNCATED"] += 1
            except Exception as exc:
                failures["tree:" + error_reason(exc)] += 1
                if error_reason(exc) in ("API_HTTP_403", "API_HTTP_429", "API_RATE_LIMITED"):
                    return observation(urls, failures, attempted)
                continue
            if len(paths) > 2:
                failures["tree:SOURCE_COVERAGE_DEFERRED"] += 1
            for path in paths[:2]:
                attempted += 1
                try:
                    urls.update(feed_urls("https://raw.githubusercontent.com/"+name+"/"+branch+"/"+quote(path,safe="/"),"raw.githubusercontent.com"))
                except Exception as exc:
                    failures["feed:" + error_reason(exc)] += 1
    return observation(urls, failures, attempted)


def gist():
    urls, failures, attempted = set(), Counter(), 1
    try:
        items = get_json("https://api.github.com/gists/public?per_page=30")
    except Exception as exc:
        failures["list:" + error_reason(exc)] += 1
        return observation(urls, failures, attempted)
    if not isinstance(items, list):
        failures["list:INVALID_SEARCH_RESPONSE"] += 1
        return observation(urls, failures, attempted)
    if len(items) >= 30:
        failures["list:INCOMPLETE_COVERAGE"] += 1
    for item in items[:30]:
        if not isinstance(item, dict) or not isinstance(item.get("files", {}), dict):
            failures["list:INVALID_GIST_ROW"] += 1
            continue
        for name,f in item.get("files",{}).items():
            if not isinstance(name, str) or not isinstance(f, dict):
                failures["list:INVALID_GIST_FILE"] += 1
                continue
            if re.search(r"(?i)(turk|türk|trt|türkiye|azer|azər|kktc|kazak|қазақ|uzbek|o‘zbek|kyrgyz|кыргыз|(?:^|[^a-z0-9])tr(?:[^a-z0-9]|$))",name+" "+str(item.get("description") or "")) and re.search(r"(?i)\.(m3u8?|txt)$",name):
                attempted += 1
                try:
                    raw_url = f.get("raw_url")
                    if not isinstance(raw_url, str) or not raw_url:
                        raise ValueError("INVALID_GIST_FILE_URL")
                    urls.update(feed_urls(raw_url,"gist.githubusercontent.com"))
                except Exception as exc:
                    failures["feed:" + error_reason(exc)] += 1
    return observation(urls, failures, attempted)


def federated(provider):
    urls, failures = set(), Counter()
    # Reuse the exact bounded response already parsed by discovery rather than
    # requesting each accepted public feed a second time.
    parsed_feeds = {}
    def read_feed(url, host):
        p = urlsplit(url)
        expected = "gitlab.com" if provider == "gitlab" else "codeberg.org"
        if host != expected or p.scheme != "https" or p.hostname != expected or p.username or p.password:
            raise ValueError("Unapproved source host")
        content = fetch(url, 2_000_000, 8).decode("utf-8-sig")
        if len(parsed_feeds) < 160:
            parsed_feeds[url] = filtered_list_urls(content)
        return content
    result = discover_provider(provider,queries=QUERIES,fetch_text_fn=read_feed)
    for entry in result["query_results"]:
        if entry["status"] == "error":
            failures["query:" + re.sub(r"[^A-Za-z0-9_]", "", str(entry.get("reason","UNKNOWN")))[:60]] += 1
    for entry in result["errors"]:
        failures["source:" + re.sub(r"[^A-Za-z0-9_]", "", str(entry.get("error","UNKNOWN")))[:60]] += 1
    if result.get("rate_limited"):
        failures["RATE_LIMITED"] += 1
    if result["status"] != "ok" and not failures:
        failures["PROVIDER_INCOMPLETE"] += 1
    if len(result["sources"]) > 8:
        failures["SOURCE_COVERAGE_DEFERRED"] += 1
    for source in ([] if result.get("rate_limited") else result["sources"][:8]):
        try:
            urls.update(parsed_feeds[source["url"]])
        except Exception as exc:
            failures["feed:" + error_reason(exc)] += 1
    return observation(urls, failures, result["queries_checked"] + len(parsed_feeds))


def youtube(index):
    """Match public search hints to catalogue names, never import watch URLs."""
    from v2.stage1_metadata_refresh import normalized_label
    hints=set()
    failures=Counter()
    queries=("TRT resmi canlı yayın","Türkiye resmi TV canlı yayın","KKTC resmi canlı TV","Azərbaycan rəsmi canlı TV","Türkmenistan TV","Қазақстан TV","O‘zbekiston TV","Кыргызстан TV")
    for q in queries:
        try:
            rows,error=search(q)
        except Exception as exc:
            failures[error_reason(exc)]+=1
            continue
        if error:
            failures["SEARCH_INCOMPLETE"]+=1
            continue
        for row in rows:
            hints.add(normalized_label(row.get("channel","")))
    urls=set()
    for url,claims in index[1].items():
        if len(claims)!=1:
            continue
        cid,_=next(iter(claims))
        channels=index[0].get(cid,[])
        if len(channels)==1 and target_channel(channels[0]) and normalized_label(channels[0].get("name","")) in hints:
            urls.add(url)
    return observation(urls,failures,len(queries))

OFFICIAL_PUBLISHER_PAGE_UPDATES = {
    "https://www.tgrthaber.com.tr/": "https://www.tgrthaber.com/",
}


def official_publisher_pages(index):
    """Index existing publisher pages without issuing any network requests."""
    pages = defaultdict(list)
    from v2.owner_metadata_filter import excluded_metadata
    for url, claims in index[1].items():
        if len(claims) != 1:
            continue
        cid, _ = next(iter(claims))
        rows = index[0].get(cid, [])
        if len(rows) != 1 or not target_channel(rows[0]) or rows[0].get("closed") or rows[0].get("is_nsfw") or excluded_metadata(rows[0]):
            continue
        match = directory_match({"url":url,"tvg_id":""}, index)
        if not match:
            continue
        _, site, labels, _ = match
        if site in index[1] or not public_asset(site) or re.search(r"(?i)\.(m3u8?|mpd|ts|mp4|mkv|aac|mp3)(?:$|/)", urlsplit(site).path):
            continue
        site = OFFICIAL_PUBLISHER_PAGE_UPDATES.get(site, site)
        if site not in index[1]:
            pages[site].append((url, labels))
    return pages


def official_tv(index):
    """Observe bounded publisher HTML only; never request a candidate stream."""
    pages = official_publisher_pages(index)
    confirmed = set()
    attempted = 0
    failed = 0
    retries = 0
    failures = Counter()
    failed_pages = []
    cooldown = {}
    cooldown_deferred = 0
    for site, candidates in sorted(pages.items())[:200]:
        publisher = urlsplit(site).hostname.removeprefix("www.")
        if cooldown.get(publisher, 0) > time.monotonic():
            cooldown_deferred += 1
            continue
        attempted += 1
        for attempt in range(2):
            conn = None
            try:
                current = site
                for hop in range(4):
                    if current in index[1] or not public_asset(current) or re.search(r"(?i)\.(m3u8?|mpd|ts|mp4|mkv|aac|mp3)(?:$|/)", urlsplit(current).path):
                        raise ValueError("Unsafe publisher redirect")
                    scheme, host, port, ip, path = vetted_target(current)
                    if scheme != "https" or port != 443:
                        raise ValueError("Unsafe publisher transport")
                    conn = PinnedHTTPS(host, port, ip, 6)
                    conn.request("GET", path, headers={"Accept":"text/html, application/xhtml+xml",
                                 "Accept-Encoding":"identity","User-Agent":"MADSC55-TV-V2-Metadata/1.0"})
                    res = conn.getresponse()
                    if res.status not in (301,302,303,307,308):
                        break
                    location = res.getheader("Location")
                    conn.close()
                    conn = None
                    if not location or hop == 3:
                        raise ValueError("PUBLISHER_REDIRECT_LIMIT")
                    next_url = urljoin(current, location)
                    # Only the original publisher host or its www alias.
                    if (urlsplit(next_url).hostname or "").removeprefix("www.") != (urlsplit(site).hostname or "").removeprefix("www."):
                        raise ValueError("PUBLISHER_CROSS_HOST_REDIRECT")
                    current = next_url
                if res.status in (403, 429, 503):
                    delay = _retry_after_seconds(res.getheader("Retry-After"))
                    if res.status in (403, 429) or delay is not None:
                        # Keep this publisher idle and continue with other hosts.
                        # Very long waits need only last until the end of this run.
                        wait = max(1, delay if delay is not None else 60)
                        cooldown[publisher] = time.monotonic() + min(wait, 86400)
                        failed += 1
                        reason = f"API_HTTP_{res.status}"
                        failures[reason] += 1
                        failed_pages.append({"host": publisher, "page_sha256": sha256(site.encode()).hexdigest(),
                                             "reason": reason})
                        break
                kind = res.getheader("Content-Type","").split(";",1)[0].strip().lower()
                if res.status != 200 or kind not in ("text/html","application/xhtml+xml") or res.getheader("Content-Encoding","identity").lower() != "identity":
                    raise ValueError("API_HTTP_" + str(res.status) if res.status != 200 else "PUBLISHER_HTML_UNAVAILABLE")
                length = res.getheader("Content-Length")
                if length is not None and (not length.isdecimal() or len(length) > 10 or int(length) > 2_000_000):
                    raise ValueError("PUBLISHER_LENGTH_INVALID")
                data = res.read(2_000_001)
                if not data or len(data) > 2_000_000:
                    raise ValueError("PUBLISHER_BODY_LIMIT")
                if length is not None and len(data) != int(length):
                    raise ValueError("PUBLISHER_BODY_INCOMPLETE")
                page = PublisherPage(current)
                # Honor an explicitly declared, bounded HTML charset; do not
                # guess encodings or replace invalid bytes in identity evidence.
                content_type = res.getheader("Content-Type", "")
                charset = re.search(r'(?i)\bcharset\s*=\s*["\']?([a-z0-9_-]+)', content_type)
                if charset is None:
                    # HTML may declare its encoding in the document head rather
                    # than the HTTP header. Inspect only the bounded initial bytes.
                    for tag in re.findall(rb"(?is)<meta\b[^>]{0,512}>", data[:1024]):
                        declared = re.search(rb"""(?i)\bcharset\s*=\s*["']?([a-z0-9_-]+)""", tag)
                        if declared:
                            charset = declared
                            break
                encoding = charset.group(1).lower() if charset else "utf-8"
                if isinstance(encoding, bytes):
                    encoding = encoding.decode("ascii")
                if encoding not in {"utf-8", "utf8", "windows-1254", "iso-8859-9",
                                    "windows-1251", "windows-1252", "iso-8859-1"}:
                    raise ValueError("PUBLISHER_CHARSET_UNSUPPORTED")
                page.feed(data.decode(encoding, errors="strict"))
                observed = {normalized_label(v) for v in page.labels}
                for url, labels in candidates:
                    if url in page.streams and observed.intersection(normalized_label(v) for v in labels):
                        confirmed.add(url)
                break
            except Exception as exc:
                reason = metadata_failure_reason(exc) if isinstance(exc, SafeFetchError) else error_reason(exc)
                # Retry only temporary transport or upstream gateway failures.
                # Never retry forbidden hosts, TLS verification, 403 or rate limits.
                if attempt == 0 and reason in {"TimeoutError", "ConnectionResetError",
                                              "API_HTTP_502", "API_HTTP_503", "API_HTTP_504",
                                              "API_HTTP_521", "DNS_UNVERIFIED", "PUBLISHER_BODY_INCOMPLETE", "IncompleteRead"}:
                    retries += 1
                    continue
                failed += 1
                failures[reason] += 1
                failed_pages.append({"host": publisher, "page_sha256": sha256(site.encode()).hexdigest(),
                                     "reason": reason})
                break
            finally:
                if conn is not None:
                    conn.close()
    deferred = max(0, len(pages) - 200) + cooldown_deferred
    return confirmed, {"status":"OBSERVED" if attempted and not failed and not deferred else "INCOMPLETE",
                       "pages_attempted":attempted,"pages_failed":failed,"transient_retries":retries,
                       "errors":dict(failures),"failed_pages":failed_pages,"pages_deferred":deferred,
                       "publisher_cooldown_deferred":cooldown_deferred}



# Fixed public catalogue list documents, not arbitrary discovered stream URLs.
PUBLIC_LIST_DOCUMENTS = (
    "https://iptv-org.github.io/iptv/countries/tr.m3u",
    "https://iptv-org.github.io/iptv/countries/az.m3u",
    "https://iptv-org.github.io/iptv/countries/tm.m3u",
    "https://iptv-org.github.io/iptv/countries/kz.m3u",
    "https://iptv-org.github.io/iptv/countries/uz.m3u",
    "https://iptv-org.github.io/iptv/countries/kg.m3u",
    "https://iptv-org.github.io/iptv/languages/tur.m3u",
)
# CY-NORTH has no assumed country-list path; catalogue and other providers
# remain responsible until an authorized document is independently verified.
METADATA_PROVIDERS = PROVIDERS | {"public_lists"}

FREE_TV_TURKEY = "https://raw.githubusercontent.com/Free-TV/IPTV/master/lists/turkey.md"


FREE_TV_MIRRORS = (
    "https://cdn.jsdelivr.net/gh/Free-TV/IPTV@master/lists/turkey.md",
    "https://cdn.statically.io/gh/Free-TV/IPTV@master/lists/turkey.md",
)


def free_tv_mirror_receipts(source_digest, stream_index):
    """Compare mirrors to this run's canonical document without consuming mirror links."""
    from hashlib import sha256
    reports = []
    for source in FREE_TV_MIRRORS:
        report = {"source": source, "requested": False}
        if source in stream_index:
            report["status"] = "SOURCE_IS_STREAM"
        else:
            report["requested"] = True
            try:
                digest = sha256(fetch(source, 500_000, 8)).hexdigest()
                report.update(sha256=digest, status="MATCH" if digest == source_digest else "DIFFERENT")
            except Exception as exc:
                report.update(status="INCOMPLETE", error=error_reason(exc))
        reports.append(report)
    return reports


def free_tv_turkey(index, feed_metadata):
    """Read the publisher's active table links without following them."""
    from hashlib import sha256
    from v2.owner_metadata_filter import excluded_metadata
    if FREE_TV_TURKEY in index[1]:
        raise ValueError("SOURCE_IS_STREAM")
    raw = fetch(FREE_TV_TURKEY, 500_000, 8)
    urls = set()
    active_rows = 0
    table = False
    for line in raw.decode("utf-8-sig").splitlines():
        if not line.startswith("|"):
            table = False
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if cells[:1] == ["#"]:
            table = cells[:5] == ["#", "Channel", "Link", "Logo", "EPG id"]
            continue
        if not table or len(cells) < 3 or not cells[0].isdecimal():
            continue
        link = re.fullmatch(r"\[>\]\((https?://[^\s()]+)\)", cells[2])
        if not link:
            continue
        active_rows += 1
        url = link.group(1)
        claims = index[1].get(url, ())
        if len(claims) != 1 or excluded_metadata({"name": cells[1]}):
            continue
        cid, _ = next(iter(claims))
        if len(cells) >= 5 and cells[4] and cells[4] != cid:
            continue
        # The Turkey table includes services broadcasting in other languages.
        feed = (feed_metadata or {}).get(url, {})
        languages = feed.get("languages")
        if only_target_languages(languages, TURKISH_LANGUAGES) and not excluded_metadata(feed):
            urls.add(url)
    digest = sha256(raw).hexdigest()
    mirrors = free_tv_mirror_receipts(digest, index[1]) if active_rows else []
    return urls, {"status": "OBSERVED" if active_rows else "INCOMPLETE",
                  "source": FREE_TV_TURKEY, "sha256": digest, "mirrors": mirrors,
                  "active_rows": active_rows,
                  "requests_attempted": 1 + sum(row["requested"] for row in mirrors)}


UZUNMUHALEFET_LIST = "https://streams.uzunmuhalefet.com/lists/tr.m3u"


def uzunmuhalefet_receipt(index):
    """Observe the credited metadata document. Publication rights remain under review."""
    from hashlib import sha256
    from v2.owner_metadata_filter import excluded_record
    source = UZUNMUHALEFET_LIST
    report = {"source": source, "attribution": "UzunMuhalefet/Legal-IPTV",
              "publication_review": "PENDING", "status": "INCOMPLETE", "requests_attempted": 0}
    if source in index[1]:
        return set(), {**report, "error": "SOURCE_IS_STREAM"}
    try:
        report["requests_attempted"] = 1
        raw = fetch(source, 2_000_000, 8)
        text = raw.decode("utf-8-sig")
        if not text.lstrip().startswith("#EXTM3U") or re.search(r"(?im)^#EXT-X-", text):
            raise ValueError("NOT_CHANNEL_LIST")
        records = re.split(r"(?m)(?=^#EXTINF:)", text)[1:]
        if not records:
            raise ValueError("EMPTY_CHANNEL_LIST")
        urls = {row["url"] for block in records if not excluded_record(block.encode())
                for row in entries("#EXTM3U\n" + block)}
        report.update(status="OBSERVED", sha256=sha256(raw).hexdigest(),
                      rows=len(records), unique_catalogue_urls=sum(len(index[1].get(url, ())) == 1 for url in urls))
    except Exception as exc:
        report["error"] = error_reason(exc)
    return set(), report


def public_lists(index):
    from hashlib import sha256
    from v2.owner_metadata_filter import excluded_record
    urls, failures, attempted, documents = set(), Counter(), 0, []
    for source in PUBLIC_LIST_DOCUMENTS:
        if source in index[1]:
            failures["SOURCE_IS_STREAM"] += 1
            continue
        attempted += 1
        try:
            raw = fetch(source, 2_000_000, 8)
            text = raw.decode("utf-8-sig")
            if not text.lstrip().startswith("#EXTM3U") or re.search(r"(?im)^#EXT-X-", text):
                raise ValueError("NOT_CHANNEL_LIST")
            # A document can carry per-entry radio/DRM flags absent from the catalogue.
            accepted = set()
            for block in re.split(r"(?m)(?=^#EXTINF:)", text)[1:]:
                if excluded_record(block.encode()):
                    continue
                accepted.update(row["url"] for row in entries("#EXTM3U\n" + block))
            urls.update(accepted)
            documents.append({"source": source, "sha256": sha256(raw).hexdigest(),
                              "candidate_count": len(accepted)})
        except Exception as exc:
            failures[error_reason(exc)] += 1
            if error_reason(exc) in {"ASSET_HTTP_429", "ASSET_HTTP_403"}:
                break
    _, details = observation(urls, failures, attempted)
    details["documents"] = documents
    details["documents_configured"] = len(PUBLIC_LIST_DOCUMENTS)
    if attempted != len(PUBLIC_LIST_DOCUMENTS):
        details["status"] = "INCOMPLETE"
    return urls, details

def collect(index, adapters=None, *, blocked=None, excluded_urls=None, feed_metadata=None):
    from v2.owner_metadata_filter import eligible_catalogue_channel, excluded_metadata, valid_stream_url
    from v2.shared_url_identity import normalized_url, url_hashes
    from hashlib import sha256
    blocked = set(blocked or ())
    excluded_urls = {normalized_url(url) for url in (excluded_urls or ())}
    from v2.public_project_metadata import search_projects
    if adapters is None:
        adapters = {"github":github,"gist":gist,"gitlab":lambda:federated("gitlab"),"codeberg":lambda:federated("codeberg"),"youtube":lambda:youtube(index),"official_tv":lambda:official_tv(index),"public_lists":lambda:public_lists(index),"free_tv":lambda:free_tv_turkey(index, feed_metadata),"uzunmuhalefet":lambda:uzunmuhalefet_receipt(index),"public_projects":search_projects}
    if set(adapters) not in (PROVIDERS, METADATA_PROVIDERS, METADATA_PROVIDERS | {"free_tv"}, METADATA_PROVIDERS | {"free_tv", "uzunmuhalefet"}, METADATA_PROVIDERS | {"free_tv", "uzunmuhalefet", "public_projects"}):
        raise ValueError("Required metadata providers missing")
    sources=defaultdict(set)
    by_identity = {}
    status={}
    for name in sorted(adapters):
        try:
            observation=adapters[name]()
            if (isinstance(observation, tuple) and len(observation) == 2
                    and isinstance(observation[1], dict)):
                urls, details = observation
            else:
                urls, details = observation, {"status": "OBSERVED"}
            if isinstance(urls, (str, bytes, dict)):
                raise TypeError("Provider results must be an iterable of URLs")
            review=set()
            accepted_urls = set()
            invalid_urls = 0
            for url in urls:
                if not valid_stream_url(url):
                    invalid_urls += 1
                    continue
                identity = normalized_url(url)
                if identity is None or identity in excluded_urls or url_hashes(url) & blocked:
                    continue
                channel = eligible_catalogue_channel(index, url)
                if channel is None:
                    continue
                feed = (feed_metadata or {}).get(url, {})
                if excluded_metadata(feed) or feed.get("ambiguous_catalogue_feed"):
                    continue
                if not target_stream(channel, url, feed_metadata):
                    if diaspora_hint(channel):
                        review.add(sha256(url.encode()).hexdigest())
                    continue
                accepted_urls.add(url)
            status[name]={**details,"target_hints":len(accepted_urls),
                          "invalid_url_rows":invalid_urls,
                          "diaspora_review_count":len(review),
                          "diaspora_review_url_sha256":sorted(review)[:200],
                          "diaspora_review_deferred":max(0,len(review)-200)}
            # Publish this provider's contribution only after it has returned
            # a complete iterable and a receipt. A generator that raises
            # midway must not leave candidate identities or provenance behind.
            for url in sorted(accepted_urls):
                sources[by_identity.setdefault(normalized_url(url), url)].add(name)
        except Exception as exc:
            status[name]={"status":"INCOMPLETE","error":error_reason(exc)}
    # Prioritize candidates seen outside the official catalogue, then by corroboration.
    ordered=sorted(sources,key=lambda u:(len(sources[u]-{"official_tv"})==0,-len(sources[u]),u))
    return [(u,sorted(sources[u])) for u in ordered],status
