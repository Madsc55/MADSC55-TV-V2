"""Apply the pinned Package B receipt without touching stream URLs or order."""
import json
import re
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime, timezone
from v2.stage1_metadata_refresh import active_metadata_group, attr, feed_xml, collect_feed, public_asset
from v2.owner_metadata_filter import excluded_record
from v2.channel_command_engine import parts_for, record_url
from v2.playlist_parts_manager import PLAYLIST, PARTS, split_records, category, checksum

from urllib.parse import urlsplit

def mandatory_category_blocks(locked_inventory):
    """Read only the existing exclusion identities; never probe or change them."""
    HISTORICAL_MANIFEST_SHA256 = "b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc"
    import re
    if not isinstance(locked_inventory, bytes) or checksum(locked_inventory) != HISTORICAL_MANIFEST_SHA256:
        raise ValueError("Missing or invalid pinned 685 exclusion inventory")
    queue = json.loads(locked_inventory)["retry_queue"]
    hashes = [row["url_sha256"] for row in queue]
    if len(hashes) != 685 or any(not isinstance(h, str) or not re.fullmatch(r"[a-f0-9]{64}", h) for h in hashes):
        raise ValueError("Incomplete locked inventory")
    quarantine = json.loads((Path(__file__).resolve().parent / "archives/test001_quarantined_48.json").read_text())["entries"]
    if len(quarantine) != 48 or any(not isinstance(row.get("url"), str) or not row["url"] for row in quarantine):
        raise ValueError("Incomplete quarantine")
    return set(hashes) | {checksum(row["url"].encode()) for row in quarantine}

def field(value):
    if not isinstance(value,str) or not value.strip() or any(ord(c)<32 or c in '"' for c in value):
        raise ValueError("Invalid metadata field")
    return value

def url(value):
    field(value)
    p=urlsplit(value)
    if p.scheme not in ("http","https") or not p.hostname or p.username or p.password:
        raise ValueError("Invalid URL")
    return value

def edit_record(record, changes):
    head, sep, body=record.partition(b"\n")
    if not sep or b"," not in head:
        raise ValueError("Invalid record")
    meta,_,name=head.rpartition(b",")
    if set(changes)-{"name","url","tvg-logo","tvg-id"}:
        raise ValueError("Unsupported edit")
    for attr in ("tvg-logo","tvg-id"):
        if attr in changes:
            value=field(changes[attr]).encode()
            pattern=re.compile(rb'(?<![\w-])'+attr.encode()+rb'="[^"]*"')
            matches=list(pattern.finditer(meta))
            if len(matches)>1:
                raise ValueError("Ambiguous attribute")
            replacement=attr.encode()+b'="'+value+b'"'
            meta=pattern.sub(lambda _:replacement,meta) if matches else meta+b" "+replacement
    if "name" in changes:
        name=field(changes["name"]).encode()
        if b"," in name:
            raise ValueError("Ambiguous display name")
    if "url" in changes:
        old=record_url(record).encode()
        lines=body.splitlines(keepends=True)
        indices=[i for i,line in enumerate(lines) if line.strip()==old]
        if len(indices)!=1:
            raise ValueError("Ambiguous URL")
        i=indices[0]
        lines[i]=url(changes["url"]).encode()+ (b"\r\n" if lines[i].endswith(b"\r\n") else b"\n")
        body=b"".join(lines)
    return meta+b","+name+sep+body

RUN="47286982855"
BASE="322b3310701845b87a1cc279e3c0b3e23d271e095a982f5fafc4c53f67ff9621"
RESULT="587e4310715c47d96061d8d9ff3dbffc53e89c2bdb221d39c2713298666b9659"
REQUEST="OWNER_DIRECT_COMMAND: active Package B metadata receipt "+RUN

def transform(records, proof, locked):
    blocked=mandatory_category_blocks(locked)
    if proof["base_sha256"]!=BASE or proof["result_sha256"]!=RESULT or proof["live_tests"]!=0 or proof["published"] is not False:
        raise ValueError("Invalid receipt")
    out=list(records)
    seen=set()
    ids=[]
    for patch in proof["patches"]:
        p=patch["position"]
        if type(p) is not int or not 1<=p<=len(records) or p in seen:
            raise ValueError("Invalid position")
        seen.add(p)
        old=records[p-1]
        if checksum(old)!=patch["record_sha256"] or not active_metadata_group(category(old)) or excluded_record(old) or checksum(record_url(old).encode()) in blocked:
            raise ValueError("Protected or stale record")
        fields=patch["changes"]
        if not fields or set(fields)-{"tvg-id","tvg-logo"}:
            raise ValueError("Invalid fields")
        head=old.splitlines()[0].decode()
        for key,value in fields.items():
            if attr(head,key) or not isinstance(value,str) or not value or any(ord(c)<32 or c in '"<>' for c in value):
                raise ValueError("Not a missing metadata field")
            if key=="tvg-id" and (value!=patch["channel_id"] or not re.fullmatch(r'[^\s]+',value)):
                raise ValueError("Invalid ID")
            if key=="tvg-logo" and not public_asset(value):
                raise ValueError("Invalid logo")
        new=edit_record(old,fields)
        if record_url(new)!=record_url(old) or category(new)!=category(old):
            raise ValueError("Record identity changed")
        out[p-1]=new
        ids.append(str(p))
    if not ids:
        raise ValueError("Empty receipt")
    return out,ids

def download(root, folder):
    repo="Madsc55/MADSC55-TV-V2"
    for run,name,sub in [(RUN,"package-b-active-metadata-receipt","proof"),("44842556117","v2-497-existing-audit-preview","locked")]:
        subprocess.check_call(["gh","run","download",run,"--repo",repo,"--name",name,"--dir",str(folder/sub)],cwd=root,timeout=60)
    return json.loads((folder/"proof/receipt.json").read_text()),(folder/"locked/manifest.json").read_bytes(),(folder/"proof/madsc-epg.xml").read_bytes()

def trusted(root,old,new,spec):
    if spec["request"]!=REQUEST or spec["base_sha256"]!=BASE or spec["result_sha256"]!=RESULT:
        return False
    try:
        with tempfile.TemporaryDirectory() as tmp:
            proof,locked,guide=download(root,Path(tmp))
            expected,ids=transform(old,proof,locked)
            return expected==new and ids==spec["channels"] and (root/"madsc-epg.xml").read_bytes()==guide
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError):
        return False

def main():
    root=PLAYLIST.parent
    raw=PLAYLIST.read_bytes()
    if checksum(raw)!=BASE:
        raise ValueError("Stale baseline")
    with tempfile.TemporaryDirectory() as tmp:
        proof,locked,guide=download(root,Path(tmp))
    header,old=split_records(raw)
    new,ids=transform(old,proof,locked)
    result=header+b"".join(new)
    if checksum(result)!=RESULT:
        raise ValueError("Receipt hash mismatch")
    xml=feed_xml(guide)
    wanted={x.get("id") for x in xml.findall("channel")}
    _,fresh=collect_feed(xml,wanted,datetime.now(timezone.utc))
    if not wanted or set(fresh)!=wanted or len(xml.findall("programme"))!=proof["programmes"]:
        raise ValueError("Stale guide; regenerate current metadata receipt")
    parts,manifest=parts_for(result,BASE)
    if bytes.fromhex(manifest["header_hex"])+b"".join(parts[e["file"]] for e in manifest["entries"])!=result:
        raise ValueError("Parts mismatch")
    if set(parts)!={p.name for p in PARTS.glob("*.m3u")}:
        raise ValueError("Unexpected parts inventory")
    for name,payload in parts.items():
        (PARTS/name).write_bytes(payload)
    (PARTS/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    (root/"v2/ibo_authorized_change.json").write_text(json.dumps({"base_sha256":BASE,"result_sha256":RESULT,"operation":"metadata","request":REQUEST,"channels":ids},indent=2)+"\n")
    (root/"madsc-epg.xml").write_bytes(guide)
    PLAYLIST.write_bytes(result)
    print(json.dumps({"changed_records":len(ids),"programmes":proof["programmes"],"deleted":0,"proposal_only":True}))

if __name__=="__main__":
    main()
