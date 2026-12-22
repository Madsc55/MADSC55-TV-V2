"""Read-only stream-health policy core. No fetch, workflow, PR or playlist writer.

A trusted future monitor supplies observations and a history receipt from verified
MAIN runs. A matching SHA proves integrity, not origin; the adapter must
authenticate the history origin and durable store before using it. This module
only produces dry-run reports and cannot enable publication.
"""
import datetime as dt
import hashlib
import ipaddress
import json
import re
import unicodedata

OK, DEAD, UNCERTAIN = "OK", "DEAD", "UNCERTAIN"
DEAD_REASONS = frozenset({"http_404", "http_410", "empty_manifest", "html_manifest"})
OK_REASONS = frozenset({"decoded_av"})
UNCERTAIN_REASONS = frozenset({
    "http_other", "dns", "connection", "ssl", "timeout", "ambiguous",
    "inconsistent", "invalid_manifest", "incomplete_sample", "unsupported",
})
ACTIVE = frozenset({"ULUSAL-HEPSI", "SINEMA", "HABER", "SPOR", "BELGESEL",
                    "COCUK", "MUZIK", "YEREL", "DINI", "YEDEKLER"})
FAVORITES = frozenset({"FAVORILER", "FAVORILER 1", "FAVORILER 2"})
QUARANTINE = "CALISMAYANLAR"
SHA = re.compile(r"[0-9a-f]{64}")
MAX_CANDIDATES = 10

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require_hash(value):
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise ValueError("Invalid SHA-256")
    return value

def day(value):
    if not isinstance(value, str):
        raise ValueError("Invalid calendar day")
    parsed = dt.date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Invalid calendar day")
    return parsed

def outcome(status, reason):
    allowed = {OK: OK_REASONS, DEAD: DEAD_REASONS, UNCERTAIN: UNCERTAIN_REASONS}
    if status not in allowed or reason not in allowed[status]:
        raise ValueError("Unapproved health classification")
    return {"status": status, "reason": reason}

def classify_http(status):
    if type(status) is not int:
        return outcome(UNCERTAIN, "ambiguous")
    if status in (404, 410):
        return outcome(DEAD, "http_" + str(status))
    return None if 200 <= status < 300 else outcome(UNCERTAIN, "http_other")

def classify_exception(kind):
    # The caller provides a typed category, never an exception message or URL.
    return outcome(UNCERTAIN, kind if kind in {"dns", "connection", "ssl", "timeout"} else "ambiguous")

def classify_manifest(body, *, manifest_expected, complete):
    # A truncated segment or arbitrary response is not a confirmed bad manifest.
    if not (manifest_expected is True and complete is True and isinstance(body, bytes)):
        return outcome(UNCERTAIN, "incomplete_sample")
    stripped = body.lstrip(b"\xef\xbb\xbf \t\r\n")
    if not stripped:
        return outcome(DEAD, "empty_manifest")
    if stripped[:64].lower().startswith((b"<!doctype html", b"<html")):
        return outcome(DEAD, "html_manifest")
    if not stripped.startswith(b"#EXTM3U"):
        return outcome(UNCERTAIN, "invalid_manifest")
    # A header or valid manifest alone is never evidence of decoded A/V.
    lines = stripped.splitlines()
    if not any(line.strip() and not line.lstrip().startswith(b"#") for line in lines[1:]):
        # LL-HLS and alternative playlists may carry media URIs in tags.
        if any(b"URI=" in line.upper() for line in lines[1:]):
            return outcome(UNCERTAIN, "unsupported")
        return outcome(DEAD, "empty_manifest")
    return outcome(UNCERTAIN, "incomplete_sample")

def validate_observation(item):
    if not isinstance(item, dict) or set(item) != {"status", "reason"}:
        raise ValueError("Invalid observation")
    return outcome(item["status"], item["reason"])

def aggregate(observations):
    items = [validate_observation(item) for item in observations]
    if not items:
        return outcome(UNCERTAIN, "incomplete_sample")
    if all(item["status"] == OK for item in items):
        return outcome(OK, "decoded_av")
    if all(item == items[0] for item in items):
        return items[0]  # Preserve a unanimous typed UNCERTAIN reason as well.
    return outcome(UNCERTAIN, "inconsistent")

def load_history(raw, expected_sha256):
    """Reject missing/corrupt/legacy history; no implicit empty-history fallback."""
    if not isinstance(raw, bytes) or digest(raw) != require_hash(expected_sha256):
        raise ValueError("History integrity mismatch")
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("Duplicate history key")
            out[key] = value
        return out
    doc = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(doc, dict) or set(doc) != {"version", "records"} or type(doc["version"]) is not int or doc["version"] != 1 or not isinstance(doc["records"], dict):
        raise ValueError("Invalid history schema")
    for identity, days in doc["records"].items():
        require_hash(identity)
        if not isinstance(days, dict):
            raise ValueError("Invalid history days")
        for date, observations in days.items():
            day(date)
            if not isinstance(observations, list) or not observations:
                raise ValueError("Missing daily observations")
            for item in observations:
                validate_observation(item)
    return doc

def append_observation(history, url_sha256, date, observation):
    """Append without pruning; repeated dates contribute at most one streak day."""
    require_hash(url_sha256)
    day(date)
    item = validate_observation(observation)
    history["records"].setdefault(url_sha256, {}).setdefault(date, []).append(item)

def streak(days, today, status):
    current = day(today)
    if any(day(date) > current for date in days):
        raise ValueError("Future history observation")
    newest = aggregate(days.get(today, []))
    if newest["status"] != status:
        return 0
    count = 0
    while current.isoformat() in days:
        value = aggregate(days[current.isoformat()])
        # Each DEAD day still requires unanimous same-reason root failures.
        # Different *confirmed* reasons on consecutive days do not reset a streak.
        if value["status"] != status:
            break
        count += 1
        if current == dt.date.min:
            break
        current -= dt.timedelta(days=1)
    return count

def category_key(value):
    fold = unicodedata.normalize("NFKD", value.upper().replace("İ", "I").replace("ı", "I"))
    fold = "".join(c for c in fold if not unicodedata.combining(c))
    return re.sub(r"\s*\([0-9]+\)\s*$", "", re.sub(r"^[^A-Z0-9]+", "", fold)).strip()

def safe_label(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 160 or any(ord(c) < 32 for c in value) or re.search(r"://|www\.|[\w.-]+/[^\s]", re.sub(r"\b(?:24/7|7/24)\b", "", value), re.I):
        raise ValueError("Unsafe report label")
    return value

def safe_host(value):
    if not isinstance(value, str) or not value or len(value) > 253:
        raise ValueError("Invalid host")
    try:
        ipaddress.ip_address(value)
    except ValueError:
        if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9.-]*[a-zA-Z0-9])?", value) or ".." in value:
            raise ValueError("Invalid host")
    return value.lower()

def dry_run_report(rows, *, today, playlist_sha256, history_raw, expected_history_sha256,
                   trusted_history=False):
    """Review candidates only; no command or publication token is ever produced.

    The caller must attest independent working-alternative evidence for each
    occurrence. Unverified identity/alternative is a manual decision, even
    with three consecutive clear failures. The default trust state is closed.
    """
    day(today)
    require_hash(playlist_sha256)
    history = load_history(history_raw, expected_history_sha256)
    candidates, restore, manual = [], [], []
    seen = set()
    for row in rows:
        record = require_hash(row["record_sha256"])
        identity = require_hash(row["url_sha256"])
        if record in seen:
            raise ValueError("Ambiguous repeated record identity")
        seen.add(record)
        group = safe_label(row["category"])
        key = category_key(group)
        if key not in ACTIVE | FAVORITES | {QUARANTINE}:
            continue
        label = safe_label(row["channel"])
        host = safe_host(row["host"])
        days = history["records"].get(identity, {})
        failures = streak(days, today, DEAD)
        recovered = streak(days, today, OK)
        if not trusted_history is True:
            continue
        item = {"record_sha256": record, "url_sha256": identity, "host": host,
                "channel": label, "category": group}
        if key == QUARANTINE and recovered >= 3:
            restore.append(dict(item, days=recovered, action="REPORT_ONLY"))
        elif key != QUARANTINE and failures >= 3:
            item.update(days=failures, reason=aggregate(days[today])["reason"],
                        has_other_working_record=row.get("alternative_verified") is True)
            if key in FAVORITES or row.get("alternative_verified") is not True:
                manual.append(dict(item, action="MANUAL_DECISION"))
            else:
                candidates.append(item)
    unusual = len(candidates) > MAX_CANDIDATES
    count = len(candidates)
    return {"version": 1, "date": today, "playlist_sha256": playlist_sha256,
            "history_sha256": expected_history_sha256,
            "trusted_history": trusted_history is True,
            "dry_run": True, "automatic_move_allowed": False, "automatic_merge_allowed": False,
            "unusual_candidate_count": unusual, "candidate_count": count,
            "candidates": [] if unusual else candidates,
            "restore_report": restore, "manual_decisions": manual,
            "warning": "Yurt dışı IP kısıtlaması olabilir; kesin cihaz kabulü gerekir."}
