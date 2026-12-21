"""Restricted live discovery evidence, without publishing unverified URLs."""
from v2.block3_turkic_admission import QUERIES
from v2.stage2_unified_runner import github_evidence, youtube_live
from v2.federated_m3u_source_discovery import discover_provider
from v2.official_sites_discovery import select_official_sites
from v2.stage1_metadata_refresh import fetch
import json

def collect(token):
    results={}
    def run(name,fn):
        try:
            results[name]=fn()
        except Exception as exc:
            results[name]={"status":"INCOMPLETE","error":type(exc).__name__}
    run("github_gist",lambda:github_evidence(token))
    for provider in ("gitlab","codeberg"):
        run(provider,lambda p=provider:discover_provider(p,queries=QUERIES))
    run("youtube",youtube_live)
    def official():
        rows=select_official_sites(json.loads(fetch("https://iptv-org.github.io/api/channels.json",25000000)),worldwide=True)
        return {"sites":[r for r in rows if r.get("country") in {"TR","AZ","TM","KZ","UZ","KG"}],"status":"DIRECTORY_ONLY"}
    run("official_tv",official)
    return results

def merge_eligible(pr, runs, expected_head):
    """The caller must use an expected-head merge and not bypass branch protection."""
    if pr.get("head_sha")!=expected_head or pr.get("state")!="open" or pr.get("draft") or not pr.get("mergeable"):
        return False
    for name in ("Offline CI","V2 Main Production Security Gate","Package A source setup receipts"):
        matching=[r for r in runs if r.get("name")==name]
        if len(matching)!=1 or matching[0].get("head_sha")!=expected_head or matching[0].get("status")!="completed" or matching[0].get("conclusion")!="success":
            return False
    return True
