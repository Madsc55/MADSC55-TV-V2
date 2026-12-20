"""Connect restricted provider queries to verified admission and physical proposal output."""
from v2.block3_turkic_admission import PROVIDERS,QUERIES,allowed,admit,consistent_claims
from v2.foreign_archive_apply import materialize
from v2.playlist_parts_manager import checksum
from v2.channel_command_engine import record_name,record_url
from v2.playlist_parts_manager import split_records
from v2.shared_url_identity import normalized_url

def discover(adapters, blocked, rejected=None):
    if set(adapters)!=PROVIDERS or blocked is None:
        raise ValueError("All six scoped adapters and authenticated exclusion required")
    accepted={}
    claims=[]
    status={}
    for provider in sorted(PROVIDERS):
        try:
            rows=adapters[provider](QUERIES)
            count=0
            for row in rows:
                row=dict(row,provider=provider)
                claims.append(row)
                from v2.clear_stream_policy import encrypted
                if encrypted(row):
                    if rejected is not None:
                        rejected.append(row)
                    continue
                if allowed(row,blocked):
                    count+=1
            status[provider]={"status":"OBSERVED","eligible":count}
        except Exception as exc:
            status[provider]={"status":"INCOMPLETE","error":type(exc).__name__}
    for row in consistent_claims(claims, blocked):
        accepted.setdefault(normalized_url(row["url"]), row)
    return list(accepted.values()),status

def prepare_publication(raw,candidates,blocked,expected_sha256,output, *, backup_raw=None):
    from v2.discover import parse_inventory
    if not isinstance(backup_raw,bytes):
        raise ValueError("Independent YEDEKLER inventory required")
    parse_inventory(backup_raw.decode("utf-8-sig"))
    result,parts,manifest,report=admit(raw,candidates,blocked,expected_sha256,backup_raw=backup_raw)
    if result==raw:
        return report
    original={record_url(r) for r in split_records(raw)[1]}
    names=[record_name(r) for r in split_records(result)[1] if record_url(r) not in original]
    if len(names)!=report["added"]:
        raise ValueError("Admission count mismatch")
    receipt=dict(operation="add",base_sha256=checksum(raw),result_sha256=checksum(result),
        request="OWNER_DIRECT_COMMAND: verified Turkish/Turkic new channels to YEDEKLER",
        channels=names)
    materialize(output,(result,receipt,parts,manifest))
    return report
