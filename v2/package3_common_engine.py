"""Offline-first common discovery orchestration; never schedules or publishes at import."""
import hashlib
import http.client
import json
import socket
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from v2.discover import candidate_pool, parse_inventory, parse_exclusion_inventory, validate_sources
from v2.discovery_provider_requests import http_error_details, provider_rate_limited, retry_not_before, service_retry_not_before
import os
import tempfile
from v2.shared_url_identity import normalized_url, url_hashes
from v2.shared_url_safe_probe import SafeFetchError
from v2.source_loss_audit import compare

SCHEMA = "MADSC55-COMMON-DISCOVERY-1"
FRESH_SECONDS = 1800
MAX_ATTEMPTS = 3
MAX_CHECKPOINT_BYTES = 64 * 1024 * 1024


def digest(value):
    return hashlib.sha256(value).hexdigest()


def failure(exc, now):
    if isinstance(exc, HTTPError):
        details = http_error_details(exc)
        if provider_rate_limited(details):
            return "RATE_LIMITED", retry_not_before(details, now=now), False
        until = service_retry_not_before(details, now=now)
        return "HTTP_" + str(exc.code), until, not until and exc.code in {408, 425, 500, 502, 503, 504}
    cause = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(cause, SafeFetchError):
        code = cause.args[0] if len(cause.args) == 1 else None
        if code == "DNS_UNVERIFIED":
            return "DNS", 0, False
        return "SAFE_TRANSPORT_REJECTED", 0, False
    if isinstance(cause, socket.gaierror):
        return "DNS", 0, cause.errno == socket.EAI_AGAIN
    if isinstance(cause, http.client.IncompleteRead):
        return "INCOMPLETE_RESPONSE", 0, True
    if isinstance(cause, TimeoutError):
        return "TIMEOUT", 0, True
    return type(exc).__name__, 0, isinstance(cause, ConnectionError)


def save_checkpoint(path, encrypted):
    """Atomically replace only the dedicated encrypted progress checkpoint."""
    if path.name != "common-discovery.enc" or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Invalid checkpoint path")
    fd, temporary = tempfile.mkstemp(prefix=".common-discovery-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(encrypted)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def unique_checkpoint_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate checkpoint key")
        result[key] = value
    return result


def run_catalogues(sources, adapters, raw, *, deleted, dedup, secret, checkpoint,
                   decisions, baseline=None, backup_raw=None, clock=time.time, sleep=time.sleep, claim_filter=None):
    """All supplied catalogue adapters feed one pool. Never publish from this function.
    The caller supplies reviewed adapters; no provider credentials are stored in reports.
    """
    from v2.secure_archive import encrypt, decrypt, _read_regular_bounded
    sources = validate_sources(sources)
    from v2.package_a_transaction import authenticated_blocks
    blocked = authenticated_blocks(deleted, dedup, secret)
    if not isinstance(backup_raw, bytes):
        raise ValueError("Independent YEDEKLER inventory required")
    if not isinstance(raw,bytes):
        raise ValueError("Canonical inventory required")
    parse_exclusion_inventory(raw.decode("utf-8-sig"))
    parse_exclusion_inventory(backup_raw.decode("utf-8-sig"))
    if set(adapters) != {s["id"] for s in sources} or any(not callable(a) for a in adapters.values()):
        raise ValueError("Incomplete adapter inventory")
    path = Path(checkpoint)
    if path.name != "common-discovery.enc" or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Invalid checkpoint path")
    binding = digest(json.dumps({"sources": sources, "playlist": digest(raw),
                                 "deleted": digest(deleted), "dedup": digest(dedup),
                                 "backup": digest(backup_raw)}, sort_keys=True, separators=(",", ":")).encode())
    rows, cooldowns = {}, {}
    if path.exists():
        if path.stat().st_size > MAX_CHECKPOINT_BYTES:
            raise ValueError("Checkpoint too large")
        saved = json.loads(decrypt(_read_regular_bounded(path, MAX_CHECKPOINT_BYTES), secret), object_pairs_hook=unique_checkpoint_keys)
        if not isinstance(saved, dict):
            raise ValueError("Invalid checkpoint document")
        if set(saved) != {"schema", "binding", "rows", "cooldowns"} or saved.get("schema") != SCHEMA or saved.get("binding") != binding:
            raise ValueError("Checkpoint revision mismatch")
        rows, cooldowns = saved["rows"], saved["cooldowns"]
        if not isinstance(rows,dict) or not isinstance(cooldowns,dict) or any(type(v) is not int or v<0 for v in cooldowns.values()):
            raise ValueError("Invalid checkpoint state")
        if not set(rows) <= set(adapters) or not set(cooldowns) <= {__import__("urllib.parse",fromlist=["urlsplit"]).urlsplit(s["url"]).hostname for s in sources}:
            raise ValueError("Unexpected checkpoint source")
    for row in rows.values():
        if (not isinstance(row,dict) or row.get("status") not in {"OK","FAILED"}
                or type(row.get("checked_at")) is not int or row["checked_at"]<0
                or (row["status"]=="OK" and not isinstance(row.get("text"),str))
                or (row["status"]=="FAILED" and not isinstance(row.get("reason"),str))):
            raise ValueError("Invalid checkpoint source record")
        if row["status"]=="OK":
            if set(row) != {"status","checked_at","text"}:
                raise ValueError("Unexpected successful checkpoint fields")
            parse_inventory(row["text"])
        elif set(row) != {"status","checked_at","reason"}:
            raise ValueError("Unexpected failed checkpoint fields")
    if not isinstance(decisions, dict) or any(not isinstance(k,str) or len(k)!=64 or any(c not in "0123456789abcdef" for c in k) or v!="REJECT" for k,v in decisions.items()):
        raise ValueError("Decision index required")
    # Permanent rejections are never undone by a later successful catalogue fetch.
    rejected = {key for key, value in decisions.items() if value == "REJECT"}
    if baseline is not None:
        compare(baseline, {"source_audit": []})  # Reject corrupt baseline before adapter I/O.
    loaded, audit = [], []
    scopes = {s["id"]: s.get("scope", "candidate") for s in sources}
    from urllib.parse import urlsplit
    for source in sources:
        name = source["id"]
        host = urlsplit(source["url"]).hostname
        now = int(clock())
        previous = rows.get(name, {})
        if previous.get("status") == "OK" and 0 <= now - previous["checked_at"] < FRESH_SECONDS:
            text = previous["text"]
        elif cooldowns.get(host, 0) > now:
            audit.append({"source": name, "status": "COOLDOWN_PENDING"})
            continue
        else:
            text = None
            for attempt in range(1, MAX_ATTEMPTS + 1):
                try:
                    text, _ = parse_inventory(adapters[name](source))
                    rows[name] = {"status": "OK", "checked_at": int(clock()), "text": text}
                    break
                except (OSError, ValueError, TypeError, http.client.HTTPException, SafeFetchError) as exc:
                    text = None
                    reason, until, retry = failure(exc, int(clock()))
                    rows[name] = {"status": "FAILED", "checked_at": int(clock()), "reason": reason}
                    if until:
                        cooldowns[host] = until
                    if not retry or attempt == MAX_ATTEMPTS:
                        break
                    sleep(attempt)
            payload = json.dumps({"schema": SCHEMA, "binding": binding,
                                  "rows": rows, "cooldowns": cooldowns}).encode()
            encrypted = encrypt(payload, secret)
            if len(encrypted) > MAX_CHECKPOINT_BYTES:
                raise ValueError("Checkpoint too large")
            save_checkpoint(path, encrypted)
        if text is None:
            audit.append({"source": name, "status": "FETCH_FAILED", "reason": rows[name]["reason"]})
            continue
        _, parsed = parse_inventory(text)
        loaded.append((name, text))
        audit.append({"source": name, "status": "PARSED_NOT_PLAYBACK_VERIFIED",
                      "source_url_sha256": digest(source["url"].encode()),
                      "catalogue_sha256": digest(text.encode("utf-8")),
                      "checked_at": rows[name]["checked_at"],
                      "entries": len(parsed), "distinct_stream_urls": len({normalized_url(r["url"]) for r in parsed})})
    report = {"source_audit": audit}
    comparison = compare(baseline, report) if baseline is not None else None
    complete = len(loaded) == len(sources) and not (comparison and comparison["findings"])
    pool = []
    if complete:
        pool, _ = candidate_pool(loaded, raw.decode("utf-8-sig"), scopes, blocked=blocked | rejected,
                                 backup_text=backup_raw.decode("utf-8-sig"), claim_filter=claim_filter)
    return {"status": "METADATA_COMPLETE" if complete else "INCOMPLETE",
            "source_audit": audit, "source_loss_audit": comparison,
            "candidates": pool if complete else [], "publication_allowed": False,
            "scheduler_enabled": False}



def configured_adapters(sources, *, reader=None):
    """Reuse the configured catalogue readers; no new network path is introduced."""
    from v2.package2_connectors import read_catalogue
    def read(source):
        if source.get("connector"):
            text, _ = read_catalogue(source["connector"], source["url"], cooldowns={}, reader=reader, propagate_errors=True)
        else:
            raise ValueError("Approved source connector required")
        return text
    return {source["id"]: read for source in validate_sources(sources)}


def run_configured(sources, raw, *, reader=None, **kwargs):
    return run_catalogues(sources, configured_adapters(sources, reader=reader), raw, **kwargs)


def load_decisions(path, secret):
    """Read the authenticated permanent rejection ledger; missing is not empty."""
    path = Path(path)
    if path.name != "common-decisions.enc" or any(p.is_symlink() for p in (path,*path.parents)) or not path.is_file():
        raise ValueError("Authenticated decision ledger required")
    if path.stat().st_size > MAX_CHECKPOINT_BYTES:
        raise ValueError("Decision ledger too large")
    from v2.secure_archive import _read_regular_bounded
    return decode_decisions(_read_regular_bounded(path, MAX_CHECKPOINT_BYTES), secret)


def decode_decisions(encrypted, secret):
    """Authenticate and validate the same decision format in runtime and readback."""
    from v2.secure_archive import decrypt
    import re

    if not isinstance(encrypted, bytes) or not 0 < len(encrypted) <= MAX_CHECKPOINT_BYTES:
        raise ValueError("Invalid encrypted decision ledger size")
    doc = json.loads(decrypt(encrypted, secret), object_pairs_hook=unique_checkpoint_keys)
    if not isinstance(doc, dict) or doc.get("schema") != "MADSC55-COMMON-DECISIONS-1":
        raise ValueError("Decision schema mismatch")
    rows = doc.get("decisions")
    if not isinstance(rows, dict) or any(
        not re.fullmatch(r"[a-f0-9]{64}", k) or v != "REJECT" for k, v in rows.items()
    ):
        raise ValueError("Invalid permanent decision")
    return rows


def prepare_owner_publication(raw, candidates, expected_sha, output, connector, *,
                              deleted, dedup, secret, owner_spec, independent_review, backup_raw=None):
    """Opt-in proposal only. The existing final gate still owns admission and merge.
    Independent review is a trusted caller boundary, not a discovery-row claim.
    """
    from v2.turkic_auto_pipeline import require_owner
    from v2.block3_publish_transaction import publish
    from v2.block3_turkic_admission import verified
    from v2.package6_setup_security import guarded_inventory_candidates
    require_owner(owner_spec)
    if digest(raw)!=expected_sha:
        raise ValueError("Stale publication source")
    candidates=guarded_inventory_candidates(candidates,raw,backup_raw,deleted=deleted,dedup=dedup,secret=secret)
    from v2.package_a_transaction import authenticated_blocks
    blocked = authenticated_blocks(deleted, dedup, secret)
    accepted = []
    for row in candidates:
        if not verified(row, blocked):
            continue
        if independent_review(row) is not True:
            continue
        if not row.get("logo"):
            continue
        accepted.append(row)
    return publish(raw, accepted, expected_sha, output, connector,
                   deleted=deleted, dedup=dedup, secret=secret, backup_raw=backup_raw)



def independent_source_review(candidate, rights, evidence, *, now, source_audit):
    """Match independently authenticated evidence, never candidate-supplied flags.

    The caller must authenticate the evidence document before invoking this
    pure verifier. No network or publication is performed here.
    """
    from v2.stage1_metadata_refresh import public_asset
    import math
    if not all(isinstance(x, dict) for x in (candidate, rights, evidence)):
        return False
    url = candidate.get("url")
    if not isinstance(url, str) or not url:
        return False
    name = candidate.get("name")
    source_ids = candidate.get("source_ids")
    if (not isinstance(name, str) or not name.strip() or not isinstance(source_ids, list)
            or not source_ids or any(not isinstance(i,str) or not i for i in source_ids)
            or not isinstance(source_audit,list)):
        return False
    key = digest(url.encode())
    grant = rights.get(key)
    proof = evidence.get(key)
    if not isinstance(grant, dict) or not isinstance(proof, dict):
        return False
    if proof.get("url_sha256") != key or grant.get("url_sha256") != key:
        return False
    source = proof.get("source_page")
    publisher = proof.get("publisher_page")
    if not public_asset(source) or not public_asset(publisher):
        return False
    from urllib.parse import urlsplit
    source_host = urlsplit(source).hostname.rstrip(".")
    publisher_host = urlsplit(publisher).hostname.rstrip(".")
    if (source_host == publisher_host or source_host.endswith("." + publisher_host)
            or publisher_host.endswith("." + source_host)):
        return False
    source_id = proof.get("source_id")
    if source_id not in source_ids or proof.get("observed_channel_name") != name:
        return False
    matches = [row for row in source_audit if isinstance(row,dict) and row.get("source")==source_id]
    if len(matches)!=1:
        return False
    observation=matches[0]
    import re
    content_digest=observation.get("catalogue_sha256")
    if (observation.get("status")!="PARSED_NOT_PLAYBACK_VERIFIED"
            or observation.get("source_url_sha256")!=digest(source.encode())
            or not isinstance(content_digest,str) or not re.fullmatch(r"[a-f0-9]{64}",content_digest)
            or proof.get("catalogue_sha256")!=content_digest):
        return False
    observed_at=observation.get("checked_at")
    checked = proof.get("checked_at")
    expiry = grant.get("expires_at")
    if any(type(x) not in (int, float) or not math.isfinite(x) for x in (now, checked, expiry, observed_at)):
        return False
    return (0 <= now - checked <= FRESH_SECONDS and 0 <= now - observed_at < FRESH_SECONDS and now < expiry
            and publisher == grant.get("publisher_page")
            and isinstance(grant.get("authorization_reference"), str)
            and bool(grant["authorization_reference"].strip())
            and proof.get("authorization_reference") == grant["authorization_reference"]
            and grant.get("distribution_rights_verified") is True
            and proof.get("publisher_identity_verified") is True
            and proof.get("source_origin_verified") is True
            and proof.get("distribution_rights_verified") is True)


def review_snapshot_candidates(snapshot, rights, evidence, *, now):
    """Require the original authenticated evidence map and fresh candidate proof."""
    if (not isinstance(snapshot, dict) or not isinstance(evidence, dict)
            or snapshot.get("evidence_sha256") != digest(json.dumps(evidence, sort_keys=True).encode())
            or not isinstance(snapshot.get("candidates"), list)
            or not isinstance(snapshot.get("sources"), list)):
        raise ValueError("Stale independent source evidence")
    return [row for row in snapshot["candidates"]
            if independent_source_review(row, rights, evidence, now=now, source_audit=snapshot["sources"])]


def load_independent_source_evidence(path, secret):
    """Read a dedicated authenticated evidence document; never fabricate one."""
    path = Path(path)
    if path.name != "common-independent-evidence.enc" or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Invalid independent evidence path")
    from v2.secure_archive import decrypt, _read_regular_bounded
    doc = json.loads(decrypt(_read_regular_bounded(path, MAX_CHECKPOINT_BYTES), secret),
                     object_pairs_hook=unique_checkpoint_keys)
    if not isinstance(doc, dict) or set(doc) != {"schema", "evidence"} or doc["schema"] != "MADSC55-INDEPENDENT-SOURCE-1" or not isinstance(doc["evidence"], dict):
        raise ValueError("Invalid independent evidence document")
    return doc["evidence"]


def production_snapshot(root, env, *, deleted, dedup, reader=None):
    """Single metadata runtime, with authenticated inputs before source requests."""
    from v2.package7_manual_discovery import require_owner_context
    from v2.package7_production_proposal import rights_registry, historical_blocks
    from v2.secure_archive import atomic_write
    from v2.discover import LIVE, BACKUPS, SOURCES, MAX_BYTES
    root=Path(root).resolve()
    require_owner_context(env,json.loads((root/"v2/tasks/state.json").read_text()))
    from v2.package8_repository_inputs import sealed_runtime_inputs
    env, authenticated_deleted, authenticated_dedup, decisions = sealed_runtime_inputs(root, env)
    if (deleted, dedup) != (authenticated_deleted, authenticated_dedup):
        raise ValueError("Unbound common discovery archive inputs")
    secret=env["V2_ARCHIVE_PASSPHRASE"]
    temp=Path(env["RUNNER_TEMP"]).resolve()
    if not temp.is_dir() or temp==root or root in temp.parents:
        raise ValueError("Private isolated runner storage required")
    rights=rights_registry(env)
    evidence=load_independent_source_evidence(temp/"common-independent-evidence.enc",secret)
    historical=historical_blocks(root,temp)
    decisions.update({h:"REJECT" for h in historical})
    from v2.secure_archive import encrypt, decrypt, _read_regular_bounded
    raw=_read_regular_bounded(root/LIVE.name,MAX_BYTES)
    backup=_read_regular_bounded(root/BACKUPS.name,MAX_BYTES)
    parse_exclusion_inventory(raw.decode("utf-8-sig"))
    sources_raw=(root/"v2/config/sources.json").read_bytes()
    sources=json.loads(sources_raw)["sources"]
    inventory=reviewed_provider_inventory(sources,env,{})
    baseline_path=temp/"common-source-baseline.enc"
    baseline=json.loads(decrypt(_read_regular_bounded(baseline_path,MAX_CHECKPOINT_BYTES),secret),
                        object_pairs_hook=unique_checkpoint_keys)
    audit=baseline.get("source_audit") if isinstance(baseline,dict) else None
    if (not isinstance(audit,list) or len(audit)!=len(sources)
            or any(not isinstance(r,dict) for r in audit)
            or {r.get("source") for r in audit}!={s["id"] for s in sources}
            or any(r.get("status")!="PARSED_NOT_PLAYBACK_VERIFIED" or type(r.get("distinct_stream_urls",r.get("entries"))) is not int or r.get("distinct_stream_urls",r.get("entries"))<=0 for r in audit)) :
        raise ValueError("Complete authenticated source baseline required")
    adapters=configured_adapters(sources, reader=reader)
    report=run_catalogues(sources,adapters,raw,deleted=deleted,dedup=dedup,secret=secret,
                          checkpoint=temp/"common-discovery.enc",decisions=decisions,baseline=baseline,backup_raw=backup)
    if report["status"]!="METADATA_COMPLETE":
        raise ValueError("Incomplete common source snapshot")
    inventory = reconcile_provider_coverage(inventory, report["source_audit"], {})
    from v2.catalogue_repository_coverage import named_catalogue_coverage
    named_coverage = named_catalogue_coverage(sources,{r["source"]:r["status"] for r in report["source_audit"]})
    candidates=[r for r in report["candidates"] if independent_source_review(r, rights, evidence, now=time.time(), source_audit=report["source_audit"])]
    snapshot={"schema":2,"base_sha256":digest(raw),"backup_sha256":digest(backup),
              "deleted_sha256":digest(deleted),"dedup_sha256":digest(dedup),
              "sources":report["source_audit"],"provider_inventory":inventory,"candidates":candidates,
              "named_catalogue_coverage":named_coverage,
              "source_config_sha256":digest(sources_raw),
              "rights_sha256":digest(json.dumps(rights,sort_keys=True).encode()),
              "evidence_sha256":digest(json.dumps(evidence,sort_keys=True).encode()),
              "decision_sha256":digest(json.dumps(decisions,sort_keys=True).encode())}
    atomic_write(temp/"common-candidate-snapshot.enc",encrypt(json.dumps(snapshot,sort_keys=True).encode(),secret))
    return {"status":"METADATA_COMPLETE","candidate_count":len(candidates),"scheduler_enabled":False,"publication_allowed":False}


def reviewed_setup_metadata_batch(inventory, *, api=None, reader=None, cooldowns=None, clock=time.time):
    """Fixed, bounded connectivity metadata only. No channel search, no media
    and no acceptance promotion. Uses existing reviewed endpoint contracts."""
    from v2.source_live_readonly import reviewed_optional_connectivity
    kwargs={"cooldowns":cooldowns,"clock":clock}
    if api is not None: kwargs["api"]=api
    if reader is not None: kwargs["reader"]=reader
    return reviewed_optional_connectivity(inventory, **kwargs)


def reviewed_provider_inventory(sources, env, state):
    """Describe every provider, including unavailable and retired routes.
    Metadata search results are never implicitly converted to stream URLs.
    """
    from v2.package2_provider_routing import capability_plan, identity_providers
    from v2.source_setup_contracts import NEUTRAL_ROUTES
    identities = identity_providers()
    plan=capability_plan()
    configured=validate_sources(sources)
    result={provider:dict(row,catalogues=[],live_verified=False)
            for provider,row in plan.items()}
    for source in configured:
        provider=source.get("connector")
        if provider not in result:
            raise ValueError("Unregistered common source")
        result[provider]["catalogues"].append(source["id"])
    for provider,row in result.items():
        row["metadata_route_configured"]=row["mode"] in {"SCOPED_API","PAGINATED_METADATA","REVIEWED_SNIPPET"}
        row["identity_route_configured"] = provider in identities
        row["neutral_route_configured"] = provider in NEUTRAL_ROUTES and row["mode"] != "RETIRED"
        row["coverage_verified"]=False
        row["catalogue_configured"]=bool(row["catalogues"])
        row["requires_reviewed_source"]=not row["catalogue_configured"] and row["mode"]!="RETIRED"
        row["publication_allowed"]=False
    return result


def reviewed_metadata(provider, query_or_identifier, env, state, *, cooldowns, read, clock=time.time, complete_pages=False):
    """Route reviewed metadata through the common owner-gated engine.
    A response is metadata only; a separately approved catalogue is required.
    """
    from v2.package7_manual_discovery import require_owner_context
    from v2.package2_provider_routing import capability_plan,search_metadata,paginated_metadata,reviewed_snippet,PAGINATED_PROVIDERS
    require_owner_context(env,state)
    plan=capability_plan()[provider]
    mode=plan["mode"]
    if type(complete_pages) is not bool:
        raise ValueError("Invalid metadata coverage request")
    if complete_pages and provider not in PAGINATED_PROVIDERS:
        return {"status":"PAGINATION_UNAVAILABLE","rows":[],"pagination_complete":False,"publication_allowed":False,"channel_acceptance":False}
    if mode=="REVIEWED_SNIPPET":
        report=reviewed_snippet(provider,query_or_identifier,env,state,read=read)
    elif mode=="PAGINATED_METADATA" or complete_pages:
        report=paginated_metadata(provider,query_or_identifier,env,state,cooldowns=cooldowns,read=read,clock=clock)
    elif mode=="SCOPED_API":
        report=search_metadata(provider,query_or_identifier,env,state,cooldowns=cooldowns,read=read,clock=clock)
    else:
        return {"status":mode,"rows":[],"publication_allowed":False,"channel_acceptance":False}
    return dict(report,publication_allowed=False,channel_acceptance=False,
                source_access=plan["access"],required_configuration=plan["required_keys"])


def prepare_metadata_batch(requests, *, setup_reader=None):
    """Validate the entire explicit request plan before any provider I/O."""
    import re
    from v2.package2_provider_routing import capability_plan, PAGINATED_PROVIDERS
    from v2.private_source_clients import QUERIES
    plan=capability_plan()
    if not isinstance(requests,dict) or not set(requests)<=set(plan):
        raise ValueError("Unknown provider in metadata batch")
    from v2.source_setup_contracts import NEUTRAL_ROUTES
    for provider,spec in requests.items():
        if isinstance(spec, dict) and set(spec) == {"neutral_setup"}:
            if (spec["neutral_setup"] is not True or provider not in NEUTRAL_ROUTES
                    or plan[provider]["mode"] != "REVIEWED_CATALOGUE_ONLY"
                    or not callable(setup_reader)):
                raise ValueError("Invalid fixed setup request")
            continue
        if (isinstance(spec, dict) and set(spec) == {"identity"}):
            from v2.package2_provider_routing import identity_route
            identity_route(provider, spec["identity"])
            continue
        if (not isinstance(spec,dict) or set(spec)!={"target","complete_pages"}
                or type(spec["complete_pages"]) is not bool or not isinstance(spec["target"],str)):
            raise ValueError("Invalid metadata batch request")
        mode=plan[provider]["mode"]
        target=spec["target"]
        if mode=="REVIEWED_SNIPPET":
            pattern=r"[0-9a-fA-F]{1,64}" if provider=="gist" else r"[1-9][0-9]{0,18}"
            if not re.fullmatch(pattern,target) or spec["complete_pages"]:
                raise ValueError("Invalid reviewed snippet request")
        elif mode in {"SCOPED_API","PAGINATED_METADATA"}:
            if target not in QUERIES or (spec["complete_pages"] and provider not in PAGINATED_PROVIDERS):
                raise ValueError("Invalid scoped search request")
        else:
            raise ValueError("Provider requires a reviewed catalogue, not metadata search")
    return plan


def reviewed_metadata_batch(requests, env, state, *, cooldowns, read, clock=time.time, setup_reader=None):
    """One owner-gated metadata plan; never treat metadata rows as playable channels."""
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(env,state)
    prepare_metadata_batch(requests, setup_reader=setup_reader)
    if not isinstance(cooldowns,dict) or any(type(v) is not int or v<0 for v in cooldowns.values()):
        raise ValueError("Invalid provider cooldowns")
    from v2.package2_provider_routing import (
        identity_route, reviewed_collection_identity, reviewed_repository_identity)
    result={}
    # The same API may be reachable through a search route, snippet or catalogue.
    from v2.source_setup_contracts import neutral_observation
    from v2.package2_provider_routing import provider_cooldown_family
    for provider,spec in requests.items():
        family = provider_cooldown_family(provider,env)
        if max(cooldowns.get(key, 0) for key in family)>clock():
            result[provider]={"status":"COOLDOWN_ACTIVE","row_count":0,"pagination_complete":False}
            continue
        try:
            if "neutral_setup" in spec:
                report = neutral_observation(provider, setup_reader, clock)
                if "retry_not_before" in report:
                    cooldowns[provider] = report["retry_not_before"]
            elif "identity" in spec:
                route = identity_route(provider, spec["identity"])
                verify = reviewed_collection_identity if route == "collection" else reviewed_repository_identity
                report = verify(provider, spec["identity"], env, state, read=read)
            else:
                report=reviewed_metadata(provider,spec["target"],env,state,cooldowns=cooldowns,
                                         read=read,clock=clock,complete_pages=spec["complete_pages"])
            result[provider]={"status":report["status"],"row_count":len(report.get("rows",[])),
                              "pagination_complete":report.get("pagination_complete") is True}
        except HTTPError as exc:
            reason,until,_=failure(exc,clock())
            if until:
                cooldowns[provider]=until
            result[provider]={"status":reason,"row_count":0,"pagination_complete":False}
        except (OSError, http.client.HTTPException, SafeFetchError) as exc:
            reason, _, _ = failure(exc, clock())
            if reason not in {"DNS", "TIMEOUT", "INCOMPLETE_RESPONSE", "SAFE_TRANSPORT_REJECTED"}:
                reason = "METADATA_UNVERIFIED"
            result[provider]={"status":reason,"row_count":0,"pagination_complete":False}
        except (ValueError, KeyError, TypeError, AttributeError):
            result[provider]={"status":"METADATA_UNVERIFIED","row_count":0,"pagination_complete":False}
    return result


def reconcile_provider_coverage(inventory, source_audit, metadata_audit):
    """Join all configured providers, including unrequested, failed and retired ones."""
    from v2.source_loss_audit import index
    observed=index({"source_audit":source_audit})
    expected=[sid for row in inventory.values() for sid in row["catalogues"]]
    if len(expected)!=len(set(expected)) or set(expected)!=set(observed) or not set(metadata_audit)<=set(inventory):
        raise ValueError("Provider coverage inventory mismatch")
    result={}
    for provider,row in inventory.items():
        statuses={sid:observed[sid]["status"] for sid in row["catalogues"]}
        meta=metadata_audit.get(provider,{"status":"NOT_REQUESTED","row_count":0,"pagination_complete":False})
        result[provider]=dict(row,catalogue_statuses=statuses,metadata_observation=meta,
                              configured_catalogues_observed=bool(statuses) and
                                  all(v=="PARSED_NOT_PLAYBACK_VERIFIED" for v in statuses.values()),
                              full_provider_acceptance=False,coverage_verified=False,publication_allowed=False)
    return result


def review_all_sources(sources, raw, env, state, *, metadata_requests, metadata_reader, cooldowns,
                       catalogue_reader=None, setup_reader=None, clock=time.time, **kwargs):
    """Explicit, held-by-default common review; catalogues and search evidence stay separate."""
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(env,state)
    prepare_metadata_batch(metadata_requests, setup_reader=setup_reader)
    if not isinstance(cooldowns,dict) or any(type(v) is not int or v<0 for v in cooldowns.values()):
        raise ValueError("Invalid provider cooldowns")
    inventory=reviewed_provider_inventory(sources,env,state)
    report=run_configured(sources,raw,reader=catalogue_reader,clock=clock,**kwargs)
    metadata=reviewed_metadata_batch(metadata_requests,env,state,cooldowns=cooldowns,
                                     read=metadata_reader,clock=clock,setup_reader=setup_reader)
    from v2.catalogue_repository_coverage import named_catalogue_coverage
    return dict(report,provider_inventory=reconcile_provider_coverage(inventory,report["source_audit"],metadata),
                named_catalogue_coverage=named_catalogue_coverage(sources,{r["source"]:r["status"] for r in report["source_audit"]}),
                metadata_and_catalogue_acceptance=False,publication_allowed=False,scheduler_enabled=False)
