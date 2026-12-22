#!/usr/bin/env python3
"""Match historical decoded SHA256 identities against newly fetched source URLs.
Private URLs are never exported; matching is discovery only, not playback verification.
"""
import argparse
import hashlib
import json
from pathlib import Path
from discover import candidate_pool, entries, fetch

def main():
    import os
    from v2.package7_manual_discovery import require_owner_context
    require_owner_context(os.environ, json.loads((Path(__file__).resolve().parent / "tasks/state.json").read_text()))
    p=argparse.ArgumentParser()
    p.add_argument("--old",required=True)
    p.add_argument("--new",required=True)
    p.add_argument("--sources",required=True)
    p.add_argument("--dynamic-sources",default="")
    p.add_argument("--output",required=True)
    p.add_argument("--main", required=True, type=Path)
    p.add_argument("--backup", required=True, type=Path)
    p.add_argument("--deleted-broken-archive", required=True, type=Path)
    p.add_argument("--dedup-archive", required=True, type=Path)
    a=p.parse_args()
    from v2.package_a_transaction import authenticated_blocks
    from v2.secure_archive import _read_regular_bounded
    from v2.discover import parse_exclusion_inventory, parse_inventory
    blocked = authenticated_blocks(_read_regular_bounded(a.deleted_broken_archive, 64*1024*1024),
                                   _read_regular_bounded(a.dedup_archive, 64*1024*1024),
                                   os.environ.get("V2_ARCHIVE_PASSPHRASE"))
    live = _read_regular_bounded(a.main, 64*1024*1024).decode("utf-8-sig")
    backup = _read_regular_bounded(a.backup, 64*1024*1024).decode("utf-8-sig")
    parse_exclusion_inventory(live)
    parse_exclusion_inventory(backup)
    old=json.loads(Path(a.old).read_text())
    new=json.loads(Path(a.new).read_text())
    old_decoded={x["url_sha256"]:x for x in old["channel_results"] if x.get("playback")=="VIDEO_DECODED"}
    new_hashes={x["url_sha256"] for x in new["channel_results"]}
    missing=set(old_decoded)-new_hashes
    sources=json.loads(Path(a.sources).read_text())["sources"]
    dynamic_status="NOT_PROVIDED"
    if a.dynamic_sources:
        dynamic=Path(a.dynamic_sources)
        if dynamic.is_file():
            try:
                catalog=json.loads(dynamic.read_text())
                seen={s["url"] for s in sources}
                added=0
                for item in catalog.get("sources",[])[:80]:
                    url=item.get("url","")
                    if url.startswith("https://") and url not in seen:
                        sources.append({"id":"github-recovered-"+str(added),"url":url,"scope":"candidate"})
                        seen.add(url)
                        added+=1
                dynamic_status="LOADED_"+str(added)
            except (OSError,ValueError,TypeError,KeyError):
                dynamic_status="INVALID_CATALOG"
        else:
            dynamic_status="CATALOG_UNAVAILABLE"
    matched={}
    audit=[]
    loaded=[]
    for s in sources:
        try:
            content=fetch(s["url"])
            _, parsed=parse_inventory(content)
            loaded.append((s["id"],content))
            audit.append({"source":s["id"],"parsed":len(parsed),"status":"OK"})
        except Exception as e:
            audit.append({"source":s["id"],"status":"FETCH_FAILED","error":type(e).__name__})
    if not any(x["status"]=="FETCH_FAILED" for x in audit):
        pool,_=candidate_pool(loaded,live,{s["id"]:s.get("scope","candidate") for s in sources},
                              blocked=blocked,backup_text=backup)
        for item in pool:
            digest=hashlib.sha256(item["url"].encode()).hexdigest()
            if digest in missing:
                matched[digest]={"url_sha256":digest,"historical_source":old_decoded[digest].get("source",""),"rediscovered_source":item["source"],"name":old_decoded[digest].get("name",""),"status":"HISTORICAL_DECODED_URL_REDISCOVERED_NOT_RETESTED"}
    out={"policy":"READ_ONLY_NO_STREAM_URLS_NO_AUTOPUBLISH","old_decoded_missing_from_new":len(missing),"rediscovered_count":len(matched),"still_unmatched":len(missing)-len(matched),"dynamic_catalog_status":dynamic_status,"sources":audit,"rediscovered":list(matched.values())}
    dest=Path(a.output);dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
    print("Historical decoded missing:",len(missing),"rediscovered:",len(matched),"still unmatched:",len(missing)-len(matched))
    if any(x["status"]=="FETCH_FAILED" for x in audit):
        raise SystemExit("Some source fetches failed; recovery coverage is incomplete")
if __name__=="__main__":
    main()
