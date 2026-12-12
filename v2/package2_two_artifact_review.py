"""Read-only comparison of pinned Package 2 audit and publisher evidence."""
import argparse
from collections import Counter
import hashlib
import json
import re
import zipfile

DIGESTS = (
    "3f1e1820b8e8566d1c68d0685e7ca248ca8d047520e5a0f66d87cfe73f117a7b",
    "f015421241677d3ad498606e6596e6263bc1676f9818813e6df7c386df85ded8",
)
RETRY_DIGEST = "0e88dc2545278bec90f8a7e89b6cf908e13953cb8d3bae9fe80d55a48f270c47"

def load(path, digest):
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != digest:
            raise ValueError("artifact digest mismatch")
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read("active-target-tv-audit.json"))

def index(doc):
    result = {}
    for url in doc["results"]:
        for record in url["records"]:
            key = (url["url_sha256"], record["record_sha256"])
            result.setdefault(key, []).append((url, record))
    return result

def review(old, current, retry=None, publisher=None):
    a, b = index(old), index(current)
    common = a.keys() & b.keys()
    ambiguous = {key for key in common if len(a[key]) != 1 or len(b[key]) != 1}
    rows = []
    for key in sorted(common - ambiguous):
        if not all(m[key][0][0]["status"] == "WORKING_SAMPLE" and
                   m[key][0][1]["program_sample_status"] == "WORKING_SAMPLE"
                   for m in (a, b)):
            continue
        url, record = b[key][0]
        samples = [x.get("media_observation", {}).get("sample", {})
                   for x in url["attempts"]]
        rows.append({
            "url_sha256": key[0], "record_sha256": key[1],
            "position": record["position"],
            "measurements": [s.get("measurements", {}) for s in samples],
            "sample_quality": [s.get("sample_quality", {}) for s in samples],
            "identity_verified": record["broadcaster_identity_verified"],
            "primary_selected": False,
        })
    report = {"common_record_keys": len(common),
              "ambiguous_common_keys": len(ambiguous),
              "ambiguous_groups": [
                  {"url_sha256": key[0], "record_sha256": key[1],
                   "old_positions": sorted(record["position"] for _, record in a[key]),
                   "current_positions": sorted(record["position"] for _, record in b[key])}
                  for key in sorted(ambiguous)],
              "unambiguous_common_records": len(common - ambiguous),
              "working_both_records": len(rows),
              "working_both_urls": len({r["url_sha256"] for r in rows}),
              "rows": rows, "primary_selection_verified": False}
    if retry is not None:
        report["retry"] = compare_retry(current, retry, rows)
    if publisher is not None:
        if retry is None:
            raise ValueError("publisher quality join requires retry evidence")
        report["publisher_quality"] = join_publisher_quality(current, retry, publisher)
    return report


def join_publisher_quality(current, retry, publisher):
    """Join a recorded publisher observation, never approve publication or rank aliases."""
    compare_retry(current, retry, [])
    if (publisher["playlist_sha256"] != current["playlist_sha256"]
            or publisher["measurement_run"] != 48963660014):
        raise ValueError("publisher receipt snapshot mismatch")
    indexed = {}
    for url in current["results"]:
        for record in url["records"]:
            key = record["position"]
            if key in indexed:
                raise ValueError("duplicate audit position")
            indexed[key] = (url["url_sha256"], record["record_sha256"], record["name"])
    samples = {p: row for row in retry["results"] for p in row["positions"]}
    matched = {}
    for entry in publisher["rows"]:
        pos = entry["position"]
        url_hash = entry["transport_url_sha256"]
        pair = (url_hash, entry["record_sha256"], entry["name"])
        if (indexed.get(pos) != pair
                or not re.fullmatch(r"[a-f0-9]{64}", entry["page_sha256"])):
            raise ValueError("publisher receipt record mismatch")
        if url_hash in matched:
            raise ValueError("duplicate publisher transport")
        sample = samples.get(pos)
        measured = sample is not None and sample["decision"] == "MEASURED_CANDIDATE"
        matched[url_hash] = {
            "position": pos,
            "name": entry["name"],
            "url_sha256": url_hash,
            "record_sha256": entry["record_sha256"],
            "decision": sample["decision"] if sample else "NOT_IN_TARGETED_RETRY",
            "measured_score": sample["measured_score"] if measured else None,
            "same_url_positions_in_retry": sorted(sample["positions"]) if sample else [],
            "primary_selected": False,
        }
    return {
        "playlist_sha256": current["playlist_sha256"],
        "measurement_run": publisher["measurement_run"],
        "publisher_matched_records": len(matched),
        "publisher_matched_measured_records": sum(
            r["decision"] == "MEASURED_CANDIDATE" for r in matched.values()),
        "rows": sorted(matched.values(), key=lambda r: r["position"]),
        "distribution_rights_verified": False,
        "playlist_modified": False,
        "publication_authorized": False,
        "primary_selected": False,
    }


def compare_retry(current, retry, rows):
    if (retry["scope"] != "SHORT_QUALITY_SAMPLES_ONLY"
            or retry["source_run"] != 48957443497
            or not current["playlist_sha256"]
            or current["playlist_sha256"] != retry["playlist_sha256"]):
        raise ValueError("retry playlist snapshot mismatch")
    inventory = {r["position"]: u["url_sha256"]
                 for u in current["results"] for r in u["records"]}
    evidence = {}
    for url in retry["results"]:
        for position in url["positions"]:
            if position in evidence or inventory.get(position) != url["url_sha256"]:
                raise ValueError("retry record identity mismatch")
            evidence[position] = url["decision"]
    counts = Counter(evidence.values())
    if counts != retry["decision_counts"]:
        raise ValueError("retry decision counts mismatch")
    overlap = [row for row in rows if row["position"] in evidence]
    measured = [row for row in overlap
                if evidence[row["position"]] == "MEASURED_CANDIDATE"]
    return {
        "retry_records": len(evidence),
        "working_both_retry_decisions": dict(Counter(evidence[r["position"]] for r in overlap)),
        "measured_candidate_urls": len({r["url_sha256"] for r in measured}),
        "measured_candidate_verified_identities": sum(r["identity_verified"] for r in measured),
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old")
    parser.add_argument("current")
    parser.add_argument("retry", nargs="?")
    parser.add_argument("--publisher-receipt", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    old, current = (load(p, d) for p, d in zip((args.old, args.current), DIGESTS))
    retry = load(args.retry, RETRY_DIGEST) if args.retry else None
    publisher = None
    if args.publisher_receipt:
        with args.publisher_receipt as receipt:
            publisher = json.load(receipt)["publisher_player_followup"]
    print(json.dumps(review(old, current, retry, publisher), indent=2))
