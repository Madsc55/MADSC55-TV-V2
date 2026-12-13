"""Rebind historical sample and logo candidates to existing records. No playlist writes."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from v2.channel_command_engine import key, set_label
from v2.active_target_tv_audit import attempts, select
from v2.final_ibo_identity_audit import reconcile_scope, reviewed_alternative_ids
from v2.package2_two_artifact_review import DIGESTS, load
from v2.package4_owner_metadata import require_original_logo
from v2.playlist_parts_manager import PLAYLIST, checksum, split_records, category
from v2.shared_url_identity import normalized_url, url_hashes

OPEN = {"NOT_WORKING_IN_SAMPLES", "INTERMITTENT"}
LOGOS = Path(__file__).with_name("config") / "package_b_catalogue_logo_candidates.json"


def review(raw, expected_sha, audit, logos, *, id_reviews=(), logo_proofs=(), probe=None,
           approved_urls=frozenset(), blocked=None):
    if checksum(raw) != expected_sha:
        raise ValueError("Stale playlist")
    if probe is not None and not isinstance(blocked, (set, frozenset)):
        raise ValueError("Authenticated exclusions required for retest")
    selected, _ = select(raw, owner_category_review=True)
    by_record = defaultdict(list)
    memberships = defaultdict(list)
    by_feed = defaultdict(list)
    records = split_records(raw)[1]
    def feed(identity, row):
        return identity, row["name"], row["category"], row["program_number"]
    for row in selected:
        record = records[row["position"]-1]
        memberships[checksum(set_label(record, key(category(record))))].append(row)
        by_feed[feed(checksum(normalized_url(row["url"]).encode()), row)].append(row)
        by_record[row["record_sha256"]].append(row)
    retries, logo_results = [], []
    historical = Counter(r["record_sha256"] for group in audit["results"] for r in group["records"])
    old_feeds = Counter(feed(g["url_sha256"], r) for g in audit["results"] for r in g["records"])
    for group in audit["results"]:
        for old in group["records"]:
            previous = old["program_sample_status"]
            if previous not in OPEN:
                continue
            fingerprint = old["record_sha256"]
            matches = by_record[fingerprint]
            entry = dict(record_sha256=fingerprint, previous=previous, status="UNRESOLVED")
            retries.append(entry)
            identity = feed(group["url_sha256"], old)
            if not matches and old_feeds[identity] == 1:
                matches = by_feed[identity]
            if historical[fingerprint] != 1 or len(matches) != 1:
                continue
            row = matches[0]
            url = row["url"]
            url_hash = checksum(normalized_url(url).encode())
            if url_hash != group["url_sha256"]:
                continue
            entry.update(position=row["position"], current_record_sha256=row["record_sha256"], status="MATCHED_PENDING_RETEST")
            if (probe is None or url_hash not in approved_urls or url_hashes(url) & blocked
                    or not row["target_metadata_hint"]):
                continue
            if row["program_number"] is not None:
                entry["status"] = "PROGRAM_REVIEW_REQUIRED"
                continue
            entry["status"] = attempts(url, blocked, probe)["status"]
    for candidate in logos:
        fingerprint = candidate["record_sha256"]
        result = dict(record_sha256=fingerprint, status="UNRESOLVED")
        logo_results.append(result)
        matched = memberships[candidate["membership_sha256"]]
        if len(matched) != 1:
            continue
        row = matched[0]
        result.update(position=row["position"], current_record_sha256=row["record_sha256"], status="PUBLISHER_PROOF_REQUIRED")
        proofs = [p for p in logo_proofs if p.get("record_sha256") == row["record_sha256"]
                  and p.get("playlist_sha256") == expected_sha and p.get("channel_id") == candidate["channel"]]
        if len(proofs) == 1:
            try:
                require_original_logo(row["url"], candidate["catalogue_logo"], proofs)
            except ValueError:
                continue
            result.update(status="VERIFIED_LOGO_PROPOSAL", logo=candidate["catalogue_logo"])
    scope = reconcile_scope(raw, expected_sha)
    ids = reviewed_alternative_ids(raw, expected_sha, id_reviews) if id_reviews else {"plans":[]}
    return dict(playlist_sha256=expected_sha, retries=retries, logos=logo_results,
                collision_groups=scope["full_list_any_category_groups"], identity_plans=ids["plans"],
                device_verified=False, playlist_modified=False, automatic_removal_allowed=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-zip", type=Path, required=True)
    parser.add_argument("--playlist-sha256", required=True)
    parser.add_argument("--id-reviews", type=Path)
    parser.add_argument("--logo-proofs", type=Path)
    args = parser.parse_args()
    result = review(PLAYLIST.read_bytes(), args.playlist_sha256, load(args.audit_zip, DIGESTS[1]),
                    json.loads(LOGOS.read_bytes()),
                    id_reviews=json.loads(args.id_reviews.read_bytes()) if args.id_reviews else (),
                    logo_proofs=json.loads(args.logo_proofs.read_bytes()) if args.logo_proofs else ())
    print(json.dumps(result, sort_keys=True))
