"""One-shot Package 8 discovery; no publication or archive mutation."""
import hashlib
import json
import os
import re
import time
from pathlib import Path
from v2.package7_manual_discovery import archive_inputs, decode_archive
from v2.package_b_readonly_acceptance import verified_decision_blob, archive_coverage
from v2.package7_production_proposal import historical_blocks, personal_candidate_receipt
from v2.package8_workflow import configured_rights, write_personal_candidate_stage
from v2.package8_repository_inputs import repository_inputs
from v2.package3_common_engine import run_catalogues, configured_adapters, independent_source_review, load_independent_source_evidence
from v2.owner_metadata_filter import target_channel, excluded_metadata, eligible_catalogue_channel, only_target_languages, TURKISH_LANGUAGES
from v2.stage1_metadata_refresh import fetch, directory_index, directory_match, confirm, image_decode
from v2.stage2_unified_runner import catalogue_identity, publisher_identity
from v2.package8_media_quality import review_stream
from v2.secure_archive import atomic_write
from v2.shared_url_identity import normalized_url, url_hashes
from v2.package_a_transaction import authenticated_blocks
from v2.yedekler_quality_review import get_quality_decoder

def require_context(env, state):
    if state.get("owner_scope_20261222",{}).get("channel_testing_on_hold") is True:
        raise ValueError("OWNER setup-first authorization: no live discovery or channel tests")
    plan = state["owner_system_first_plan_20261208"]
    receipt = state.get("package8_manual_review_20261222") or {}
    workflow = ".github/workflows/package8-live-discovery.yml"
    if (env.get("GITHUB_EVENT_NAME") != "workflow_dispatch" or env.get("GITHUB_REF") != "refs/heads/main"
        or env.get("GITHUB_REPOSITORY") != "Madsc55/MADSC55-TV-V2"
        or env.get("V2_PACKAGE8_OWNER_APPROVED") != "true"
        or env.get("GITHUB_RUN_ATTEMPT") != "1"
        or env.get("GITHUB_ACTOR") != "Madsc55"
        or env.get("GITHUB_TRIGGERING_ACTOR") != "Madsc55"
        or env.get("GITHUB_WORKFLOW_REF") != f"Madsc55/MADSC55-TV-V2/{workflow}@refs/heads/main"
        or receipt.get("authorized") is not True
        or receipt.get("workflow") != workflow
        or receipt.get("scheduler_enabled") is not False
        or receipt.get("publication_allowed") is not False
        or plan.get("owner_authorized_package") != 8
        or plan.get("owner_section2_authorized") is not True
        or plan.get("channel_search_enabled") is not False
        or plan.get("section2_enabled") is not False
        or plan.get("scheduler_enabled") is not False
        or plan.get("channel_transfer_enabled") is not False
        or plan.get("epg_cancelled") is not True):
        raise ValueError("Package 8 authorization unavailable")

REVIEW_BATCH_SIZE = 8

def review_batch(eligible, binding, *, offset_text, expected_digest=""):
    if not isinstance(offset_text, str) or not re.fullmatch(r"0|[1-9][0-9]{0,8}", offset_text):
        raise ValueError("Invalid review offset")
    offset = int(offset_text)
    if offset % REVIEW_BATCH_SIZE or (offset and not expected_digest):
        raise ValueError("A continuation requires the reviewed pool digest and batch boundary")
    if not isinstance(expected_digest, str) or (expected_digest and not re.fullmatch(r"[a-f0-9]{64}", expected_digest)):
        raise ValueError("Invalid reviewed pool digest")
    identities = [normalized_url(row.get("url")) for row in eligible]
    if any(not x for x in identities) or len(set(identities)) != len(identities):
        raise ValueError("Ambiguous candidate pool")
    ordered = [row for _, row in sorted(zip(identities, eligible), key=lambda pair: pair[0])]
    digest = hashlib.sha256(json.dumps([binding, ordered], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if expected_digest and digest != expected_digest:
        raise ValueError("Review pool changed; restart with fresh OWNER approval")
    if offset and offset >= len(ordered):
        raise ValueError("Review offset outside candidate pool")
    next_offset = offset + REVIEW_BATCH_SIZE
    return ordered[offset:next_offset], {"pool_sha256": digest, "offset": offset,
            "eligible": len(ordered), "next_offset": next_offset if next_offset < len(ordered) else None}


# OWNER 2026-12-23: the six country-specific discovery tasks are cancelled.
# CY and CY-NORTH are both excluded to avoid re-entering through catalogue aliases.
CANCELLED_COUNTRIES = frozenset({"CY", "CY-NORTH", "AZ", "TM", "KZ", "UZ", "KG"})
CANCELLED_SOURCE_IDS = frozenset({"iptv-org-cy-turkish-filtered"})


def cancelled_claim(source, row):
    country = row.get("country") or ""
    if not isinstance(country, str):
        return True
    country = country.strip().upper()
    if country and not re.fullmatch(r"[A-Z]{2}|CY-NORTH", country):
        return True  # Do not treat ambiguous origins as diaspora.
    # An explicit catalogue ID suffix is a conservative exclusion hint too.
    # Do not use suffixes as positive identity evidence.
    tvg_id = row.get("tvg_id") or ""
    suffix = tvg_id.rsplit(".", 1)[-1].upper() if isinstance(tvg_id, str) and "." in tvg_id else ""
    return (source in CANCELLED_SOURCE_IDS or country in CANCELLED_COUNTRIES
            or suffix in CANCELLED_COUNTRIES)


def allowed_claim(source, row):
    return not cancelled_claim(source, row)


def scope(row):
    if not target_channel(row) or excluded_metadata(row) or cancelled_claim("", row):
        return None
    country = row.get("country")
    languages = row.get("languages") or row.get("language")
    if languages and not only_target_languages(languages, TURKISH_LANGUAGES):
        return None
    if country == "TR":
        return "8.1"
    # Country-less or other origin requires explicit Turkish-language metadata;
    # neither geographic origin nor an unverified name establishes diaspora.
    return "8.4" if languages else None


def active_sources(root):
    """Preserve old receipts, but never fetch dedicated cancelled-country sources."""
    folder = root / "v2/config"
    sources = json.loads((folder / "sources.json").read_bytes())["sources"]
    inventory = json.loads((folder / "catalogue_access_inventory.json").read_bytes())
    dispositions = inventory["readonly_catalogue_dispositions"]
    return [s for s in sources if dispositions.get(s["id"]) not in
            {"KALICI_404_PASIF", "PASSIVE_ALIAS"}
            and s["id"] not in CANCELLED_SOURCE_IDS
            and s.get("scope", "").upper() not in CANCELLED_COUNTRIES]


def source_acceptance_summary(sources, audit):
    """Match configured catalogue evidence exactly; emit only aggregate counts."""
    if not isinstance(sources, list) or not sources or not isinstance(audit, list):
        raise ValueError("Invalid catalogue evidence inventory")
    expected = {}
    for entry in sources:
        name, url = entry.get("id"), entry.get("url")
        if not isinstance(name, str) or not name or name in expected or not isinstance(url, str):
            raise ValueError("Invalid configured catalogue identity")
        expected[name] = hashlib.sha256(url.encode()).hexdigest()
    counts = {"configured": len(expected), "parsed": 0, "fetch_failed": 0, "cooldown": 0}
    seen = set()
    for row in audit:
        if not isinstance(row, dict):
            raise ValueError("Invalid catalogue observation")
        name, status = row.get("source"), row.get("status")
        if not isinstance(name, str) or name in seen or name not in expected:
            raise ValueError("Unbound or duplicate catalogue observation")
        seen.add(name)
        if status == "PARSED_NOT_PLAYBACK_VERIFIED":
            if row.get("source_url_sha256") != expected[name]:
                raise ValueError("Catalogue evidence belongs to a different source")
            counts["parsed"] += 1
        elif status == "FETCH_FAILED":
            counts["fetch_failed"] += 1
        elif status == "COOLDOWN_PENDING":
            counts["cooldown"] += 1
        else:
            raise ValueError("Unexpected catalogue observation status")
    counts["missing"] = len(expected) - len(seen)
    return counts


def _bootstrap_catalogues(root, temp, env, report):
    """Count provisional metadata only. Never substitute snapshots for the decision ledger."""
    from tempfile import TemporaryDirectory
    from v2.package8_repository_inputs import NAMES
    from v2.secure_archive import encrypt
    from v2.stream_health_job import exclusion_secret, snapshot_documents

    if (env.get("V2_PACKAGE8_BATCH_OFFSET") != "0" or env.get("V2_PACKAGE8_POOL_SHA256")
            or env.get("V2_ARCHIVE_INPUT_MODE", "base64") != "base64"):
        raise ValueError("Bootstrap requires a fresh metadata-only review")
    secret = exclusion_secret(env)
    report.update(stage="BOOTSTRAP_EXCLUSIONS", decision_memory_verified=False,
                  historical_28844_import_verified=False, publication_authorized=False,
                  authorized_candidates=0, media_review_allowed=False, scheduler_enabled=False)
    docs = snapshot_documents(root)
    archives = [encrypt(json.dumps(docs[name][0], sort_keys=True).encode(), secret)
                for name in NAMES[:2]]
    pins = {name + "_SHA256": hashlib.sha256(blob).hexdigest()
            for name, blob in zip(NAMES[:2], archives)}
    coverage = archive_coverage(*archives, dict(pins, V2_ARCHIVE_PASSPHRASE=secret))
    counts = [docs[name][1] for name in NAMES[:2]]
    if (not coverage.get("all_record_hashes_covered")
            or coverage.get("archived_record_counts") != counts or min(counts) < 1):
        raise ValueError("Snapshot exclusions incomplete")
    historical = historical_blocks(root, temp)
    if not historical:
        raise ValueError("Historical exclusions unavailable")
    report["snapshot_records"] = dict(zip(NAMES[:2], counts))
    sources = active_sources(root)
    raw = (root / "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
    backup = (root / "YEDEKLER_PLAYLISTESI.m3u8").read_bytes()
    report["stage"] = "BOOTSTRAP_CATALOGUES"
    # Disposable checkpoint, isolated from authenticated review and continuation.
    with TemporaryDirectory(dir=temp) as private:
        result = run_catalogues(
            sources, configured_adapters(sources), raw, deleted=archives[0], dedup=archives[1],
            secret=secret, checkpoint=Path(private) / "common-discovery.enc",
            decisions={key: "REJECT" for key in historical}, backup_raw=backup, claim_filter=allowed_claim)
    summary = source_acceptance_summary(sources, result["source_audit"])
    report["source_coverage"] = summary
    if result["status"] != "METADATA_COMPLETE" or summary["parsed"] != summary["configured"]:
        raise ValueError("Incomplete bootstrap catalogue snapshot")
    # These may still overlap the unavailable decision ledger. No rows, hashes,
    # continuation token or stream URLs may pass into media review or export.
    report.update(stage="BOOTSTRAP_METADATA_ONLY", provisional_count=len(result["candidates"]),
                  full_review_blocked=True)


def personal_page_receipts(root):
    """Reuse exact historically observed HTTPS publisher pages as review hints.

    Header reachability is never identity, playback, or publication proof.
    A fresh exact publisher-page/stream match is still mandatory.
    """
    from v2.diaspora_publisher_pages import PAGES
    fixed = {hashlib.sha256(page.encode()).hexdigest() for _, page, _ in PAGES}
    path = root / "v2/reports/historical-publisher-page-connection-recheck-20261207.json"
    try:
        receipt = json.loads(path.read_bytes())
        if (receipt.get("scope") != "RECONSTRUCTED_HISTORICAL_PUBLISHER_PAGE_HEADERS_ONLY"
                or receipt.get("page_bodies_read") is not False
                or receipt.get("stream_requested") is not False
                or not isinstance(receipt.get("results"), list)):
            return fixed
        for row in receipt["results"]:
            if not isinstance(row, dict):
                continue
            digest = row.get("page_sha256")
            if (isinstance(digest, str) and re.fullmatch(r"[a-f0-9]{64}", digest)
                    and (row.get("status") == "PUBLISHER_HTML_REACHABLE"
                         or row.get("same_publisher_recheck") == "PUBLISHER_HTML_REACHABLE")):
                fixed.add(digest)
    except (OSError, ValueError, TypeError):
        pass
    return fixed


def personal_metadata_candidates(candidates, index, blocked, *, page_receipts=(), reasons=None):
    """Public HLS review hints from known publisher hosts or exact page receipts."""
    from urllib.parse import urlsplit
    from v2.official_youtube_links import PUBLISHERS
    known = {(urlsplit(site).hostname or "").lower().removeprefix("www.") for _, site, _ in PUBLISHERS}
    def count(reason):
        if reasons is not None:
            reasons[reason] = reasons.get(reason, 0) + 1
    eligible = []
    for candidate in candidates:
        url = candidate["url"]
        if not normalized_url(url) or url_hashes(url) & blocked or cancelled_claim(candidate.get("source"), candidate):
            count("INVALID_OR_ARCHIVED_URL")
            continue
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.path.lower().endswith(".m3u8") or parsed.username or parsed.password:
            count("NOT_PUBLIC_HTTPS_HLS")
            continue
        channel = eligible_catalogue_channel(index, url)
        if not channel or not scope(channel):
            count("CHANNEL_SCOPE_OR_PROTECTION_NOT_VERIFIED")
            continue
        match = directory_match(dict(url=url, tvg_id=""), index)
        cat = catalogue_identity(dict(url=url, tvg_id=""),index)
        if not match or not cat or not cat[1]:
            count("EXACT_DIRECTORY_IDENTITY_MISSING")
            continue
        site = match[1]
        host = (urlsplit(site).hostname or "").lower().removeprefix("www.")
        if (urlsplit(site).scheme != "https" or
                (host not in known and hashlib.sha256(site.encode()).hexdigest() not in page_receipts)):
            count("PUBLISHER_PAGE_NOT_IN_REVIEW_ROSTER")
            continue
        count("ELIGIBLE_FOR_FRESH_PUBLISHER_CHECK")
        eligible.append(candidate)
    return eligible

def run_personal_review(root, temp, env, report, deleted, dedup, decisions, blocked, secret):
    """Manual public-player diagnostics, with zero publication or distribution claims."""
    from v2.package8_media_quality import personal_playback_review
    raw = (root/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
    backup = (root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes()
    sources = active_sources(root)
    report.update(stage="PERSONAL_CATALOGUES", publication_authorized=False,
                  distribution_rights_verified=False, media_review_scope="PERSONAL_OBSERVATION_ONLY",
                  personal_playback_observed=0, personal_playback_attempted=0, authorized_candidates=0,
                  personal_candidates_staged=0)
    result = run_catalogues(sources, configured_adapters(sources), raw, deleted=deleted, dedup=dedup,
                           secret=secret, checkpoint=temp/"common-discovery.enc", decisions=decisions, backup_raw=backup, claim_filter=allowed_claim)
    counts = source_acceptance_summary(sources, result["source_audit"])
    report["source_coverage"] = counts
    if result["status"] != "METADATA_COMPLETE" or counts["parsed"] != counts["configured"]:
        raise ValueError("Incomplete catalogue snapshot")
    report["metadata_candidates"] = len(result["candidates"])
    index = directory_index(*(json.loads(fetch("https://iptv-org.github.io/api/"+n+".json",25_000_000))
                              for n in ("channels","streams","logos")))
    reasons = {}
    eligible = personal_metadata_candidates(result["candidates"], index, blocked,
                                            page_receipts=personal_page_receipts(root), reasons=reasons)
    report["personal_metadata_reasons"] = reasons
    report["personal_publisher_check_rejected"] = 0
    binding = {"mode":"PERSONAL_OBSERVATION_ONLY", "playlist":hashlib.sha256(raw).hexdigest(),
               "backup":hashlib.sha256(backup).hexdigest(), "archived":report["authenticated_inputs"],
               "blocked":sorted(blocked),
               "sources":sorted((r["source"],r.get("catalogue_sha256")) for r in result["source_audit"])}
    batch, continuation = review_batch(eligible,binding,offset_text=env.get("V2_PACKAGE8_BATCH_OFFSET",""),
                                       expected_digest=env.get("V2_PACKAGE8_POOL_SHA256",""))
    report["batch"] = continuation
    staged=[]
    for candidate in batch:
        url = candidate["url"]
        channel = eligible_catalogue_channel(index,url)
        cat = catalogue_identity(dict(url=url,tvg_id=""),index)
        if not allowed_claim(candidate.get("source"), candidate) or not channel or not scope(channel) or not cat or not cat[1]:
            continue
        try:
            proof = publisher_identity(dict(url=url,tvg_id=""),index)
            if proof.get("publisher_url_confirmed") is not True or proof.get("channel_id") != cat[0]:
                report["personal_publisher_check_rejected"] += 1
                continue
        except (ValueError, OSError):
            report["personal_publisher_check_rejected"] += 1
            continue
        exe = get_quality_decoder()
        if not exe:
            raise ValueError("Decoder unavailable")
        from faster_whisper import WhisperModel
        model = WhisperModel("base",device="cpu",compute_type="int8")
        report["stage"] = "PERSONAL_MEDIA"
        row = dict(channel,url=url,url_sha256=hashlib.sha256(url.encode()).hexdigest(),
                   channel_id=cat[0],distribution_rights_verified=False,publisher_url_confirmed=True)
        report["personal_playback_attempted"] += 1
        try:
            observed = personal_playback_review(row,cat,exe,model,set(),blocked,publisher_proof=proof)
            report["personal_playback_observed"] += int(observed["personal_playback_observed"])
            if observed["personal_playback_observed"]:
                match=directory_match(dict(url=url,tvg_id=""),index)
                if match:
                    logo=confirm(dict(url=url,tvg_id="",logo="",position=0,record_sha256=row["url_sha256"]),
                                 match,{},decode_logo=image_decode)
                    try:
                        personal_candidate_receipt(raw,backup,[(row,observed,proof,logo)],blocked)
                    except (ValueError,TypeError):
                        report["personal_logo_or_identity_rejected"]=report.get("personal_logo_or_identity_rejected",0)+1
                    else:
                        staged.append((row,observed,proof,logo))
        except Exception:
            report["personal_review_failures"] = report.get("personal_review_failures",0) + 1
    if staged:
        receipt=personal_candidate_receipt(raw,backup,staged,blocked)
        write_personal_candidate_stage(temp/"package8-personal-stage.enc",receipt,secret)
        report["personal_candidates_staged"]=len(receipt["candidates"])
    report["stage"] = "PERSONAL_OBSERVATION_COMPLETE"
    report["batch"]["processed"] = True


def run(root, env, report):
    require_context(env, state := json.loads((root/"v2/tasks/state.json").read_text()))
    temp = Path(env["RUNNER_TEMP"]).resolve()
    if temp == root or root in temp.parents:
        raise ValueError("Private runner required")
    report["stage"] = "ARCHIVE_AUTHENTICATION"
    env = repository_inputs(root, env)
    names = ("DELETED_BROKEN_ARCHIVE", "DEDUP_ARCHIVE", "V2_COMMON_DECISIONS")
    report["missing_inputs"] = [name + suffix for name in names for suffix in ("_B64", "_SHA256")
                                if not env.get(name + suffix)]
    report["authenticated_inputs"] = {}
    secret = env["V2_ARCHIVE_PASSPHRASE"]
    if len(report["missing_inputs"]) == 2 * len(names):
        return _bootstrap_catalogues(root, temp, env, report)
    if report["missing_inputs"]:
        raise ValueError("Partial production inputs cannot use bootstrap")
    deleted, dedup = archive_inputs(env)
    archive_coverage(deleted, dedup, env)
    for name, blob in zip(names[:2], (deleted, dedup)):
        report["authenticated_inputs"][name] = hashlib.sha256(blob).hexdigest()
    report["stage"] = "DECISION_MEMORY"
    ledger, decisions = verified_decision_blob(env)
    report["authenticated_inputs"][names[2]] = hashlib.sha256(ledger).hexdigest()
    report["stage"] = "HISTORICAL_EXCLUSIONS"
    decisions.update({h:"REJECT" for h in historical_blocks(root,temp)})
    blocked = authenticated_blocks(deleted,dedup,secret) | set(decisions)
    if state["package8_manual_review_20261222"].get("personal_playback_only") is True:
        return run_personal_review(root,temp,env,report,deleted,dedup,decisions,blocked,secret)
    report["stage"] = "DISTRIBUTION_RIGHTS"
    rights = configured_rights(env)
    report["stage"] = "INDEPENDENT_SOURCE_EVIDENCE"
    blob = decode_archive(env.get("V2_INDEPENDENT_SOURCE_EVIDENCE_B64"))
    if hashlib.sha256(blob).hexdigest() != env.get("V2_INDEPENDENT_SOURCE_EVIDENCE_SHA256"):
        raise ValueError("Independent evidence digest mismatch")
    evidence_path = temp/"common-independent-evidence.enc"
    atomic_write(evidence_path,blob)
    evidence = load_independent_source_evidence(evidence_path,secret)
    raw = (root/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
    backup = (root/"YEDEKLER_PLAYLISTESI.m3u8").read_bytes()
    sources = active_sources(root)
    report["stage"] = "CATALOGUE_DISCOVERY"
    result = run_catalogues(sources,configured_adapters(sources),raw,deleted=deleted,dedup=dedup,
                           secret=secret,checkpoint=temp/"common-discovery.enc",decisions=decisions,backup_raw=backup, claim_filter=allowed_claim)
    report["source_status"] = result["status"]
    source_audit = result["source_audit"]
    counts = source_acceptance_summary(sources, source_audit)
    report["source_coverage"] = counts
    if result["status"] != "METADATA_COMPLETE" or counts["parsed"] != counts["configured"]:
        raise ValueError("Incomplete catalogue snapshot")
    eligible = [r for r in result["candidates"] if allowed_claim(r.get("source"), r) and independent_source_review(r,rights,evidence,now=time.time(),source_audit=source_audit)]
    report["authorized_candidates"] = len(eligible)
    binding = {"playlist": hashlib.sha256(raw).hexdigest(), "backup": hashlib.sha256(backup).hexdigest(),
               "archived": report["authenticated_inputs"], "blocked": sorted(blocked),
               "evidence": hashlib.sha256(blob).hexdigest(),
               "rights": rights, "sources": sorted((r["source"], r.get("catalogue_sha256")) for r in source_audit)}
    batch, continuation = review_batch(eligible, binding, offset_text=env.get("V2_PACKAGE8_BATCH_OFFSET", ""),
                                       expected_digest=env.get("V2_PACKAGE8_POOL_SHA256", ""))
    report["batch"] = {k: v for k, v in continuation.items() if k != "next_offset"}
    if not eligible:
        report["stage"] = "NO_AUTHORIZED_CANDIDATES"
        report["batch"].update(next_offset=None, processed=True)
        return
    index = directory_index(*(json.loads(fetch("https://iptv-org.github.io/api/"+n+".json",25_000_000)) for n in ("channels","streams")),[])
    exe = get_quality_decoder()
    if not exe:
        raise ValueError("Decoder unavailable")
    from faster_whisper import WhisperModel
    model = WhisperModel("base",device="cpu",compute_type="int8")
    report["stage"] = "LIVE_MEDIA"
    seen = set()
    review_failures = 0
    for candidate in batch:
        url = candidate["url"]
        identity = normalized_url(url)
        if not identity or identity in seen or url_hashes(url)&blocked:
            continue
        channel = eligible_catalogue_channel(index,url)
        group = scope(channel) if channel else None
        if not group:
            continue
        digest = hashlib.sha256(url.encode()).hexdigest()
        match = directory_match(dict(url=url,tvg_id=""),index)
        if not match or match[1] != rights[digest]["publisher_page"]:
            continue
        cat = catalogue_identity(dict(url=url,tvg_id=""),index)
        if not cat or not cat[1]:
            continue
        seen.add(identity)
        report["scopes"][group]["attempted"] += 1
        try:
            if not independent_source_review(candidate,rights,evidence,now=time.time(),source_audit=source_audit):
                review_failures += 1
                continue
            if publisher_identity(dict(url=url,tvg_id=""),index).get("publisher_url_confirmed") is not True:
                continue
            row = dict(channel,url=url,url_sha256=digest,channel_id=cat[0],
                       distribution_rights_verified=True,publisher_url_confirmed=True)
            result = review_stream(row,cat,exe,model,set(),blocked)
            if not independent_source_review(candidate, rights, evidence, now=time.time(),source_audit=source_audit):
                review_failures += 1
                continue
            if result.get("status") == "STABLE_REVIEWED" and result.get("observed_channel_id") == cat[0]:
                report["scopes"][group]["verified"].append({"name":channel["name"],"url_sha256":digest,"quality":result["quality_label"]})
        except Exception:
            review_failures += 1
    report["batch"]["review_failures"] = review_failures
    if review_failures:
        report["stage"] = "BOUNDED_REVIEW_INCOMPLETE"
        raise ValueError("Retry reviewed batch at the same offset")
    report["batch"].update(next_offset=continuation["next_offset"], processed=True)
    report["stage"] = "BOUNDED_REVIEW_COMPLETE"

def main():
    report = {"stage":"PREFLIGHT","historical_28844_import_verified":False,"playlist_modified":False,
              "publication_authorized":False,"scheduler_enabled":False,
              "scopes":{k:{"attempted":0,"verified":[]} for k in ("8.1","8.2","8.3","8.4")}}
    try:
        run(Path(__file__).resolve().parents[1],os.environ,report)
    except Exception:
        report["blocked"] = True
        raise SystemExit("Package 8 stopped at authenticated preflight or bounded review") from None
    finally:
        atomic_write(Path(os.environ["RUNNER_TEMP"])/"package8-discovery-report.json",json.dumps(report,sort_keys=True).encode())

if __name__ == "__main__":
    main()
