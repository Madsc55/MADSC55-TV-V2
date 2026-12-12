"""Read-only comparison of the two pinned Package 2 audit artifacts."""
from collections import Counter
import hashlib
import json
import sys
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

def review(old, current, retry=None):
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
    return report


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
    if len(sys.argv) not in (3, 4):
        raise SystemExit("usage: python -m v2.package2_two_artifact_review OLD.zip CURRENT.zip [RETRY.zip]")
    old, current = (load(p, d) for p, d in zip(sys.argv[1:3], DIGESTS))
    retry = load(sys.argv[3], RETRY_DIGEST) if len(sys.argv) == 4 else None
    print(json.dumps(review(old, current, retry), indent=2))
