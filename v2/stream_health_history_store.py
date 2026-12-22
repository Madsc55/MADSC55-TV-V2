"""Immutable daily diagnostic receipts on a dedicated, versioned S3 bucket.

No delete/overwrite or general listing operation. Each day is a separate signed object; no
expiry or pruning in this module. The 14-day evaluation window is not a storage
retention policy. The S3 credentials and HMAC key belong only to the archival
job, never to the network probe job. No candidate publication implemented.
"""
import datetime as dt
import hashlib
import hmac
import json
import re
from collections import Counter

from v2 import stream_health_monitor as policy

PREFIX = "madsc55-stream-health-v1"
REPO = "Madsc55/MADSC55-TV-V2"
MAX_RECEIPT = 8 * 1024 * 1024
REPORT_FIELDS = {"version","date","playlist_sha256","archive_complete","dry_run",
    "automatic_move_allowed","automatic_merge_allowed","scope_records","unique_urls",
    "skipped","status_counts","observations","records","candidate_count","candidate_generation","warning"}
ROW_FIELDS = {"position","category_position","record_sha256","url_sha256","host",
              "channel","category","alternative_verified"}
SOURCE_FIELDS = {"repository","ref","event","head_sha","run_id","run_attempt"}

def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",",":")).encode()

def strict_json(raw, *, limit=MAX_RECEIPT):
    def unique(pairs):
        obj={}
        for key,value in pairs:
            if key in obj:
                raise ValueError("Duplicate receipt key")
            obj[key]=value
        return obj
    if not isinstance(raw,bytes) or not 0<len(raw)<=limit:
        raise ValueError("Receipt bounds invalid")
    return json.loads(raw,object_pairs_hook=unique)

def validate_source(source):
    if (not isinstance(source,dict) or set(source)!=SOURCE_FIELDS
            or source["repository"]!=REPO or source["ref"]!="refs/heads/main"
            or source["event"] not in {"schedule","workflow_dispatch"}
            or not isinstance(source["head_sha"],str) or not re.fullmatch(r"[a-f0-9]{40}",source["head_sha"])
            or type(source["run_id"]) is not int or source["run_id"]<=0
            or type(source["run_attempt"]) is not int or source["run_attempt"]!=1):
        raise ValueError("Untrusted MAIN run receipt")

def validate_report(doc):
    if (not isinstance(doc,dict) or set(doc)!=REPORT_FIELDS or type(doc["version"]) is not int
            or doc["version"]!=1 or type(doc["archive_complete"]) is not bool
            or doc["dry_run"] is not True or doc["automatic_move_allowed"] is not False
            or doc["automatic_merge_allowed"] is not False or type(doc["candidate_count"]) is not int
            or doc["candidate_count"]!=0 or doc["candidate_generation"]!="DURABLE_HISTORY_REQUIRED"
            or doc["warning"]!="Yurt dışı IP kısıtlaması olabilir; kesin cihaz kabulü gerekir."):
        raise ValueError("Invalid daily diagnostic receipt")
    policy.day(doc["date"])
    policy.require_hash(doc["playlist_sha256"])
    counts=doc["skipped"]
    if (not isinstance(counts,dict) or any(k not in {"OUTSIDE_SCOPE","PROTECTED_OR_COMPLEX_RECORD",
            "EXPLICIT_NON_TARGET_METADATA","INVALID_OR_UNSAFE_RECORD","UNSUPPORTED_URL_FRAGMENT"} or type(v) is not int or v<0
            for k,v in counts.items())):
        raise ValueError("Invalid skipped counters")
    rows,obs=doc["records"],doc["observations"]
    if (not isinstance(rows,list) or not isinstance(obs,dict) or not 0<len(obs)<=3000
            or len(rows)>3000 or type(doc["scope_records"]) is not int or doc["scope_records"]!=len(rows)
            or type(doc["unique_urls"]) is not int or doc["unique_urls"]!=len(obs)):
        raise ValueError("Invalid diagnostic scope")
    ids=set()
    positions=set()
    for row in rows:
        if not isinstance(row,dict) or set(row)!=ROW_FIELDS or row["alternative_verified"] is not False:
            raise ValueError("Invalid occurrence")
        for field in ("position","category_position"):
            if type(row[field]) is not int or row[field]<=0:
                raise ValueError("Invalid occurrence position")
        if row["position"] in positions:
            raise ValueError("Duplicate position")
        positions.add(row["position"])
        policy.require_hash(row["record_sha256"])
        identity=policy.require_hash(row["url_sha256"])
        group=policy.category_key(policy.safe_label(row["category"]))
        if group not in policy.ACTIVE|policy.FAVORITES|{policy.QUARANTINE}:
            raise ValueError("Protected category")
        policy.safe_label(row["channel"])
        if identity not in obs or policy.safe_host(row["host"])!=obs[identity]["host"]:
            raise ValueError("Occurrence/observation mismatch")
        ids.add(identity)
    if ids!=set(obs):
        raise ValueError("Incomplete observation scope")
    statuses=Counter()
    for identity,item in obs.items():
        policy.require_hash(identity)
        if not isinstance(item,dict) or set(item)!={"host","samples","day_result"}:
            raise ValueError("Invalid observation fields")
        policy.safe_host(item["host"])
        samples=item["samples"]
        if not isinstance(samples,list) or not 1<=len(samples)<=3:
            raise ValueError("Invalid observation samples")
        result=policy.aggregate(samples)
        if result["status"]==policy.DEAD and len(samples)!=3:
            raise ValueError("Incomplete confirmed root failures")
        declared = policy.validate_observation(item["day_result"])
        # Existing signed v1 receipts collapsed unanimous UNCERTAIN samples
        # to "inconsistent". Verify that exact historical representation
        # without rewriting the receipt or accepting a status change.
        legacy_uncertain = (result["status"] == policy.UNCERTAIN
                            and declared == policy.outcome(policy.UNCERTAIN, "inconsistent")
                            and all(sample == samples[0] for sample in samples))
        if result != declared and not legacy_uncertain:
            raise ValueError("Observation result mismatch")
        statuses[result["status"]]+=1
    if doc["status_counts"]!=dict(statuses):
        raise ValueError("Status counters mismatch")
    return doc

def seal(doc,source,key):
    if not isinstance(key,bytes) or len(key)<32:
        raise ValueError("History authentication key required")
    validate_source(source)
    validate_report(doc)
    payload={"version":1,"source":source,"report":doc}
    mac=hmac.new(key,canonical(payload),hashlib.sha256).hexdigest()
    return canonical({"payload":payload,"hmac_sha256":mac})

def unseal(blob,key):
    if not isinstance(key,bytes) or len(key)<32:
        raise ValueError("History authentication key required")
    obj=strict_json(blob)
    if not isinstance(obj,dict) or set(obj)!={"payload","hmac_sha256"}:
        raise ValueError("Invalid authenticated receipt")
    mac=policy.require_hash(obj["hmac_sha256"])
    expected=hmac.new(key,canonical(obj["payload"]),hashlib.sha256).hexdigest()
    if not hmac.compare_digest(mac,expected):
        raise ValueError("History signature mismatch")
    payload=obj["payload"]
    if not isinstance(payload,dict) or set(payload)!={"version","source","report"} or type(payload["version"]) is not int or payload["version"]!=1:
        raise ValueError("Invalid receipt payload")
    validate_source(payload["source"])
    validate_report(payload["report"])
    return payload

def error_code(exc):
    response=getattr(exc,"response",None)
    return response.get("Error",{}).get("Code") if isinstance(response,dict) else None

class DailyStore:
    """Storage adapter. Require immutable versioned storage with no expiry rules."""
    def __init__(self,client,bucket,key):
        if not isinstance(bucket,str) or not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]",bucket):
            raise ValueError("Invalid dedicated history bucket")
        if not isinstance(key,bytes) or len(key)<32:
            raise ValueError("History authentication key required")
        self.client,self.bucket,self.key=client,bucket,key
        try:
            if client.get_bucket_versioning(Bucket=bucket).get("Status")!="Enabled":
                raise ValueError("Versioning required")
            config=client.get_object_lock_configuration(Bucket=bucket)["ObjectLockConfiguration"]
            retention=config["Rule"]["DefaultRetention"]
            days=retention.get("Days",0)
            years=retention.get("Years",0)
            if (config.get("ObjectLockEnabled")!="Enabled" or retention.get("Mode")!="COMPLIANCE"
                    or not ((type(days) is int and days>=365) or (type(years) is int and years>=1))):
                raise ValueError("Compliance retention required")
            try:
                lifecycle=client.get_bucket_lifecycle_configuration(Bucket=bucket)
            except Exception as exc:
                if error_code(exc)!="NoSuchLifecycleConfiguration":
                    raise
                lifecycle={}
            if lifecycle.get("Rules"):
                raise ValueError("Dedicated history bucket must not expire objects")
        except Exception:
            raise ValueError("Durable history storage configuration not verified") from None

    def object_key(self,date):
        policy.day(date)
        return PREFIX+"/"+date+".json"

    def _confirmed_absent(self, date):
        """A missing key can return 403 without unrestricted ListBucket.
        Only an exact daily-key prefix query with a one-result bound may
        prove absence. An existing key, partial result or any error blocks.
        """
        try:
            result = self.client.list_objects_v2(
                Bucket=self.bucket, Prefix=self.object_key(date), MaxKeys=1)
        except Exception:
            return False
        return (isinstance(result, dict)
                and result.get("IsTruncated") is False
                and type(result.get("KeyCount")) is int
                and result["KeyCount"] == 0
                and result.get("Contents", []) == []
                and result.get("CommonPrefixes", []) == [])

    def read(self,date,*,version=None):
        kwargs={"Bucket":self.bucket,"Key":self.object_key(date)}
        if version is not None:
            kwargs["VersionId"]=version
        try:
            response=self.client.get_object(**kwargs)
        except Exception as exc:
            if version is None:
                if error_code(exc) in {"NoSuchKey","404"}:
                    return None
                if error_code(exc) in {"AccessDenied","403"} and self._confirmed_absent(date):
                    return None
            raise ValueError("Durable history read failed") from None
        body=response["Body"]
        try:
            observed_version=response.get("VersionId")
            size=response.get("ContentLength")
            retention=response.get("ObjectLockRetainUntilDate")
            if (response.get("ObjectLockMode")!="COMPLIANCE" or not isinstance(retention,dt.datetime)
                    or retention.tzinfo is None or retention<=dt.datetime.now(dt.timezone.utc)):
                raise ValueError("Object compliance lock not verified")
            if (not isinstance(observed_version,str) or observed_version in {"","null"}
                    or (version is not None and observed_version!=version)
                    or type(size) is not int or not 0<size<=MAX_RECEIPT):
                raise ValueError("History version or size invalid")
            blob=body.read(size+1)
            if len(blob)!=size:
                raise ValueError("History download incomplete")
            receipt=unseal(blob,self.key)
            if receipt["report"]["date"]!=date:
                raise ValueError("Wrong daily receipt")
            return receipt,policy.digest(blob),observed_version
        finally:
            body.close()

    def append(self,report,source):
        blob=seal(report,source,self.key)
        date=report["date"]
        if len(blob)>MAX_RECEIPT:
            raise ValueError("Receipt oversized")
        # AWS conditional create. Never overwrite a day or delete a version.
        try:
            result=self.client.put_object(Bucket=self.bucket,Key=self.object_key(date),
                Body=blob,ContentType="application/json",IfNoneMatch="*")
            version=result.get("VersionId")
        except Exception:
            raise ValueError("Immutable daily create rejected") from None
        if not isinstance(version,str) or version in {"","null"}:
            raise ValueError("Missing versioned write receipt")
        read=self.read(date,version=version)
        if read is None or read[1]!=policy.digest(blob):
            raise ValueError("Durable history readback mismatch")
        # Also confirm the current key hasn't been substituted with another
        # version, and future reads will see this exact immutable record.
        latest=self.read(date)
        if latest!=read:
            raise ValueError("Daily history current version mismatch")
        return {"date":date,"receipt_sha256":read[1],"version_id":version,
                "durable_readback_verified":True}

def durable_progress(store,today):
    """Count only distinct, archive-complete, consecutive authenticated days."""
    now=policy.day(today)
    seen=set()
    count=0
    for i in range(14):
        date=(now-dt.timedelta(days=i)).isoformat()
        value=store.read(date)
        if value is None:
            break
        receipt=value[0]
        run_id=receipt["source"]["run_id"]
        if not receipt["report"]["archive_complete"] or run_id in seen:
            break
        seen.add(run_id)
        count+=1
    return {"consecutive_complete_durable_days":count,
            "fourteen_days_verified":count==14,"automatic_move_allowed":False}

def compare_url_observations(previous, current):
    """Count URL-level changes without treating renamed records as new streams."""
    before, after = previous["observations"], current["observations"]
    shared = before.keys() & after.keys()
    unchanged = sum(before[key]["day_result"] == after[key]["day_result"] for key in shared)
    return {"previous_date": previous["date"], "current_date": current["date"],
            "shared_urls": len(shared), "unchanged_urls": unchanged,
            "changed_urls": len(shared) - unchanged,
            "new_urls": len(after.keys() - before.keys()),
            "missing_urls": len(before.keys() - after.keys())}


def weekly_review(store,today):
    """Review only independently authenticated dates in the last 14 days."""
    now=policy.day(today)
    if now.weekday()!=0:
        return {"weekly_evaluation":False,"candidate_count":0,"automatic_move_allowed":False}
    days=[(now-dt.timedelta(days=i)).isoformat() for i in range(13,-1,-1)]
    reports={}
    source_runs=set()
    for date in days:
        value=store.read(date)
        if value is not None:
            run_id=value[0]["source"]["run_id"]
            if run_id in source_runs:
                raise ValueError("Replayed MAIN run across dates")
            source_runs.add(run_id)
            reports[date]=value[0]["report"]
    recent=days[-3:]
    if not all(d in reports and reports[d]["archive_complete"] for d in recent):
        current_count = reports[today]["scope_records"] if today in reports else None
        return {"weekly_evaluation":True,"candidate_count":0,"automatic_move_allowed":False,
                "trusted_history":False,"reason":"MISSING_CONSECUTIVE_COMPLETE_DURABLE_DAYS",
                "evaluation_scope": {"current_records": current_count, "exact_record_eligible": 0,
                                     "excluded_records": current_count,
                                     "reason": "INCOMPLETE_TRUSTED_HISTORY"}}
    history={"version":1,"records":{}}
    # Count only complete archive-verified dates; incomplete dates reset streak.
    for date,report in reports.items():
        if not report["archive_complete"]:
            continue
        for identity,item in report["observations"].items():
            for sample in item["samples"]:
                policy.append_observation(history,identity,date,sample)
    current=reports[today]
    # Require the same occurrence hash+URL on all three days. Ambiguous
    # identical record hashes get no proposal; categorization is not identity.
    by_day=[]
    for date in recent:
        pairs=Counter((x["record_sha256"],x["url_sha256"]) for x in reports[date]["records"])
        by_day.append({key for key,count in pairs.items() if count==1})
    exact=set.intersection(*by_day)
    rows=[row for row in current["records"] if (row["record_sha256"],row["url_sha256"]) in exact]
    excluded=[row for row in current["records"] if (row["record_sha256"],row["url_sha256"]) not in exact]
    # URL observations survive display name, logo, category and record-hash
    # changes. They remain URL-level evidence only, never an authorization
    # to move a changed or ambiguous occurrence.
    shared_urls = set.intersection(*(set(reports[d]["observations"]) for d in recent))
    url_only=[row for row in excluded if row["url_sha256"] in shared_urls]
    scope={"current_records":len(current["records"]), "exact_record_eligible":len(rows),
           "excluded_records":len(excluded), "url_history_only_records":len(url_only),
           "missing_url_history_records":len(excluded)-len(url_only),
           "url_only_three_day_dead_records":sum(
               policy.streak(history["records"][row["url_sha256"]],today,policy.DEAD)>=3 for row in url_only),
           "url_only_three_day_ok_records":sum(
               policy.streak(history["records"][row["url_sha256"]],today,policy.OK)>=3 for row in url_only)}
    raw=canonical(history)
    out=policy.dry_run_report(rows,today=today,playlist_sha256=current["playlist_sha256"],
            history_raw=raw,expected_history_sha256=policy.digest(raw),trusted_history=True)
    out.update(weekly_evaluation=True,window_days=14,verified_days=len(reports),
               url_comparison=compare_url_observations(reports[recent[-2]], current),
               evaluation_scope=scope,
               independent_alternative_evidence=False)
    return out


# A rolling, authenticated GitHub artifact snapshot. No S3 dependency for
# scheduled runs. The only recovery from unverifiable history is a signed
# empty checkpoint; the recovery day never counts towards the dry-run.
MAX_HISTORY = 128 * 1024 * 1024
ARTIFACT_NAME = "stream-health-history-chain"

def history_key(key):
    if not isinstance(key, bytes) or len(key) < 32:
        raise ValueError("History authentication key required")
    return key

def private_report(doc):
    """Keep only policy identities, fixed category keys and host observations."""
    validate_report(doc)
    clean = dict(doc, records=[dict(row, channel="KAYIT",
                    category=policy.category_key(row["category"])) for row in doc["records"]])
    return validate_report(clean)

def _chain_payload(payload):
    if (not isinstance(payload, dict) or set(payload) !=
            {"version", "date", "source", "previous_sha256", "reset", "receipts"}
            or type(payload["version"]) is not int or payload["version"] != 1
            or type(payload["reset"]) is not bool or not isinstance(payload["receipts"], list)):
        raise ValueError("Invalid history checkpoint")
    validate_source(payload["source"])
    if payload["source"]["event"] != "schedule":
        raise ValueError("History requires scheduled MAIN")
    today = policy.day(payload["date"])
    if payload["reset"]:
        if payload["receipts"] or payload["previous_sha256"] is not None:
            raise ValueError("Invalid history reset")
        return payload
    policy.require_hash(payload["previous_sha256"])
    receipts = payload["receipts"]
    if not receipts:
        raise ValueError("Missing history receipts")
    seen = set()
    prior = None
    for item in receipts:
        if not isinstance(item, dict) or set(item) != {"source", "report"}:
            raise ValueError("Invalid history entry")
        src = item["source"]
        validate_source(src)
        report = item["report"]
        if (src["event"] != "schedule" or src["run_id"] in seen
                or private_report(report) != report):
            raise ValueError("Untrusted history entry")
        day = policy.day(report["date"])
        if prior is not None and day != prior + dt.timedelta(days=1):
            raise ValueError("Non-consecutive history entries")
        prior = day
        seen.add(src["run_id"])
    if prior != today or receipts[-1]["source"] != payload["source"]:
        raise ValueError("History checkpoint/source mismatch")
    return payload

def seal_chain(payload, key):
    key = history_key(key)
    _chain_payload(payload)
    blob = canonical({"payload": payload, "hmac_sha256":
                      hmac.new(key, canonical(payload), hashlib.sha256).hexdigest()})
    if len(blob) > MAX_HISTORY:
        raise ValueError("History artifact size bound exceeded")
    return blob

def open_chain(blob, key):
    key = history_key(key)
    obj = strict_json(blob, limit=MAX_HISTORY)
    if not isinstance(obj, dict) or set(obj) != {"payload", "hmac_sha256"}:
        raise ValueError("Invalid history signature envelope")
    mac = policy.require_hash(obj["hmac_sha256"])
    expected = hmac.new(key, canonical(obj["payload"]), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(mac, expected):
        raise ValueError("History signature mismatch")
    return _chain_payload(obj["payload"])

def next_chain(report, source, key, *, previous_blob=None, previous_source=None):
    """A bad predecessor never contributes a day, even when today's probe passed."""
    history_key(key)
    validate_source(source)
    report = private_report(report)
    date = report["date"]
    yesterday = (policy.day(date) - dt.timedelta(days=1)).isoformat()
    reset = dict(version=1, date=date, source=source, previous_sha256=None,
                 reset=True, receipts=[])
    if previous_blob is None or previous_source is None:
        return seal_chain(reset, key)
    try:
        previous = open_chain(previous_blob, key)
        if previous["source"] != previous_source or previous["date"] != yesterday:
            raise ValueError("Previous run/date mismatch")
        if (previous["source"]["run_id"] == source["run_id"]
                or any(x["source"]["run_id"] == source["run_id"] for x in previous["receipts"])):
            raise ValueError("Replayed history run")
    except (ValueError, TypeError, KeyError, OverflowError):
        return seal_chain(reset, key)
    return seal_chain(dict(reset, reset=False, previous_sha256=policy.digest(previous_blob),
                    receipts=previous["receipts"] + [{"source": source, "report": report}]), key)

class ArtifactHistory:
    def __init__(self, blob, key):
        self.payload = open_chain(blob, key)
        self.entries = {entry["report"]["date"]: entry for entry in self.payload["receipts"]}

    def read(self, date):
        policy.day(date)
        entry = self.entries.get(date)
        if entry is None:
            return None
        return entry, policy.digest(canonical(entry)), str(entry["source"]["run_id"])
