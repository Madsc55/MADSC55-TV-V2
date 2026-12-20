"""Offline common discovery entrance, for supplied snapshots only.

No provider callback, network fetch, scheduler, file write or publication.
Existing production entrypoints are intentionally not enabled by this module.
"""
from v2 import paket4_discovery_resilience as resilience
from v2.paket4_archive_exclusion_contract import LOCKS, review_pool, exclusion_contract
from v2.mpts_program_evidence import archive_indexes
from v2.discover import (parse_inventory, excluded_claim, turkish_candidate,
                         cy_turkish_metadata)
from v2.shared_url_identity import url_hashes, normalized_url, label

def unified_gate(sources, snapshots, provider_status, raw, backup_raw, *,
                 deleted, dedup, secret, checkpoint, decisions, observations,
                 receipt, decision_sha256, evidence, locks):
    """Authenticate inputs and route local snapshots through both existing gates.

    Evidence is an independently reviewed mapping keyed by (source, normalized
    URL, program number); it is not inferred from catalogue metadata.
    """
    sources = resilience.validate_sources(sources)
    ids = {s["id"] for s in sources}
    if set(snapshots) != ids or any(v is not None and not isinstance(v, str)
                                    for v in snapshots.values()):
        raise ValueError("Complete offline snapshot inventory required")
    if locks != LOCKS:
        raise ValueError("Protected inventory mismatch")
    if not isinstance(raw, bytes) or not isinstance(backup_raw, bytes):
        raise ValueError("Both inventories required")
    _, main_rows = parse_inventory(raw.decode("utf-8-sig"))
    _, backup_rows = parse_inventory(backup_raw.decode("utf-8-sig"))
    def hashes(rows):
        return set().union(*(url_hashes(r["url"]) for r in rows))
    historical, rejects, summary = resilience.historical_index(
        checkpoint, decisions, observations, secret, receipt=receipt,
        decision_sha256=decision_sha256)
    if summary["historical_rows"] != resilience.HISTORICAL_ROWS:
        raise ValueError("Incomplete authenticated history")
    deleted_whole, deleted_programs = archive_indexes(deleted, dedup, secret)
    # The program-aware reader already authenticates both ledgers and
    # retains every genuine whole-URL exclusion. The legacy reader treats
    # *all* archived occurrences as whole URLs, including scoped programs:
    # keep that stricter rule for direct/relay claims, not verified siblings.
    legacy = resilience.authenticated_blocks(deleted, dedup, secret)
    indexes = dict(main=hashes(main_rows), backup=hashes(backup_rows),
                   deleted=set(deleted_whole), dedup=set(deleted_whole),
                   rejected=set(rejects), historical=set(historical))
    proof = dict(receipt, authenticated=True)
    exclusion_contract(indexes, deleted_programs, proof, locks)
    def adapter(sid):
        def read(_):
            value = snapshots[sid]
            if value is None:
                raise OSError("Offline snapshot unavailable")
            return value
        return read
    result = resilience.diagnostic_pool(
        sources, {sid: adapter(sid) for sid in ids}, provider_status,
        raw, backup_raw, deleted=deleted, dedup=dedup, secret=secret,
        checkpoint=checkpoint, decisions=decisions, observations=observations,
        receipt=receipt, decision_sha256=decision_sha256)
    if result["historical_rows"] != resilience.HISTORICAL_ROWS:
        raise ValueError("Diagnostic history mismatch")
    eligible = {r["source"] for r in result["source_audit"]
                if r["status"] == "PARSED_NOT_PLAYBACK_VERIFIED"}
    candidates = []
    # Ordinary candidates must survive the existing common pool first.
    for row in result["candidates"]:
        key = (row["source"], normalized_url(row["url"]), None)
        extra = evidence.get(key, {})
        if extra.get("kind", "direct") == "direct":
            candidates.append(dict(extra, kind="direct", url=row["url"]))
    # The legacy pool intentionally drops MPTS claims. Recover only explicit
    # program selectors from successfully parsed local catalogues, and bind
    # evidence to that exact source and program. Relay evidence is likewise
    # bound to an observed publisher page, not an arbitrary supplied URL.
    # Recover program claims only after checking every parsed catalogue's
    # metadata for that exact program. One valid proof must not override a
    # conflicting identity, a policy exclusion, or an ambiguous URL-only claim.
    parsed = {sid: parse_inventory(snapshots[sid])[1] for sid in sorted(eligible)}
    scopes = {s["id"]: s.get("scope", "candidate") for s in sources}
    program_claims = {}
    ambiguous_urls = set()
    for sid, rows in parsed.items():
        for row in rows:
            identity = normalized_url(row["url"])
            number = row.get("program_number")
            if number is None:
                ambiguous_urls.add(identity)
                continue
            entry = (sid, row)
            program_claims.setdefault((identity, number), []).append(entry)
    unsafe_programs = set()
    for program, claims in program_claims.items():
        signatures = {(label(row["name"]), label(row["tvg_id"])) for _, row in claims}
        if (program[0] in ambiguous_urls or len(signatures) != 1
                or any(excluded_claim(row)
                       or not turkish_candidate(row, scopes[sid])
                       or (sid == "iptv-org-cy-turkish-filtered" and not cy_turkish_metadata(row))
                       for sid, row in claims)):
            unsafe_programs.add(program)
    for sid, rows in parsed.items():
        for row in rows:
            identity = normalized_url(row["url"])
            number = row.get("program_number")
            extra = evidence.get((sid, identity, number), {})
            if (number is not None and (identity, number) not in unsafe_programs
                    and extra.get("kind") == "mpts"):
                candidates.append(dict(extra, kind="mpts", url=row["url"], program_number=number))
            elif number is None and extra.get("kind") == "youtube_relay":
                candidates.append(dict(extra, kind="youtube_relay", publisher_page=row["url"]))
    verdict = review_pool(candidates, indexes, deleted_programs, proof, locks,
                          unscoped_archive_blocks=legacy)
    return dict(verdict, source_audit=result["source_audit"],
                provider_audit=result["provider_audit"],
                previously_seen_url_sha256=result["previously_seen_url_sha256"],
                status="DIAGNOSTIC_ONLY")
