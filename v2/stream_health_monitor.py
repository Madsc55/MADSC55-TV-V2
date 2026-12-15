#!/usr/bin/env python3
"""Read-only stream health monitor for the main playlist.

* Reads MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 and never writes to it; the
  SHA-256 of the file is compared before and after every run (exit code 3 if it
  changed).
* Classifies every tested record as OK / DEAD / UNCERTAIN.
  Only DEAD can ever become a move candidate.  401/403/429/451, SSL errors,
  timeouts, 5xx and any other ambiguous failure are UNCERTAIN.
* Keeps a per-day history (one entry per calendar day and URL) in a JSON file
  that must stay outside git (default: local_reports/, excluded through
  .git/info/exclude).  A record becomes a candidate after the same clear
  failure on at least ``--candidate-days`` distinct days in a row.
* Reports and history contain hosts only, never full URLs or URL paths.

Nothing here moves records.  Moving is a separate, manually approved step.

Usage: python -X utf8 v2/stream_health_monitor.py [--limit N] [--retry-wait 30]
"""
import argparse
import collections
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAYLIST = os.path.join(ROOT, "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8")
REPORT_DIR = os.path.join(ROOT, "local_reports")
HISTORY = os.path.join(REPORT_DIR, "stream_health_history.json")

DEFAULT_CATEGORIES = ["🇹🇷 ULUSAL-HEPSİ", "⭐ FAVORİLER", "📺 HABER", "📍 YEREL",
                      "🧸 ÇOCUK", "⚽️ SPOR", "🎬 SİNEMA", "🎧 MÜZİK"]
NOT_WORKING_PREFIX = "⚠️ ÇALIŞMAYANLAR"
MAX_CONC = 10          # hard upper bound, also for --max-conc
PER_HOST = 3
CONNECT_T, READ_T = 8, 12
ATTEMPT_DEADLINE = 45
UA = "Mozilla/5.0 (compatible; stream-health-monitor)"
HISTORY_DAYS = 90
URL_RE = re.compile(r"https?://\S+")

OK, DEAD, UNCERTAIN = "OK", "DEAD", "UNCERTAIN"


# --------------------------------------------------------------------------
# Classification (pure functions, no network)
# --------------------------------------------------------------------------
def result(cls, reason):
    return {"cls": cls, "reason": reason}


def classify_http(code):
    """Classification of a bad HTTP status; None for a usable status."""
    if code in (404, 410):
        return result(DEAD, f"http_{code}")
    if code in (401, 403, 429, 451):
        return result(UNCERTAIN, f"http_{code}")      # may be IP/region/rate related
    if code >= 400:
        return result(UNCERTAIN, f"http_{code}")      # ambiguous: never a candidate
    return None


def classify_exception(exc):
    """Map a requests/socket exception to a result without importing requests."""
    names = {c.__name__ for c in type(exc).__mro__}
    low = str(exc).lower()
    if "SSLError" in names:
        return result(UNCERTAIN, "ssl_error")
    if names & {"ConnectTimeout", "ReadTimeout", "Timeout", "TimeoutError", "timeout"}:
        return result(UNCERTAIN, "timeout")
    if "TooManyRedirects" in names:
        return result(DEAD, "redirect_loop")
    if "ConnectionError" in names or "OSError" in names:
        if any(s in low for s in ("name or service", "getaddrinfo", "nodename", "11001", "11004")):
            return result(DEAD, "dns_error")
        if "refused" in low or "10061" in low:
            return result(DEAD, "connection_refused")
        if "reset" in low or "aborted" in low or "10054" in low:
            return result(UNCERTAIN, "connection_reset")
        if "timed out" in low or "10060" in low:
            return result(UNCERTAIN, "timeout")
        return result(UNCERTAIN, "connection_error")
    return result(UNCERTAIN, "request_error")


def looks_like_html(data):
    head = data[:200].lstrip(b"\xef\xbb\xbf \r\n\t").lower()
    return head.startswith((b"<!doc", b"<html")) or head.startswith(b"<")


def manifest_segments(text):
    return [l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]


def final_of(attempts):
    """Combine the attempts of one run: any OK wins, all DEAD with the same
    reason is DEAD, everything else is UNCERTAIN."""
    if any(a["cls"] == OK for a in attempts):
        return [a for a in attempts if a["cls"] == OK][-1]
    if attempts and all(a["cls"] == DEAD for a in attempts):
        reasons = {a["reason"] for a in attempts}
        return attempts[-1] if len(reasons) == 1 else result(UNCERTAIN, "inconsistent_dead")
    others = [a for a in attempts if a["cls"] != DEAD] or attempts
    return others[-1] if others else result(UNCERTAIN, "no_attempt")


# --------------------------------------------------------------------------
# One probe.  `get(url, deadline, cap)` -> (status, final_url, data) is injected
# so the whole flow can be tested offline.
# --------------------------------------------------------------------------
def requests_get(url, deadline, cap):
    import requests
    with requests.Session() as sess:
        r = sess.get(url, stream=True, timeout=(CONNECT_T, READ_T), allow_redirects=True,
                     headers={"User-Agent": UA})
        try:
            if r.status_code >= 400:
                return r.status_code, r.url, b""
            buf = bytearray()
            for chunk in r.iter_content(8192):
                buf += chunk
                if len(buf) >= cap or time.time() > deadline:
                    break
            return r.status_code, r.url, bytes(buf)
        finally:
            r.close()


def ffprobe_kinds(data):
    """Stream kinds found in `data`; None when ffprobe is unavailable."""
    import shutil
    exe = shutil.which("ffprobe")
    if not exe:
        return None
    fd, path = tempfile.mkstemp(suffix=".bin")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        out = subprocess.run([exe, "-v", "error", "-show_entries", "stream=codec_type",
                              "-of", "csv=p=0", path], capture_output=True, text=True, timeout=25)
        return {x.strip() for x in out.stdout.split() if x.strip()}
    except Exception:
        return None
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def check_once(url, get=requests_get, probe=ffprobe_kinds, clock=time.time):
    host = (urlparse(url).hostname or "")
    if any(h in host for h in ("youtube.com", "youtu.be")):
        return result(UNCERTAIN, "not_testable")
    deadline = clock() + ATTEMPT_DEADLINE
    try:
        status, final, data = get(url, deadline, 600_000)
        bad = classify_http(status)
        if bad:
            return bad
        if not data:
            return result(DEAD, "empty_body")
        head = data[:2000].lstrip(b"\xef\xbb\xbf \r\n\t")
        if head.startswith(b"#EXTM3U"):
            text = data.decode("utf-8", "replace")
            if "#EXT-X-STREAM-INF" in text:
                lines = text.splitlines()
                variants = []
                for i, l in enumerate(lines):
                    if l.startswith("#EXT-X-STREAM-INF"):
                        for nxt in lines[i + 1:]:
                            if nxt.strip() and not nxt.startswith("#"):
                                variants.append(urljoin(final, nxt.strip()))
                                break
                if not variants:
                    return result(DEAD, "empty_manifest")
                vstatus, vfinal, vdata = get(variants[0], deadline, 600_000)
                vbad = classify_http(vstatus)
                if vbad:
                    return result(DEAD, "variant_error") if vbad["cls"] == DEAD else vbad
                if not vdata or not vdata.lstrip().startswith(b"#EXTM3U"):
                    return result(DEAD, "invalid_variant_manifest")
                return check_media(get, probe, vfinal, vdata.decode("utf-8", "replace"), deadline)
            return check_media(get, probe, final, text, deadline)
        if looks_like_html(head):
            return result(DEAD, "not_media_html")
        kinds = probe(data)
        if kinds is None:
            return result(UNCERTAIN, "ffprobe_unavailable")
        return result(OK, "ok_direct") if kinds else result(UNCERTAIN, "direct_no_streams")
    except Exception as e:                      # network errors, timeouts, anything unexpected
        return classify_exception(e)


def check_media(get, probe, murl, text, deadline):
    segs = manifest_segments(text)
    if not segs:
        return result(DEAD, "empty_manifest")
    seg = segs[0] if "#EXT-X-ENDLIST" in text else segs[-1]
    status, _final, data = get(urljoin(murl, seg), deadline, 1_000_000)
    bad = classify_http(status)
    if bad:
        return result(DEAD, "segment_error") if bad["cls"] == DEAD else bad
    if not data:
        return result(DEAD, "segment_empty")
    if looks_like_html(data):
        return result(DEAD, "segment_is_html")
    kinds = probe(data)
    if kinds is None:
        return result(UNCERTAIN, "ffprobe_unavailable")
    if kinds:
        return result(OK, "ok")
    if "#EXT-X-KEY:METHOD=AES-128" in text:
        return result(OK, "ok_encrypted")
    return result(UNCERTAIN, "ffprobe_no_streams")


# --------------------------------------------------------------------------
# History: one entry per URL key and calendar day
# --------------------------------------------------------------------------
def url_key(url):
    return hashlib.sha1(url.encode()).hexdigest()[:16]


def host_of(url):
    return urlparse(url).hostname or ""


def record_day(history, key, host, day, res):
    """Store `res` for `day`; a later run on the same day replaces the entry."""
    rec = history.setdefault("records", {}).setdefault(key, {"host": host, "days": {}})
    rec["host"] = host
    rec["days"][day] = {"cls": res["cls"], "reason": res["reason"]}


def prune(history, today, keep_days=HISTORY_DAYS):
    cutoff = (datetime.date.fromisoformat(today) - datetime.timedelta(days=keep_days)).isoformat()
    for key in list(history.get("records", {})):
        days = history["records"][key]["days"]
        for d in [d for d in days if d < cutoff]:
            del days[d]
        if not days:
            del history["records"][key]


def streak(days, cls):
    """Number of consecutive recorded days, newest first, with the same `cls`
    and (for DEAD) the same reason as the newest entry.  A different result in
    between, including UNCERTAIN, resets the streak.  Days are run days, so
    gaps between runs do not matter but each day counts once."""
    ordered = sorted(days)
    if not ordered or days[ordered[-1]]["cls"] != cls:
        return 0
    reason = days[ordered[-1]]["reason"]
    n = 0
    for d in reversed(ordered):
        e = days[d]
        if e["cls"] != cls or (cls == DEAD and e["reason"] != reason):
            break
        n += 1
    return n


# --------------------------------------------------------------------------
# Playlist (read only)
# --------------------------------------------------------------------------
def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def parse_playlist(path):
    with open(path, "rb") as f:
        lines = f.read().decode("utf-8").replace("\r\n", "\n").split("\n")
    recs = []
    for i, l in enumerate(lines):
        if not l.startswith("#EXTINF"):
            continue
        g = re.search(r'group-title="([^"]*)"', l)
        tid = re.search(r'tvg-id="([^"]*)"', l)
        recs.append({"line": i + 1, "group": g.group(1) if g else "",
                     "tvg_id": tid.group(1) if tid else "",
                     "name": l.rsplit(",", 1)[-1].strip(),
                     "url": lines[i + 1].strip() if i + 1 < len(lines) else ""})
    return recs


def norm_name(n):
    n = n.upper().replace("İ", "I")
    n = re.sub(r"\([^)]*\)", " ", n)
    n = re.sub(r"\b(\d{3,4}P|4K|8K|UHD|FHD|QHD|HD|SD|HEVC|H265|H264|YEDEK\w*|BACKUP\w*)\b", " ", n)
    return re.sub(r"\s+", " ", n).strip()


def channel_key(rec):
    return rec["tvg_id"] or norm_name(rec["name"])


def in_categories(group, prefixes):
    return any(group.startswith(p) for p in prefixes)


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------
def build_report(records, today_results, history, today, *, candidate_days=3, rollback_days=3):
    """records: scoped playlist records; today_results: {url_key: result}.
    Pure function of its inputs."""
    rank = collections.Counter()
    rows = []
    for r in records:
        rank[r["group"]] += 1
        key = url_key(r["url"])
        res = today_results.get(key)
        days = history.get("records", {}).get(key, {}).get("days", {})
        not_working = r["group"].startswith(NOT_WORKING_PREFIX)
        rows.append({
            "channel": r["name"], "category": r["group"], "rank": rank[r["group"]],
            "line": r["line"], "host": host_of(r["url"]),
            "result": res["cls"] if res else "UNTESTED", "reason": res["reason"] if res else "",
            "dead_streak_days": streak(days, DEAD), "ok_streak_days": streak(days, OK),
            "in_not_working": not_working, "_ck": channel_key(r), "_key": key,
        })
    ok_by_channel = collections.defaultdict(set)
    for x in rows:
        if x["result"] == OK and not x["in_not_working"]:
            ok_by_channel[x["_ck"]].add(x["_key"])
    for x in rows:
        others = ok_by_channel.get(x["_ck"], set()) - {x["_key"]}
        x["has_other_working_record"] = bool(others)
        x["candidate"] = (not x["in_not_working"] and x["result"] == DEAD
                          and x["dead_streak_days"] >= candidate_days)
        x["rollback_candidate"] = (x["in_not_working"] and x["result"] == OK
                                   and x["ok_streak_days"] >= rollback_days)
    candidates = [x for x in rows if x["candidate"]]
    rollbacks = [x for x in rows if x["rollback_candidate"]]
    for x in rows:
        del x["_ck"], x["_key"]
    summary = collections.Counter(x["result"] for x in rows)
    return {
        "date": today, "candidate_days_required": candidate_days,
        "rollback_days_required": rollback_days,
        "summary": {"records": len(rows), **dict(summary),
                    "candidates": len(candidates), "rollback_candidates": len(rollbacks)},
        "candidates": candidates, "rollback_candidates": rollbacks, "records": rows,
    }


# --------------------------------------------------------------------------
# Output safety
# --------------------------------------------------------------------------
def git_ignored(path, root=ROOT):
    return subprocess.run(["git", "-C", root, "check-ignore", "-q", path],
                          capture_output=True).returncode == 0


def ensure_untracked_output(path, root=ROOT, check=git_ignored):
    """Refuse to write history/reports inside the repository unless git ignores
    the path (local_reports/ is excluded through .git/info/exclude)."""
    ap, rt = os.path.abspath(path), os.path.abspath(root)
    try:
        inside = os.path.commonpath([ap, rt]) == rt
    except ValueError:                           # different drive: outside the repo
        inside = False
    if inside and not check(ap):
        raise SystemExit(f"refusing to write inside the repository, path is not git-ignored: {path}")


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)


def load_history(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"version": 1, "records": {}}


# --------------------------------------------------------------------------
# Run
# --------------------------------------------------------------------------
def run_checks(urls, attempts, retry_wait, max_conc, check=check_once, sleep=time.sleep):
    """Test each URL; failed ones are retried (attempts-1 more times)."""
    conc = max(1, min(int(max_conc), MAX_CONC))
    host_sem = collections.defaultdict(lambda: threading.Semaphore(PER_HOST))
    out = {u: [] for u in urls}

    def work(u):
        with host_sem[host_of(u)]:
            out[u].append(check(u))

    todo = list(urls)
    for n in range(attempts):
        if not todo:
            break
        if n:
            sleep(retry_wait)
        with ThreadPoolExecutor(conc) as ex:
            list(ex.map(work, todo))
        todo = [u for u in todo if not any(a["cls"] == OK for a in out[u])]
    return {u: final_of(a) for u, a in out.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--playlist", default=PLAYLIST)
    ap.add_argument("--history", default=HISTORY)
    ap.add_argument("--report-dir", default=REPORT_DIR)
    ap.add_argument("--category", action="append", help="category prefix to test (repeatable); default: 8 priority categories")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--attempts", type=int, default=3)
    ap.add_argument("--retry-wait", type=int, default=30)
    ap.add_argument("--max-conc", type=int, default=MAX_CONC)
    ap.add_argument("--candidate-days", type=int, default=3)
    ap.add_argument("--rollback-days", type=int, default=3)
    ap.add_argument("--date", default=None, help="YYYY-MM-DD, default today")
    a = ap.parse_args(argv)

    if not os.path.isfile(a.playlist):
        print("ERROR: playlist not found", file=sys.stderr)
        return 2
    today = a.date or datetime.date.today().isoformat()
    datetime.date.fromisoformat(today)
    ensure_untracked_output(a.history)
    ensure_untracked_output(a.report_dir)

    before = sha256_file(a.playlist)
    prefixes = (a.category or DEFAULT_CATEGORIES) + [NOT_WORKING_PREFIX]
    records = [r for r in parse_playlist(a.playlist) if in_categories(r["group"], prefixes)]
    if a.limit:
        records = records[:a.limit]
    urls = list(dict.fromkeys(r["url"] for r in records if r["url"]))
    print(f"records={len(records)} unique_urls={len(urls)} date={today}", flush=True)

    finals = run_checks(urls, max(1, a.attempts), a.retry_wait, a.max_conc)
    history = load_history(a.history)
    today_results = {}
    for u, res in finals.items():
        today_results[url_key(u)] = res
        record_day(history, url_key(u), host_of(u), today, res)
    prune(history, today)
    report = build_report(records, today_results, history, today,
                          candidate_days=a.candidate_days, rollback_days=a.rollback_days)

    after = sha256_file(a.playlist)
    report["playlist_sha256_before"], report["playlist_sha256_after"] = before, after
    if before != after:
        print("CRITICAL: playlist changed during the run; nothing was saved", file=sys.stderr)
        return 3
    write_json(a.history, history)
    write_json(os.path.join(a.report_dir, f"stream_health_report_{today}.json"), report)
    print(json.dumps(report["summary"], ensure_ascii=False), "playlist unchanged:", after, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
