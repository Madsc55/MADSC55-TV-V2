"""Read-only, revision-bound IBO metadata collision audit. No network or edits."""
import hashlib
from collections import defaultdict
from v2.ibo_import_visibility_audit import audit, record_fields
from v2.playlist_parts_manager import split_records
from v2.channel_command_engine import record_url, key
from v2.shared_url_identity import normalized_url
from v2.owner_metadata_filter import valid_stream_url

def sha(data):
    return hashlib.sha256(data).hexdigest()

def collision_plan(raw):
    _, records = split_records(raw)
    groups=defaultdict(list)
    used=set()
    for pos, record in enumerate(records,1):
        try:
            attrs, name, findings=record_fields(record)
            ids=attrs.get(b"tvg-id",[])
            cats=attrs.get(b"group-title",[])
            if findings or len(ids)!=1 or len(cats)!=1 or not name.decode("utf-8").strip():
                continue
            ident=ids[0].decode("utf-8").strip()
            cat=key(cats[0].decode("utf-8"))
            url=record_url(record)
            if not ident or not cat or not valid_stream_url(url):
                continue
            used.add(ident.casefold())
            groups[ident.casefold()].append((pos,cat,url,sha(record)))
        except (ValueError,UnicodeError):
            continue
    findings=[]
    for ident, rows in sorted(groups.items()):
        if len({r[1] for r in rows})<2 or len({r[2] for r in rows})<2:
            continue
        by_identity=defaultdict(list)
        for pos,cat,url,record_hash in rows:
            normalized=normalized_url(url)
            if normalized is None:
                raise ValueError("Invalid stream identity")
            by_identity[sha(normalized.encode("utf-8"))].append(
                {"position":pos,"record_sha256":record_hash})
        alternatives=[]
        for url_hash, occurrences in sorted(by_identity.items()):
            # Reserved proposal identity only; do not infer primary or publisher identity.
            proposed="ibo-alt-"+sha((ident+"\0"+url_hash).encode("utf-8"))
            if proposed.casefold() in used:
                raise ValueError("Proposed identity collision")
            used.add(proposed.casefold())
            alternatives.append({"normalized_url_sha256":url_hash,"proposed_id":proposed,
                                 "occurrences":occurrences})
        findings.append({"existing_id_sha256":sha(ident.encode("utf-8")),
                         "distinct_exact_urls":len({r[2] for r in rows}),
                         "alternatives":alternatives,
                         "primary_verified":False,"application_allowed":False})
    summary=audit(raw)
    if len(findings)!=summary["cross_category_tvg_id_review"]["groups_distinct_stream_urls"]:
        raise ValueError("Collision inventory disagrees with existing IBO audit")
    return {"playlist_sha256":sha(raw),"records":len(records),"groups":findings,
            "group_count":len(findings),"playlist_modified":False,"epg_enabled":False,
            "device_verified":False,"publication_allowed":False}


def reconcile_scope(raw, expected_sha256):
    """Distinguish full-list, active-category, and eligible-backup counts.

    Membership in an audit scope is not publisher verification. No proposed IDs,
    categories, or playlist bytes are changed by this read-only report.
    """
    from v2.active_target_tv_audit import ACTIVE, select
    from v2.ibo_category_count_preview import preview
    from v2.package_d_ibo_acceptance import inventory

    if sha(raw) != expected_sha256:
        raise ValueError("Current playlist SHA-256 required")
    entire = collision_plan(raw)
    full_inventory = inventory(raw)["item53"]
    selected, _ = select(raw, owner_category_review=True)
    by_id = defaultdict(list)
    for row in selected:
        if row["tvg_id"]:
            by_id[sha(row["tvg_id"].encode("utf-8"))].append(row)

    def ambiguous(rows):
        return len({normalized_url(row["url"]) for row in rows}) > 1

    scoped = {key for key, rows in by_id.items() if ambiguous(rows)}
    active = {key for key, rows in by_id.items()
              if ambiguous([r for r in rows if r["category"] in ACTIVE])}
    full = {group["existing_id_sha256"] for group in entire["groups"]}
    all_groups = {row["tvg_id_sha256"] for row in full_inventory["collision_review"]}
    counts = preview(raw, expected_sha256)
    findings = []
    for key in sorted(all_groups | full | scoped):
        findings.append({
            "tvg_id_sha256": key,
            "full_list_any_category": key in all_groups,
            "full_list_cross_category": key in full,
            "selected_including_backups": key in scoped,
            "selected_active_only": key in active,
            "active_positions": [r["position"] for r in by_id.get(key, [])
                                 if r["category"] in ACTIVE],
            "application_allowed": False,
        })
    return {
        "playlist_sha256": expected_sha256,
        "records": entire["records"],
        "full_list_any_category_groups": len(all_groups),
        "full_list_cross_category_groups": len(full),
        "selected_groups_including_backups": len(scoped),
        "selected_active_only_groups": len(active),
        "shared_between_cross_category_and_selected": len(full & scoped),
        "cross_category_only_groups": len(full - scoped),
        "selected_not_cross_category_groups": len(scoped - full),
        "category_count_preview": counts,
        "groups": findings,
        "playlist_modified": False,
        "device_verified": False,
        "publication_allowed": False,
    }


def reviewed_alternative_ids(raw, expected_sha256, reviews):
    """Plan IBO-only IDs for independently reviewed active Turkish feed groups.

    No mutation, EPG mapping, or device acceptance. Same-feed copies retain a
    common ID; any unreviewed occurrence, including foreign records, blocks
    the group. Primary selection must come from reviewed evidence, not order.
    """
    import re
    from v2.active_target_tv_audit import ACTIVE, select
    from v2.mpts_program_evidence import record_program
    if sha(raw) != expected_sha256:
        raise ValueError("Current playlist SHA-256 required")
    records = split_records(raw)[1]
    selected, _ = select(raw, owner_category_review=True)
    active = {r["position"]: r for r in selected if r["category"] in ACTIVE}
    by_id = defaultdict(list)
    ambiguous_positions = set()
    for position, record in enumerate(records, 1):
        try:
            attrs, _, findings = record_fields(record)
            if findings:
                ambiguous_positions.add(position)
            for value in attrs.get(b"tvg-id", []):
                by_id[value.decode("utf-8").strip().casefold()].append(position)
        except (ValueError, UnicodeError):
            raise ValueError("Unparseable identity inventory")
    used = set(by_id)
    plans = []
    seen = set()
    for review in reviews:
        ident = review.get("primary_tvg_id")
        if not isinstance(ident, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,160}", ident):
            raise ValueError("Invalid primary ID")
        folded = ident.casefold()
        if folded in seen:
            raise ValueError("Repeated identity review")
        seen.add(folded)
        positions = by_id.get(folded, [])
        if ambiguous_positions.intersection(positions):
            raise ValueError("Ambiguous identity attributes in reviewed group")
        claims = review.get("occurrences", [])
        if (len(positions) < 2 or not isinstance(claims, list)
                or len(claims) != len(positions)
                or sorted(c.get("position", -1) for c in claims) != sorted(positions)):
            raise ValueError("Incomplete identity review")
        feeds = defaultdict(list)
        for claim in claims:
            pos = claim["position"]
            row = active.get(pos)
            if (not row or claim.get("record_sha256") != row["record_sha256"]
                    or claim.get("publisher_identity_verified") is not True
                    or claim.get("target_origin_verified") is not True
                    or claim.get("channel_identity") != review.get("channel_identity")
                    or not isinstance(review.get("channel_identity"), str)
                    or not review["channel_identity"]):
                raise ValueError("Unverified or protected identity occurrence")
            if record_program(records[pos-1]) is not None or b"#extvlcopt:program" in records[pos-1].lower():
                raise ValueError("Program-specific identity requires separate review")
            feeds[sha(normalized_url(row["url"]).encode("utf-8"))].append(pos)
        primary = review.get("primary_url_sha256")
        if primary not in feeds or len(feeds) < 2 or review.get("primary_verified") is not True:
            raise ValueError("Independent primary selection required")
        alternatives = []
        for n, digest in enumerate(sorted(set(feeds)-{primary}), 2):
            proposed = ident + "-alt" + str(n)
            if proposed.casefold() in used:
                raise ValueError("Alternative ID already reserved")
            used.add(proposed.casefold())
            alternatives.append({"tvg_id": proposed, "positions": feeds[digest],
                                 "normalized_url_sha256": digest})
        plans.append({"primary_tvg_id": ident, "primary_positions": feeds[primary],
                      "alternatives": alternatives})
    return {"playlist_sha256": expected_sha256, "plans": plans,
            "playlist_modified": False, "publication_allowed": False,
            "device_verified": False, "epg_enabled": False, "xmltv_enabled": False}


def ibo_membership_preferences(raw, expected_sha256):
    """Plan independent favorite membership keys and startup order, read-only.

    These keys belong to a client-side preference model, not EPG. Existing
    tvg-id values are never overwritten here; reviewed_alternative_ids remains
    the evidence-bound path for proposing actual replacement tvg-id values.
    """
    from v2.playlist_parts_manager import category
    from v2.mpts_program_evidence import record_program
    if sha(raw) != expected_sha256:
        raise ValueError("Current playlist SHA-256 required")
    _, records = split_records(raw)
    categories = {}
    membership = []
    skipped = []
    keys = set()
    occurrences = defaultdict(int)
    for position, row in enumerate(records, 1):
        try:
            label = category(row)
            cat = key(label)
            if not cat:
                raise ValueError("Missing category")
            categories.setdefault(cat, label)
            attrs, display, findings = record_fields(row)
            if findings or not display.strip():
                raise ValueError("Ambiguous record")
            url = normalized_url(record_url(row))
            if not url:
                raise ValueError("Invalid URL")
            program = record_program(row)
            # Same feed in different groups has independent membership.
            # Distinct programs on one URL are distinct feed identities.
            feed = sha((url + "\0" + str(program)).encode())
            token = (cat, feed, sha(row))
            occurrences[token] += 1
            member = sha(("\0".join(token) + "\0" + str(occurrences[token])).encode())
            if member in keys:
                raise ValueError("Membership key collision")
            keys.add(member)
            membership.append(dict(position=position, category=cat,
                                   feed_key=feed, favorite_membership_key=member,
                                   record_sha256=sha(row)))
        except (ValueError, UnicodeError, AttributeError):
            skipped.append(position)
    first = [k for k in (key("FAVORİLER 1"), key("FAVORİLER 2")) if k in categories]
    order = first + [k for k in categories if k not in first]
    return dict(playlist_sha256=expected_sha256, records=len(records),
                memberships=membership, unresolved_positions=skipped,
                startup_order=order, playlist_modified=False,
                device_verified=False, publication_allowed=False,
                epg_enabled=False, xmltv_enabled=False)


def ibo_unique_id_proposals(raw, expected_sha256, reviews):
    """Use existing independent publisher and primary-selection evidence.

    Allocate a unique actual tvg-id per reviewed alternative feed, while
    keeping same-feed category memberships and all foreign records intact.
    """
    result = reviewed_alternative_ids(raw, expected_sha256, reviews)
    result["membership_removal_allowed"] = False
    result["automatic_id_assignment_allowed"] = False
    return result
