"""Lossless quality promotion proposals, bound to verified live observations."""
from collections import Counter
from v2.block3_turkic_admission import quality_order
from channel_command_engine import grouped,key,record_url,set_label,_retag_and_recount,parts_for
from playlist_parts_manager import checksum,split_records

def promote(raw, rows, blocked, expected_sha256):
    if checksum(raw)!=expected_sha256:
        raise ValueError("Stale playlist")
    ranked=quality_order(rows,blocked)
    header,buckets,labels=grouped(raw)
    backup=key("YEDEKLER")
    if backup not in buckets:
        raise ValueError("Backup category absent")
    addresses={r["url"] for r in ranked}
    matches=[(g,i,r) for g,rs in buckets.items() for i,r in enumerate(rs) if record_url(r) in addresses]
    if Counter(record_url(r) for _,_,r in matches)!=Counter(addresses):
        raise ValueError("Missing or duplicate occurrence")
    primary=[(g,i,r) for g,i,r in matches if g!=backup]
    if len(primary)!=1 or "arşiv" in primary[0][0] or primary[0][0].startswith(key("FAVORİLER")):
        raise ValueError("Exactly one ordinary primary channel required")
    g,i,old=primary[0]
    best=ranked[0]["url"]
    if record_url(old)==best:
        result=raw
    else:
        _,j,winner=next(x for x in matches if record_url(x[2])==best)
        buckets[g][i]=set_label(winner,labels[g])
        buckets[backup][j]=set_label(old,labels[backup])
        rebuilt,_=_retag_and_recount(buckets,labels)
        if Counter(map(record_url,rebuilt))!=Counter(map(record_url,split_records(raw)[1])):
            raise ValueError("Record loss")
        result=header+b"".join(rebuilt)
    payloads,manifest=parts_for(result,checksum(raw))
    return result,payloads,manifest
