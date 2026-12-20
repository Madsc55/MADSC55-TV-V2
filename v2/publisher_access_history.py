"""Reconcile historical publisher access receipts; no network or playback."""
import hashlib
import json
import re
from collections import Counter

REACHABLE="PUBLISHER_HTML_REACHABLE"


def _status(value):
    if not isinstance(value,str) or not re.fullmatch(r"(?:HTTP_[1-5][0-9]{2}|PUBLISHER_[A-Z_]+|UNSAFE_PUBLISHER_REDIRECT|TARGET_REJECTED|DNS_UNVERIFIED)",value):
        raise ValueError("Invalid historical status")
    return value


def _index(rows):
    result={}
    for row in rows:
        key=row.get("page_sha256")
        if not isinstance(key,str) or not re.fullmatch(r"[a-f0-9]{64}",key) or key in result or not isinstance(row.get("host"),str) or not row["host"]:
            raise ValueError("Invalid or duplicate historical page")
        result[key]=row
    return result


def reconcile(prior_raw,followup_raw,*,reconciled_on):
    prior,followup=json.loads(prior_raw),json.loads(followup_raw)
    prior_digest=hashlib.sha256(prior_raw).hexdigest()
    if (prior.get("scope")!="RECONSTRUCTED_HISTORICAL_PUBLISHER_PAGE_HEADERS_ONLY"
            or followup.get("scope")!="EXISTING_PUBLISHER_CONNECTION_FOLLOWUP"
            or followup.get("prior_report_sha256")!=prior_digest
            or followup.get("cross_host_redirects_followed") is not False
            or any(doc.get(flag) is not False for doc in (prior,followup)
                   for flag in ("page_bodies_read","channel_search_ran","stream_requested"))):
        raise ValueError("Historical receipt scope or digest mismatch")
    indexed=_index(prior["results"])
    follow_index=_index(followup["results"])
    rows={}
    for key,row in indexed.items():
        initial=_status(row["status"])
        latest=_status(row.get("same_publisher_recheck",initial))
        rows[key]=dict(host=row["host"],page_sha256=key,initial_status=initial,latest_status=latest,receipt="historical_recheck")
    if dict(Counter(r["latest_status"] for r in rows.values()))!=prior["final_counts"]:
        raise ValueError("Historical recheck counts mismatch")
    if dict(Counter(_status(r["status"]) for r in follow_index.values()))!=followup["counts"]:
        raise ValueError("Historical followup counts mismatch")
    for key,row in follow_index.items():
        expected=rows.get(key)
        if (expected is None or expected["host"]!=row["host"] or expected["latest_status"]!=row.get("prior_status")
                or expected["latest_status"]==REACHABLE):
            raise ValueError("Historical followup page binding mismatch")
        expected.update(latest_status=_status(row["status"]),receipt="followup")
    counts=dict(Counter(r["latest_status"] for r in rows.values()))
    pending=[r for r in rows.values() if r["latest_status"]!=REACHABLE]
    return dict(schema=1,scope="HISTORICAL_PUBLISHER_ACCESS_RECONCILIATION_ONLY",reconciled_on=reconciled_on,
                prior_report_sha256=prior_digest,followup_report_sha256=hashlib.sha256(followup_raw).hexdigest(),
                historical_snapshot_exact_match=prior.get("historical_snapshot_exact_match") is True,
                checked_page_records=len(rows),reachable_page_records=counts.get(REACHABLE,0),
                unresolved_page_records=len(pending),unresolved_hosts=len({r["host"] for r in pending}),
                counts=counts,pending=pending,channel_search_ran=False,stream_requested=False,
                new_network_checks=False,production_acceptance=False)
