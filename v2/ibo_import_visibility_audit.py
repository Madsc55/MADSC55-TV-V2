#!/usr/bin/env python3
"""Read-only reconciliation of canonical M3U counts and reported IBO Player counts.

Never rewrites the playlist, removes duplicates or claims to know the player's
import logic. Does not fetch remote URLs. Full URL/token values stay out of reports.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

from playlist_parts_manager import PLAYLIST, split_records, category
from channel_command_engine import key, record_url, record_name

SUFFIX = re.compile(r"\s*\((\d+)\)\s*$")
NOV23_PLAYLIST_SHA256 = "d351f89feb642ce2f3088d914218898ec7b284415ee1b2d1fed3b883421b019f"
NOV23_PLAYER_COUNTS = {"BELGESEL": 18, "YEDEKLER": 1104, "ANA ARŞİV": 15606}
SHA256 = re.compile(r"[0-9a-f]{64}\Z")


def audit(data: bytes, observed=None) -> dict:
    observed = observed or {}
    if not isinstance(observed, dict):
        raise ValueError("observed must be a category/count object")
    normalized = {}
    for name, count in observed.items():
        if not isinstance(name, str) or type(count) is not int or count < 0:
            raise ValueError("reported player count must be a nonnegative integer")
        ident = key(name)
        if not ident or ident in normalized:
            raise ValueError("ambiguous observed category names")
        normalized[ident] = count

    header, records = split_records(data)
    by_group = {}
    urls_by_group = defaultdict(set)
    global_urls = defaultdict(list)
    metadata_by_group = defaultdict(list)
    records_by_tvg_id = defaultdict(list)
    malformed = []
    for index, record in enumerate(records, 1):
        try:
            label = category(record)
            ident = key(label)
            if not ident:
                raise ValueError("Empty group-title")
        except (ValueError, UnicodeError):
            malformed.append({"position": index, "record_sha256": hashlib.sha256(record).hexdigest(),
                              "error": "INVALID_CATEGORY"})
            continue
        suffix = SUFFIX.search(label)
        declared = int(suffix.group(1)) if suffix else None
        info = by_group.setdefault(ident, {
            "label": SUFFIX.sub("", label).strip(),
            "entries": 0,
            "parseable_entries": 0,
            "declared_counts": set(),
            "undeclared_entries": 0,
        })
        info["entries"] += 1
        if declared is not None:
            info["declared_counts"].add(declared)
        else:
            info["undeclared_entries"] += 1
        try:
            header_text = record.splitlines()[0].decode("utf-8")
            name = record_name(record)
            if not name:
                raise ValueError("Empty display name")
            url = record_url(record)
        except (ValueError, UnicodeError):
            malformed.append({"position": index, "record_sha256": hashlib.sha256(record).hexdigest(),
                              "error": "INVALID_CHANNEL_RECORD"})
            continue
        info["parseable_entries"] += 1
        urls_by_group[ident].add(url)
        global_urls[url].append(ident)
        # Repeated metadata is a hypothesis, not proof of device behavior.
        def attr(name):
            match = re.search(r'(?<![a-z-])' + re.escape(name) +
                              r'="([^"]*)"', header_text, re.I)
            return match.group(1).strip() if match else ""
        tvg_id = attr("tvg-id")
        if tvg_id:
            records_by_tvg_id[tvg_id.casefold()].append((index, ident, url))
        metadata_by_group[ident].append({
            "name": name,
            "tvg_name": attr("tvg-name"),
            "tvg_id": tvg_id,
            "tvg_logo": attr("tvg-logo"),
        })

    def collision_summary(records, field):
        # Empty metadata is not a collision; separate EPG IDs can legitimately
        # be shared by SD/HD versions, hence report-only behavior.
        index = defaultdict(list)
        for row in records:
            value = row[field].casefold()
            if value:
                index[value].append(row["name"])
        duplicates = [names for names in index.values() if len(names) > 1]
        duplicates.sort(key=lambda names: (-len(names), names[0].casefold()))
        return {
            "groups": len(duplicates),
            "extra_records": sum(len(names) - 1 for names in duplicates),
            "examples": [names[:12] for names in duplicates[:10]],
        }

    categories = {}
    for ident, info in by_group.items():
        count = info["entries"]
        counts = sorted(info["declared_counts"])
        shown = normalized.get(ident)
        categories[ident] = {
            "label": info["label"],
            "file_records": count,
            "distinct_urls_inside_category": len(urls_by_group[ident]),
            "parseable_records": info["parseable_entries"],
            "malformed_records": count - info["parseable_entries"],
            "repeated_urls_inside_category": info["parseable_entries"] - len(urls_by_group[ident]),
            "declared_counts": counts,
            "header_matches_records": (counts == [count] and not info["undeclared_entries"]) if counts else None,
            "reported_in_player": shown,
            "unaccounted_player_records": count - shown if shown is not None else None,
            "metadata_repeated_tvg_name": collision_summary(metadata_by_group[ident], "tvg_name"),
            "metadata_repeated_tvg_id": collision_summary(metadata_by_group[ident], "tvg_id"),
            "metadata_repeated_display_name": collision_summary(metadata_by_group[ident], "name"),
        }

    cross_category_ids = [
        (rows, len({group for _, group, _ in rows}), len({url for _, _, url in rows}))
        for rows in records_by_tvg_id.values()
        if len({group for _, group, _ in rows}) > 1
    ]
    cross_category_ids.sort(key=lambda item: (-item[2], -item[1], item[0][0][0]))
    cross_category_id_review = {
        "groups": len(cross_category_ids),
        "groups_same_stream_url": sum(urls == 1 for _, _, urls in cross_category_ids),
        "groups_distinct_stream_urls": sum(urls > 1 for _, _, urls in cross_category_ids),
        "examples": [
            {
                "category_count": group_count,
                "distinct_stream_urls": url_count,
                "record_count": len(rows),
                "records": [
                    {"position": position, "category": categories[group]["label"],
                     "record_sha256": hashlib.sha256(records[position - 1]).hexdigest()}
                    for position, group, _ in rows[:12]
                ],
            }
            for rows, group_count, url_count in cross_category_ids[:10]
        ],
    }
    shared = sum(len(groups) > 1 for groups in global_urls.values())
    cross = sum(len(set(groups)) > 1 for groups in global_urls.values())
    return {
        "source": "canonical M3U bytes",
        "total_file_records": len(records),
        "category_count": len(categories),
        "categories": categories,
        "shared_url_groups_anywhere": shared,
        "cross_category_url_groups": cross,
        "cross_category_tvg_id_review": cross_category_id_review,
        "malformed_records": malformed,
        "player_count_cause_verified": False,
        "metadata_repeats_are_ibo_parser_proof": False,
        "note": (
            "Player counts are user-reported observations, not a direct IBO API reading. "
            "Repeated URL, hidden categories, stale import or an IBO parser rule are "
            "unverified hypotheses; no channel was modified."
        ),
    }


def load_observation(text: str) -> dict:
    """Reject duplicate keys before JSON decoding can silently replace evidence."""
    def unique_object(pairs):
        result = {}
        for name, value in pairs:
            if name in result:
                raise ValueError(f"duplicate observation JSON key: {name!r}")
            result[name] = value
        return result

    return json.loads(text, object_pairs_hook=unique_object)


def compare_observation(data: bytes, observation: dict) -> dict:
    """Compare category counts only against the exact observed canonical revision."""
    if not isinstance(observation, dict) or set(observation) != {"playlist_sha256", "counts"}:
        raise ValueError("observation requires playlist_sha256 and counts")
    expected = observation["playlist_sha256"]
    counts = observation["counts"]
    if not isinstance(expected, str) or not SHA256.fullmatch(expected):
        raise ValueError("invalid observed playlist SHA-256")
    if not isinstance(counts, dict) or not counts or any(not isinstance(name, str) for name in counts):
        raise ValueError("observation requires named category counts")
    keys = [key(name) for name in counts]
    if not all(keys) or len(keys) != len(set(keys)):
        raise ValueError("ambiguous observed category names")
    if any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError("invalid observed category count")
    canonical_sha256 = hashlib.sha256(data).hexdigest()
    observed_matches = canonical_sha256 == expected
    result = audit(data, counts if observed_matches else None)
    unmatched = sorted(set(keys) - result["categories"].keys()) if observed_matches else []
    missing = sorted(result["categories"].keys() - set(keys)) if observed_matches else []
    mismatches = {
        group["label"]: {
            "file_records": group["file_records"],
            "reported_in_player": group["reported_in_player"],
            "difference": group["unaccounted_player_records"],
        }
        for group in result["categories"].values()
        if group["unaccounted_player_records"] not in (None, 0)
    }
    status = (
        "STALE_PLAYLIST_SHA256" if not observed_matches else
        "UNKNOWN_CATEGORY" if unmatched else
        "COUNT_MISMATCH" if mismatches else
        "PARTIAL_CATEGORY_MATCH" if missing else
        "MALFORMED_PLAYLIST" if result["malformed_records"] else
        "FULL_INVENTORY_COUNT_MATCH"
    )
    result["device_observation"] = {
        "status": status,
        "observed_playlist_sha256": expected,
        "canonical_playlist_sha256": canonical_sha256,
        "count_mismatches": mismatches,
        "compared_to_this_file": observed_matches,
        "unknown_categories": unmatched,
        "unreported_categories": missing,
        "all_categories_reported": not missing and not unmatched if observed_matches else None,
        "counts_match": (not unmatched and all(
            group["unaccounted_player_records"] in (None, 0)
            for group in result["categories"].values())) if observed_matches else None,
        "full_inventory_counts_match": (not missing and not unmatched and not result["malformed_records"] and all(
            group["unaccounted_player_records"] == 0
            for group in result["categories"].values())) if observed_matches else None,
        "device_playback_certified": False,
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--playlist", type=Path, default=PLAYLIST)
    observation = parser.add_mutually_exclusive_group()
    observation.add_argument("--observed-json", default="{}",
                             help="Player counts observed for the supplied playlist")
    observation.add_argument("--issue-693", action="store_true",
                             help="Use the November 23 player counts only for that day's repository playlist")
    observation.add_argument("--observation-file", type=Path,
                             help="JSON with playlist_sha256 and device category counts")
    args = parser.parse_args()
    before = args.playlist.read_bytes()
    digest = hashlib.sha256(before).hexdigest()
    observed = load_observation(args.observed_json)
    if args.issue_693:
        observed = NOV23_PLAYER_COUNTS if digest == NOV23_PLAYLIST_SHA256 else {}
    result = (compare_observation(before, load_observation(args.observation_file.read_text(encoding="utf-8")))
              if args.observation_file else audit(before, observed))
    if args.issue_693:
        result["issue_693"] = {
            "observation_date": "2026-11-23",
            "repository_snapshot_sha256": NOV23_PLAYLIST_SHA256,
            "historical_player_counts": NOV23_PLAYER_COUNTS,
            "compared_to_this_file": digest == NOV23_PLAYLIST_SHA256,
        }
    if hashlib.sha256(args.playlist.read_bytes()).hexdigest() != digest:
        raise RuntimeError("Unexpected playlist modification during read-only audit")
    result["source_sha256"] = digest
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
