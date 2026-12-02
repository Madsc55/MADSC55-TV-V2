"""Read-only foreign archive encryption audit; never fetch keys or decrypt."""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin
from collections import Counter
from nonforeign_fresh_full import inventory
from playlist_parts_manager import PLAYLIST, checksum
from shared_url_safe_probe import bounded_get, SafeFetchError

def observe(url, fetch=bounded_get):
    try:
        for _ in range(3):
            data=fetch(url,256000,6)
            if not data.lstrip().startswith(b"#EXTM3U"):
                return "NOT_HLS_UNDETERMINED"
            lines=data.decode("utf-8-sig",errors="strict").splitlines()
            methods=[]
            for line in lines:
                if line.startswith(("#EXT-X-KEY:","#EXT-X-SESSION-KEY:")):
                    method=re.search(r"(?:^|,)METHOD=([A-Z0-9-]+)(?:,|$)",line.split(":",1)[1])
                    if method and method.group(1) in {"AES-128","SAMPLE-AES","SAMPLE-AES-CTR"}:
                        methods.append(method.group(1))
            if methods:
                return "HLS_ENCRYPTION_DECLARED"
            if any(line.startswith("#EXT-X-STREAM-INF:") for line in lines):
                variants=[line.strip() for line in lines if line.strip() and not line.startswith("#")]
                if len(variants)!=1:
                    return "MULTIPLE_VARIANTS_UNDETERMINED"
                url=urljoin(url,variants[0])
                continue
            return "NO_HLS_ENCRYPTION_DECLARED"
        return "DEPTH_UNDETERMINED"
    except (SafeFetchError,UnicodeError,ValueError,OSError):
        return "UNDETERMINED"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--shard",type=int,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=PLAYLIST.read_bytes()
    rows=inventory(raw,"foreign")
    if not 0<=a.shard<32:
        raise ValueError("Invalid shard")
    subset=rows[a.shard*500:(a.shard+1)*500]
    def check(row):
        return {k:row[k] for k in ("position","record_sha256","url_sha256")} | {"status":observe(row["url"]) if row.get("url") else "UNDETERMINED"}
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(check,subset))
    if PLAYLIST.read_bytes()!=raw:
        raise ValueError("Playlist changed")
    a.output.write_text(json.dumps({"playlist_sha256":checksum(raw),"shard":a.shard,"total":len(rows),"results":results},indent=2))
    print(dict(Counter(x["status"] for x in results)))

if __name__=="__main__":
    main()
