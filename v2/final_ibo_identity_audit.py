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
