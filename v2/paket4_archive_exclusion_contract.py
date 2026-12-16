"""Offline acceptance contract; no discovery, network, writes or admission.

Inputs are evidence from the existing authenticated historical_index and
archive_indexes readers, not substitutes for authentication. A pass permits
diagnostic review only, never production acceptance or publication.
"""
import re
from collections.abc import Mapping
from v2.shared_url_identity import normalized_url, url_hashes
from v2.mpts_program_evidence import program_key, valid_program
from v2.paket4_discovery_resilience import HISTORICAL_ROWS

REQUIRED_INDEXES = frozenset({"main", "backup", "deleted", "dedup", "rejected", "historical"})
HASH = re.compile(r"[0-9a-f]{64}")
LOCKS = dict(records=18412, parts=22, foreign_archive=15872, quarantine=139,
             deletions=0, additions=0, security_gate_unchanged=True,
             epg_xmltv_unchanged=True, archives_unchanged=True,
             deferred_artifact=16780848193)

def digest_set(values):
    if not isinstance(values, (set, frozenset)) or any(
            not isinstance(v, str) or not HASH.fullmatch(v) for v in values):
        raise ValueError("Invalid exclusion digest set")
    return frozenset(values)

def exclusion_contract(indexes, program_blocks, receipt, locks):
    """Require all separately supplied indexes and the authenticated receipt."""
    if not isinstance(indexes, Mapping) or set(indexes) != REQUIRED_INDEXES:
        raise ValueError("Incomplete exclusion inputs")
    if (receipt.get("restored_rows") != HISTORICAL_ROWS
            or receipt.get("checkpoint_rows") != HISTORICAL_ROWS
            or receipt.get("authenticated") is not True):
        raise ValueError("Full authenticated historical checkpoint required")
    if locks != LOCKS:
        raise ValueError("Protected inventory mismatch")
    checked = {k: digest_set(v) for k, v in indexes.items()}
    if not checked["historical"]:
        raise ValueError("Missing historical index")
    return checked, digest_set(program_blocks)

def review_pool(candidates, indexes, program_blocks, receipt, locks, *,
                unscoped_archive_blocks=frozenset()):
    """Classify supplied candidates without calling providers or mutating inputs.

    Historical observations route to re-verification, not a dead verdict.
    Whole-URL archive blocks dominate program evidence. YouTube page identity
    and relay endpoint are both subject to exclusion checks. Extra conservative
    legacy URL blocks apply only to claims without a verified program scope.
    """
    indexes, program_blocks = exclusion_contract(indexes, program_blocks, receipt, locks)
    blocked = set().union(*(indexes[k] for k in REQUIRED_INDEXES - {"historical"}))
    unscoped_archive_blocks = digest_set(unscoped_archive_blocks)
    seen = set()
    seen_endpoints = set()
    outcomes = []
    for row in candidates:
        url = row.get("url")
        kind = row.get("kind")
        identity = normalized_url(url)
        if not identity or kind not in {"direct", "mpts", "youtube_relay"}:
            outcomes.append("INVALID_CANDIDATE")
            continue
        hashes = set(url_hashes(url))
        key = identity
        if kind == "youtube_relay":
            page = row.get("publisher_page")
            page_identity = normalized_url(page)
            if not page_identity:
                outcomes.append("RELAY_EVIDENCE_REQUIRED")
                continue
            hashes.update(url_hashes(page))
            key = page_identity
        if hashes & blocked or (kind != "mpts" and hashes & unscoped_archive_blocks):
            outcomes.append("EXCLUDED")
            continue
        if kind == "mpts":
            number = row.get("program_number")
            if not valid_program(number):
                outcomes.append("PROGRAM_EVIDENCE_REQUIRED")
                continue
            key = program_key(url, number)
            if key in program_blocks:
                outcomes.append("EXCLUDED_PROGRAM")
                continue
            if (row.get("program_identity_verified") is not True
                    or row.get("isolated_program_av_verified") is not True
                    or row.get("program_evidence_key") != key):
                outcomes.append("PROGRAM_EVIDENCE_REQUIRED")
                continue
        if hashes & indexes["historical"]:
            outcomes.append("HISTORICAL_REVERIFY")
            continue
        if kind == "youtube_relay":
            if (row.get("official_publisher_verified") is not True
                    or row.get("relay_authorized") is not True
                    or row.get("platform_terms_compliant") is not True
                    or row.get("live_metadata_verified") is not True
                    or row.get("relay_av_verified") is not True
                    or row.get("stable_relay_endpoint_verified") is not True
                    or row.get("access_controls_respected") is not True
                    or identity == page_identity):
                outcomes.append("RELAY_EVIDENCE_REQUIRED")
                continue
        if (row.get("source_authorized") is not True
                or row.get("channel_identity_verified") is not True
                or row.get("two_sample_av_verified") is not True
                or row.get("target_scope_verified") is not True
                or row.get("tv_clear_stream_verified") is not True):
            outcomes.append("COMMON_EVIDENCE_REQUIRED")
            continue
        # A relay has two identities: its publisher page and its actual
        # endpoint. Distinct pages cannot admit the same ordinary endpoint.
        # Separately verified MPTS program keys remain independent.
        if key in seen or (kind != "mpts" and identity in seen_endpoints):
            outcomes.append("DUPLICATE_CANDIDATE")
            continue
        seen.add(key)
        if kind != "mpts":
            seen_endpoints.add(identity)
            if kind == "youtube_relay":
                seen_endpoints.add(page_identity)
        outcomes.append("DIAGNOSTIC_REVIEW_ONLY")
    return dict(outcomes=outcomes, historical_rows=HISTORICAL_ROWS,
                discovery_started=False, publication_allowed=False,
                production_accepted=False, scheduler_enabled=False,
                playlist_modified=False, automatic_restore_allowed=False)
