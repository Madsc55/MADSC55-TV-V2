"""Review saved Package A samples offline; never authorize playlist changes."""

import argparse
from collections import Counter
import json
from pathlib import Path

from v2.package_a_receipt_comparison import (
    _positive, compare, digest, inventory, load_receipt, sample_status,
)

DEFECTS = frozenset({"BLACK_INTERVAL", "FREEZE_INTERVAL", "SILENCE_INTERVAL"})
BITRATE_METHOD = "video_packet_bytes_per_observed_second"


def sample_review(record, attempts):
    """Use only the exact sampled stream; do not infer quality from its label."""
    if record.get("program_number") is not None or any(a.get("multiprogram") for a in attempts):
        return "PROGRAM_OUT_OF_SCOPE", (), None
    samples = {}
    defects = set()
    for attempt in attempts:
        media = attempt.get("media_observation") or {}
        if media.get("status") != "SAMPLE_OBSERVED":
            continue
        sample = media.get("sample") or {}
        try:
            sha = digest(sample.get("sample_sha256"))
        except ValueError:
            continue
        quality = sample.get("sample_quality") or {}
        flags = quality.get("quality_flags")
        if type(quality.get("decoder_returncode")) is int and quality["decoder_returncode"] == 0:
            if isinstance(flags, list) and all(isinstance(flag, str) for flag in flags):
                defects.update(DEFECTS.intersection(flags))
            if (quality.get("full_sample") is True and flags == []
                    and quality.get("video") is True and quality.get("audio") is True):
                measurement = sample.get("measurements") or {}
                values = tuple(measurement.get(n) for n in ("height", "video_bitrate", "fps"))
                if (all(_positive(v) for v in values) and _positive(measurement.get("width"))
                        and 1 <= values[2] <= 240
                        and measurement.get("bitrate_method") == BITRATE_METHOD):
                    samples.setdefault(sha, values)
    if defects:
        return "DEFECT_OBSERVED", tuple(sorted(defects)), None
    if sample_status(record, attempts) != "AUDIO_VIDEO":
        return "AV_UNCONFIRMED", (), None
    if len(samples) != 2:
        return "INSUFFICIENT_QUALITY_EVIDENCE", (), None
    # Compare conservative measured values, not the highest transient sample.
    height, bitrate, fps = map(min, zip(*samples.values()))
    tier = 4 if height >= 2160 else 3 if height >= 1080 else 2 if height >= 720 else 1
    return "MEASURED_CANDIDATE", (), (tier, bitrate, fps)


def audit(receipts):
    """Bind all samples to a common inventory; return aggregate-only evidence."""
    if len(receipts) < 2:
        raise ValueError("At least two audit receipts are required")
    latest = receipts[-1]
    paired = [compare(r, latest) for r in receipts[:-1]]
    coverage = paired[-1]["latest_sample_coverage"]
    index = inventory(latest)
    historical = [inventory(r) for r in receipts[:-1]]
    counts = {scope: Counter() for scope in ("ACTIVE", "YEDEKLER")}
    for result in latest["results"]:
        for record in result["records"]:
            position = record["position"]
            _, scope, _ = index[position]
            status, defects, score = sample_review(record, result["attempts"])
            if score is not None and any(r[position][2] != "AUDIO_VIDEO" for r in historical):
                status = "PRIOR_AV_UNCONFIRMED"
            counts[scope][status] += 1
            counts[scope].update(defects)
    return {
        "playlist_sha256": latest["playlist_sha256"],
        "matched_records": len(index),
        "eligible_quality_scope": "SINGLE_PROGRAM_ONLY",
        "decisions": {scope: dict(sorted(c.items())) for scope, c in counts.items()},
        "latest_sample_coverage": coverage,
        "confirmed_alternative_selection": False,
        "continuous_playback_verified": False,
        "publication_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", action="append", nargs=2, required=True,
                        metavar=("ZIP", "SHA256"), help="Repeat in chronological order")
    args = parser.parse_args()
    hashes = [digest(sha) for _, sha in args.receipt]
    if len(hashes) != len(set(hashes)):
        parser.error("Audit receipts must be distinct")
    print(json.dumps(audit([load_receipt(Path(path), sha) for path, sha in args.receipt]),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
