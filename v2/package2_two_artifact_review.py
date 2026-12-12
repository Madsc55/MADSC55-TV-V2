"""Read-only comparison of the two pinned Package 2 audit artifacts."""
import hashlib
import json
import sys
import zipfile

DIGESTS = (
    "3f1e1820b8e8566d1c68d0685e7ca248ca8d047520e5a0f66d87cfe73f117a7b",
    "f015421241677d3ad498606e6596e6263bc1676f9818813e6df7c386df85ded8",
)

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
            if key in result:
                raise ValueError("ambiguous record hash")
            result[key] = (url, record)
    return result

def review(old, current):
    a, b = index(old), index(current)
    common = a.keys() & b.keys()
    rows = []
    for key in sorted(common):
        if not all(m[key][0]["status"] == "WORKING_SAMPLE" and
                   m[key][1]["program_sample_status"] == "WORKING_SAMPLE"
                   for m in (a, b)):
            continue
        url, record = b[key]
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
    return {"common_records": len(common), "working_both_records": len(rows),
            "working_both_urls": len({r["url_sha256"] for r in rows}),
            "rows": rows, "primary_selection_verified": False}

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python -m v2.package2_two_artifact_review OLD.zip CURRENT.zip")
    print(json.dumps(review(*(load(p, d) for p, d in zip(sys.argv[1:], DIGESTS))),
                     indent=2))
