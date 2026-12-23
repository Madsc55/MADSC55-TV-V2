"""Owner-only manual discovery with authenticated exclusion inputs.

No publisher credentials, private snapshots or archive contents are exported.
Publication is deliberately not enabled by this read-only workflow.
"""
import base64
import binascii
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from v2.discovery_archive_readiness import verify_archives, MAX_ARCHIVE_BYTES
from v2.secure_archive import atomic_write

REPO = "Madsc55/MADSC55-TV-V2"


def require_owner_context(env, state):
    expected = {"GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF": "refs/heads/main",
                "GITHUB_REPOSITORY": REPO, "GITHUB_ACTOR": "Madsc55",
                "GITHUB_TRIGGERING_ACTOR": "Madsc55"}
    if any(env.get(k) != v for k, v in expected.items()):
        raise ValueError("OWNER manual main dispatch required")
    if state.get("owner_scope_20261222",{}).get("channel_testing_on_hold") is True or state.get("owner_scope_20261222",{}).get("channel_discovery_on_hold") is True:
        raise ValueError("OWNER system-first hold: no live discovery or media until explicit release")
    plan = state["owner_system_first_plan_20261208"]
    if plan.get("channel_search_enabled") is not True or plan.get("section2_enabled") is not True:
        raise ValueError("OWNER system-first hold: no live discovery or media until explicit release")
    if (plan.get("owner_section2_authorized") is not True
            or plan.get("owner_authorized_package") != 7
            or plan.get("scheduler_enabled") is not False):
        raise ValueError("OWNER hold: Paket 7 authorization unavailable")


def decode_archive(value):
    if not isinstance(value, str) or not value or len(value) > (MAX_ARCHIVE_BYTES + 2)//3*4:
        raise ValueError("Missing or oversized archive input")
    try:
        return base64.b64decode(value, validate=True)
    except (ValueError, binascii.Error):
        raise ValueError("Invalid archive encoding") from None


def archive_inputs(env):
    mode = env.get("V2_ARCHIVE_INPUT_MODE", "base64")
    if mode != "base64":
        raise ValueError("Unknown archive input mode")
    deleted = decode_archive(env.get("DELETED_BROKEN_ARCHIVE_B64"))
    dedup = decode_archive(env.get("DEDUP_ARCHIVE_B64"))
    verify_archives(deleted, dedup,
                    deleted_sha256=env.get("DELETED_BROKEN_ARCHIVE_SHA256"),
                    dedup_sha256=env.get("DEDUP_ARCHIVE_SHA256"),
                    secret=env.get("V2_ARCHIVE_PASSPHRASE"))
    return deleted, dedup


def run(root, env, *, runner=subprocess.run):
    root = Path(root)
    require_owner_context(env, json.loads((root/"v2/tasks/state.json").read_text()))
    from v2.package8_repository_inputs import sealed_runtime_inputs
    env, deleted, dedup, _ = sealed_runtime_inputs(root, env)
    from v2.package3_common_engine import production_snapshot
    return production_snapshot(root,env,deleted=deleted,dedup=dedup)



if __name__ == "__main__":
    try:
        run(Path(__file__).resolve().parents[1], os.environ)
    except Exception:
        raise SystemExit("Package 7 stopped: OWNER, archive authentication or discovery failed") from None


DIAGNOSTIC_SCOPES = frozenset({"TR","CY-NORTH","AZ","TM","KZ","UZ","KG",
                              "EU-DIASPORA","WORLD-DIASPORA","YOUTUBE"})


def diagnostic_candidate_pool(raw, backup_raw, source_snapshots, *, expected_sha256,
                              approved_sources, known_blocked=frozenset(),
                              archives_authenticated=False):
    """Quarantined metadata-only pool; never an admission or publication input.

    Missing exclusions are not empty authenticated archives. In this mode
    results contain hashes and provenance only, never playable addresses.
    Network retrieval and source authorization remain upstream responsibilities.
    """
    import hashlib
    from v2.discover import candidate_pool, parse_inventory, parse_exclusion_inventory
    from v2.owner_metadata_filter import valid_stream_url
    from v2.shared_url_identity import normalized_url
    from v2.package3_common_engine import digest
    if not isinstance(raw,bytes) or digest(raw)!=expected_sha256:
        raise ValueError("Current playlist SHA-256 required")
    if not isinstance(backup_raw,bytes):
        raise ValueError("Independent backup inventory required")
    live,_ = parse_inventory(raw.decode("utf-8-sig"))
    parse_exclusion_inventory(backup_raw.decode("utf-8-sig"))
    backup = backup_raw.decode("utf-8-sig")
    if not isinstance(approved_sources,dict) or not isinstance(source_snapshots,list):
        raise ValueError("Reviewed source inventory required")
    if not isinstance(known_blocked,(set,frozenset)) or any(
            not isinstance(h,str) or len(h)!=64 or any(c not in "0123456789abcdef" for c in h)
            for h in known_blocked):
        raise ValueError("Invalid known exclusion hashes")
    scopes, loaded, seen = {}, [], set()
    for item in source_snapshots:
        source, scope, content = item["source"],item["scope"],item["content"]
        if (source in seen or scope not in DIAGNOSTIC_SCOPES
                or approved_sources.get(source)!=scope):
            raise ValueError("Unapproved or repeated source")
        seen.add(source)
        if scope=="YOUTUBE":
            # Only independently authorized publisher snapshot sources, not
            # arbitrary search hits or extraction of protected playback URLs.
            if item.get("publisher_live_authorized") is not True:
                raise ValueError("YouTube publisher authorization required")
        if not isinstance(content,str) or len(content.encode())>64*1024*1024:
            raise ValueError("Invalid source snapshot size")
        parse_inventory(content)
        scopes[source]=scope if scope not in {"EU-DIASPORA","WORLD-DIASPORA","YOUTUBE"} else "candidate"
        loaded.append((source,content))
    pool,_=candidate_pool(loaded,live,scopes,blocked=known_blocked,backup_text=backup)
    candidates=[]
    for row in pool:
        url=normalized_url(row["url"])
        if not url or not valid_stream_url(row["url"]):
            continue
        candidates.append(dict(url_sha256=hashlib.sha256(url.encode()).hexdigest(),
                               source_ids=row["source_ids"],
                               scopes=sorted({approved_sources[x] for x in row["source_ids"]}),
                               status="EXCLUSION_REVIEW_REQUIRED" if not archives_authenticated else "METADATA_REVIEW_REQUIRED",
                               playable_verified=False, admission_allowed=False))
    return dict(schema="PAKET_C_DIAGNOSTIC_ONLY_V1",playlist_sha256=expected_sha256,
                source_count=len(loaded), missing_sources=sorted(set(approved_sources)-seen),
                candidates=sorted(candidates,key=lambda x:x["url_sha256"]),
                archive_exclusions_verified=False,
                archive_input_claim=archives_authenticated is True,
                publication_allowed=False, scheduler_enabled=False,
                playlist_modified=False, production_accepted=False)
