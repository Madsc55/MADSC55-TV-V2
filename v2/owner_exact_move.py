"""Offline preflight for an OWNER move with a single final occurrence.

Only the group-title is ignored when identifying an exact copy. Shared URLs,
alternate names, player options, TVG IDs or quality variants do not authorize
removal. This module never removes, publishes or probes any record.
"""
from collections import Counter

from v2.channel_command_engine import grouped, lookup_category, resolve_selectors, set_label
from v2.playlist_parts_manager import checksum


def exact_move_plan(raw, spec):
    if spec.get("action") not in {"move", "archive"} or spec.get("expected_sha256") != checksum(raw):
        raise ValueError("Unbound exact OWNER move")
    _, buckets, labels = grouped(raw)
    target = lookup_category(spec["target"], buckets)
    selected = resolve_selectors(buckets, spec)
    identities = {set_label(record, "") for _, _, record in selected}
    by_group = Counter()
    for group, records in buckets.items():
        by_group[group] = sum(set_label(record, "") in identities for record in records)
    occurrence_count = sum(by_group.values())
    return {
        "playlist_sha256": spec["expected_sha256"],
        "target": labels[target],
        "selected_records": len(selected),
        "unique_exact_records": len(identities),
        "exact_occurrences_by_category": {labels[g]: n for g, n in by_group.items() if n},
        "existing_target_copies": by_group[target],
        "extra_records_requiring_separate_exact_removal": occurrence_count - len(identities),
    }


def require_unique_move(raw, spec):
    report = exact_move_plan(raw, spec)
    remaining = report["extra_records_requiring_separate_exact_removal"]
    if remaining:
        raise ValueError(
            f"Exact OWNER move would leave {remaining} extra copies; "
            "an exact removal proposal is required before publication"
        )
    return report
