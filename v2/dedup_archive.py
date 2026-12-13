"""Read-only duplicate audit and authenticated, separate archive proposals."""
import argparse
import base64
import hashlib
import json
import math
import os
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
from v2.playlist_parts_manager import PLAYLIST, split_records
from v2.stage1_metadata_refresh import playlist_rows, attr
from v2.nonforeign_fresh_full import turkic_hint
from v2.secure_archive import encrypt, decrypt, atomic_write

PIN="68fcad6bdcde53fffb25de32cefbecb7758986dfd3fd866b9928084012ba5d92"
SCHEMA="MADSC55-DEDUP-ARCHIVE-1"

def sha(value):
    return hashlib.sha256(value).hexdigest()

def norm(value):
    return unicodedata.normalize("NFKC",value or "").casefold().strip()

def quality(row):
    """Only independent identity and fresh three-round AV proof can rank variants."""
    if not row or row.get("identity_evidence_verified") is not True:
        return None
    from v2.discovery_metadata_queue import positive_av
    if row.get("url_sha256") not in positive_av([row]):
        return None
    if not row.get("content_identity") or not row.get("region_identity"):
        return None
    values=[row.get(k) for k in ("height","width","video_bitrate","startup_seconds")]
    if any(type(x) not in (int,float) or not math.isfinite(x) or x<0 for x in values) or not all(values[:3]):
        return None
    return (-values[0],-values[1],-values[2],values[3])

def analyze(raw, evidence=()):
    _,blocks=split_records(raw)
    parsed=playlist_rows(raw)
    if len(parsed)!=len(blocks):
        raise ValueError("Record conservation failure")
    by_url,by_id,by_name,by_tvg_name,by_identity=[defaultdict(list) for _ in range(5)]
    proof={}
    for e in evidence:
        if e.get("playlist_sha256")!=sha(raw) or e.get("url_sha256") in proof:
            raise ValueError("Stale or ambiguous evidence")
        proof[e["url_sha256"]]=e
    rows={}
    for row,block in zip(parsed,blocks):
        pos=row["position"]
        hint=turkic_hint(block)
        url=row.get("url")
        key=sha(url.encode()) if url else None
        head=block.splitlines()[0].decode("utf-8",errors="replace")
        try:
            tvg_name=attr(head,"tvg-name")
        except ValueError:
            tvg_name=""
        info={"position":pos,"name":row.get("name",""),"category":row.get("group",""),
              "record_sha256":sha(block),"url_sha256":key,"priority":hint,
              "invalid":bool(row.get("invalid")),"tvg_id":row.get("tvg_id","")}
        rows[pos]=info
        for index,value in ((by_url,key),(by_id,norm(row.get("tvg_id"))),
                            (by_name,norm(row.get("name"))),(by_tvg_name,norm(tvg_name))):
            if value:
                index[value].append(pos)
        e=proof.get(key)
        if quality(e) is not None:
            by_identity[(e["content_identity"],e["region_identity"])].append(pos)
    # URL-only proof cannot establish identity or death of selected services.
    from v2.mpts_program_evidence import record_program
    from v2.channel_command_engine import record_url
    from v2.shared_url_identity import normalized_url
    multiplex={normalized_url(record_url(b)) for b in blocks if record_program(b) is not None}
    protected={i for i,b in enumerate(blocks,1) if normalized_url(record_url(b)) in multiplex}
    from v2.owner_cleanup_guard import protected_positions
    protected.update(protected_positions(blocks))
    groups=[]
    proposals={}
    backup_proposals={}
    dead_proposals={}
    def priority(positions):
        return (all(rows[p]["priority"]=="Belirsiz/diğer" for p in positions),min(positions))
    for label,index in (("EXACT_URL",by_url),("TVG_ID_COLLISION",by_id),("NAME_COLLISION",by_name),
                        ("TVG_NAME_COLLISION",by_tvg_name),("VERIFIED_CONTENT_REGION",by_identity)):
        for positions in sorted(index.values(),key=priority):
            if len(positions)<2:
                continue
            group={"kind":label,"records":[rows[p] for p in positions],"status":"REVIEW_REQUIRED"}
            keys={rows[p]["url_sha256"] for p in positions}
            # Exact URL alone may be a shared endpoint for different regional content.
            # Only exact byte copies or independently corroborated content may be proposed.
            ranked=all(quality(proof.get(rows[p]["url_sha256"])) is not None for p in positions)
            same_identity=ranked and len({(proof[rows[p]["url_sha256"]]["content_identity"],
                                        proof[rows[p]["url_sha256"]]["region_identity"]) for p in positions})==1
            if protected.intersection(positions):
                groups.append(group)
                continue
            if label=="EXACT_URL" and same_identity:
                keep=min(positions,key=lambda p:(quality(proof[rows[p]["url_sha256"]]),
                         "ARŞİV" in rows[p]["category"].upper() or "YEDEKLER" in rows[p]["category"].upper(),p))
                group.update(status="ARCHIVE_PROPOSAL",keep=keep)
                for pos in positions:
                    if pos!=keep:
                        proposals.setdefault(pos,keep)
            elif label=="VERIFIED_CONTENT_REGION" and same_identity and len(keys)>1:
                keep=min(positions,key=lambda p:(quality(proof[rows[p]["url_sha256"]]),
                         "ARŞİV" in rows[p]["category"].upper() or "YEDEKLER" in rows[p]["category"].upper(),p))
                group.update(status="YEDEKLER_PROPOSAL",keep=keep)
                for pos in positions:
                    if rows[pos]["url_sha256"]!=rows[keep]["url_sha256"] and "YEDEKLER" not in rows[pos]["category"].upper():
                        backup_proposals[pos]=keep
            groups.append(group)
    from v2.nonforeign_fresh_full import red_eligible
    for pos,row in rows.items():
        e=proof.get(row["url_sha256"],{})
        if (pos not in protected and row["url_sha256"] and e.get("red_eligible") is True
                and e.get("historical_playable") is False
                and e.get("classification")=="CONFIRMED_UNAVAILABLE"
                and red_eligible(e.get("rounds",[]),False)):
            dead_proposals[pos]={"position":pos,"keep_position":None,
                "record_sha256":row["record_sha256"],"url_sha256":row["url_sha256"],
                "reason":"CONFIRMED_DEAD"}
    # Never archive a survivor required by another proposal.
    survivors=set(proposals.values())
    proposed=[{"position":p,"keep_position":k,"record_sha256":rows[p]["record_sha256"],
               "url_sha256":rows[p]["url_sha256"],"reason":"EXACT_URL_COPY"} for p,k in sorted(proposals.items()) if p not in survivors and p not in dead_proposals]
    proposed.extend(dead_proposals.values())
    archived_positions={p["position"] for p in proposed}
    backups=[{"position":p,"keep_position":k,"target":"YEDEKLER","record_sha256":rows[p]["record_sha256"],"url_sha256":rows[p]["url_sha256"]} for p,k in sorted(backup_proposals.items()) if p not in archived_positions]
    return {"schema":1,"playlist_sha256":sha(raw),"total_records":len(blocks),
            "invalid_records":[r for r in rows.values() if r["invalid"]],
            "groups":groups,"archive_proposals":proposed,"yedekler_proposals":backups,"playlist_modified":False}

def prepare_archive(raw, evidence, output, secret, previous=None):
    """Store exact records and URL decisions privately; no canonical M3U write."""
    report=analyze(raw,evidence)
    _,blocks=split_records(raw)
    entries={} if previous is None else dict(previous)
    for p in report["archive_proposals"]:
        block=blocks[p["position"]-1]
        key=p["record_sha256"]+":"+str(p["position"])+":"+report["playlist_sha256"]
        entries[key]={**p,"record_b64":base64.b64encode(block).decode(),
                      "source_playlist_sha256":report["playlist_sha256"]}
    payload=json.dumps({"schema":SCHEMA,"entries":entries},sort_keys=True).encode()
    cipher=encrypt(payload,secret)
    if decrypt(cipher,secret)!=payload:
        raise ValueError("Archive roundtrip failure")
    atomic_write(output,cipher)
    return report

def read_archive(path,secret):
    doc=json.loads(decrypt(Path(path).read_bytes(),secret))
    if doc.get("schema")!=SCHEMA or not isinstance(doc.get("entries"),dict):
        raise ValueError("Invalid archive")
    for key,row in doc["entries"].items():
        block=base64.b64decode(row["record_b64"],validate=True)
        from v2.channel_command_engine import record_url
        if sha(block)!=row["record_sha256"] or sha(record_url(block).encode())!=row["url_sha256"]:
            raise ValueError("Archive identity mismatch")
    return doc["entries"]

def archived_hashes(path,secret):
    return {r["url_sha256"] for r in read_archive(path,secret).values() if r.get("reason")=="CONFIRMED_DEAD"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    # Bind read-only audits to the committed playlist, not a historical reorder.
    import subprocess
    committed = subprocess.check_output(["git", "show", "HEAD:" + PLAYLIST.name], cwd=PLAYLIST.parent)
    if sha(raw)!=sha(committed):
        raise ValueError("Playlist checkpoint changed")
    report=analyze(raw)
    # Count against the committed canonical parts, not a stale fixed total.
    from v2.playlist_parts_manager import MANIFEST, PARTS, checksum
    manifest = json.loads(MANIFEST.read_text())
    payloads = [(PARTS/e["file"]).read_bytes() for e in manifest["entries"]]
    if any(checksum(b)!=e["sha256"] for b,e in zip(payloads,manifest["entries"])) or bytes.fromhex(manifest["header_hex"])+b"".join(payloads)!=raw or report["total_records"]!=len(split_records(committed)[1]):
        raise ValueError("Canonical record count or parts mismatch")
    atomic_write(a.output,json.dumps(report,ensure_ascii=False,indent=2).encode())
    if PLAYLIST.read_bytes()!=raw:
        raise RuntimeError("Playlist changed")
    print(json.dumps({"total_records":report["total_records"],"groups":len(report["groups"]),
                      "proposals":len(report["archive_proposals"]),"playlist_modified":False}))

if __name__=="__main__":
    main()
