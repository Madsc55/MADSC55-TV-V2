"""Diagnostic partial pool; never relax the complete production snapshot gate."""
import hashlib
import http.client
import json

from v2.decision_memory_migrator import migrate
from v2.package3_common_engine import decode_decisions, unique_checkpoint_keys
from v2.package_a_transaction import authenticated_blocks
from v2.discover import candidate_pool, parse_inventory, validate_sources
from v2.secure_archive import decrypt
from v2.shared_url_identity import url_hashes

OPTIONAL = frozenset({"gitea", "forgejo", "notabug", "sourcehut", "hugging-face",
                      "gitlab-pages", "searxng"})
HISTORICAL_ROWS = 28844

def historical_index(checkpoint, decisions, observations, secret, *, receipt, decision_sha256):
    """Authenticate the full historical checkpoint; keep observations distinct from rejection."""
    if receipt.get("restored_rows") != HISTORICAL_ROWS:
        raise ValueError("Full historical decision checkpoint required")
    migrated, summary = migrate(checkpoint, decisions, observations, secret,
                                receipt=receipt, decision_sha256=decision_sha256)
    doc = json.loads(decrypt(checkpoint, secret), object_pairs_hook=unique_checkpoint_keys)
    historical = set()
    for row in doc["rows"]:
        historical.update(url_hashes(row["url"]))
    return historical, set(decode_decisions(migrated, secret)), summary

def diagnostic_pool(sources, adapters, provider_status, raw, backup_raw, *,
                    deleted, dedup, secret, checkpoint, decisions, observations,
                    receipt, decision_sha256):
    """Collect available reviewed catalogues into a nonpublishable, deduplicated pool.
    
    Historical URLs are routed out of new discovery, not declared broken.
    All production admission and complete-source requirements remain unchanged.
    """
    sources = validate_sources(sources)
    if set(adapters) != {s["id"] for s in sources}:
        raise ValueError("Incomplete adapter inventory")
    if set(provider_status) != OPTIONAL or any(not isinstance(v, str) or not v
                                              for v in provider_status.values()):
        raise ValueError("All seven provider states required")
    if not isinstance(raw, bytes) or not isinstance(backup_raw, bytes):
        raise ValueError("Both inventories required")
    live, backup = raw.decode("utf-8-sig"), backup_raw.decode("utf-8-sig")
    parse_inventory(live)
    parse_inventory(backup)
    blocked = authenticated_blocks(deleted, dedup, secret)
    historical, rejects, summary = historical_index(
        checkpoint, decisions, observations, secret, receipt=receipt,
        decision_sha256=decision_sha256)
    loaded, audit = [], []
    for source in sorted(sources, key=lambda s: s["id"]):
        sid, provider = source["id"], source.get("connector")
        if provider in OPTIONAL and provider_status[provider] != "FULL_ACCESS_VERIFIED":
            audit.append(dict(source=sid, provider=provider, status="SKIPPED_PROVIDER_BLOCKED"))
            continue
        try:
            content, _ = parse_inventory(adapters[sid](source))
        except (OSError, ValueError, TypeError, http.client.HTTPException):
            audit.append(dict(source=sid, provider=provider, status="FETCH_FAILED"))
            continue
        loaded.append((sid, content))
        audit.append(dict(source=sid, provider=provider, status="PARSED_NOT_PLAYBACK_VERIFIED"))
    scopes = {s["id"]: s.get("scope", "candidate") for s in sources}
    pool, _ = candidate_pool(loaded, live, scopes, blocked=blocked | rejects,
                             backup_text=backup)
    fresh, previously_seen = [], []
    for row in pool:
        if url_hashes(row["url"]) & historical:
            previously_seen.append(hashlib.sha256(row["url"].encode()).hexdigest())
        else:
            fresh.append(row)
    return dict(status="DIAGNOSTIC_ONLY", source_audit=audit,
                provider_audit=[dict(provider=p, access=provider_status[p],
                                     skipped=provider_status[p] != "FULL_ACCESS_VERIFIED")
                                for p in sorted(OPTIONAL)],
                historical_rows=summary["historical_rows"],
                previously_seen_url_sha256=sorted(previously_seen),
                candidates=fresh, publication_allowed=False,
                scheduler_enabled=False, playlist_modified=False,
                production_accepted=False)
