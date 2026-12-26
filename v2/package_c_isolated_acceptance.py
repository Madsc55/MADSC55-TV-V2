"""Package C read-only receipt. Only private temporary copies; never publishes."""
import base64
import hashlib
import json
import os
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from v2.setup22_live_acceptance import secret_archive_evidence
from v2.package7_manual_discovery import decode_archive
from v2.package_b_readonly_acceptance import verified_decision_blob
from v2.package3_common_engine import load_decisions
from v2.secure_archive import atomic_write
from v2.approved_logo_fill import approved_entries
from v2.package4_owner_metadata import pinned_logo_reader, verify_logo_image
from v2.authorized_vault_external_restore_acceptance import verify_retrieved_vault

ROOT=Path(__file__).resolve().parents[1]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify_registered_png(data):
    """Decode a hash-matched PNG for read-only evidence, including palette PNGs."""
    from io import BytesIO
    from PIL import Image

    if not 0 < len(data) <= 2_000_000 or not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Invalid registered PNG")
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        if not (1 <= image.width <= 4096 and 1 <= image.height <= 4096) or image.n_frames != 1:
            raise ValueError("Unsupported registered PNG dimensions or frames")
        image.verify()
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        image.load()


def verify_registered_svg_structure(data):
    """Recognize a pinned SVG as XML without rendering it or loading references."""
    import re
    from xml.etree import ElementTree

    if not 0 < len(data) <= 2_000_000:
        raise ValueError("Invalid SVG size")
    text = data.decode("utf-8-sig")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", text, re.IGNORECASE):
        raise ValueError("SVG document declarations are not allowed")
    namespace = "{http://www.w3.org/2000/svg}"
    root = ElementTree.fromstring(text)
    graphic_tags = {namespace + kind for kind in ("path", "rect", "circle", "image", "use", "polygon")}
    if root.tag != namespace + "svg" or not any(element.tag in graphic_tags for element in root.iter()):
        raise ValueError("Expected SVG structure with graphic elements")


def logo_receipt(entry, reader=pinned_logo_reader):
    # Only preapproved registry assets; no discovery or stream requests.
    for attempt_number in (1, 2):
        try:
            data = reader(entry["logo_url"], 2_000_000, 8)
            break
        except (TimeoutError, ConnectionResetError):
            if attempt_number == 2:
                return {"status": "UNVERIFIED_IMAGE", "failure_stage": "TRANSIENT_TRANSPORT", "attempts": 2}
        except Exception:
            return {"status": "UNVERIFIED_IMAGE", "failure_stage": "ASSET_READ", "attempts": attempt_number}
    try:
        observed = sha(data)
        try:
            verify_logo_image(data)
        except (ValueError, OSError):
            if observed != entry["logo_sha256"]:
                raise
            if data.startswith(b"\x89PNG\r\n\x1a\n"):
                verify_registered_png(data)
            else:
                verify_registered_svg_structure(data)
                return {
                    "status": "PINNED_SVG_STRUCTURE_MATCH",
                    "observed_sha256": observed,
                    "rendering_verified": False,
                }
        return {
            "status": "CURRENT_IMAGE_DIGEST_MATCH" if observed == entry["logo_sha256"] else "IMAGE_CHANGED_REVIEW_REQUIRED",
            "observed_sha256": observed,
        }
    except Exception:
        return {"status": "UNVERIFIED_IMAGE", "failure_stage": "IMAGE_VALIDATION", "attempts": attempt_number}
    
def publisher_logo_link_receipt(entry, reader=None):
    """Read only the registered publisher page; never follow its links."""
    from urllib.parse import urljoin, urlsplit
    from html.parser import HTMLParser
    from v2.source_provider_setup import read_fixture
    reader = reader or read_fixture
    class Images(HTMLParser):
        def __init__(self):
            super().__init__()
            self.refs = set()
        def handle_starttag(self, tag, attrs):
            values = dict(attrs)
            if tag == "img" and values.get("src"):
                self.refs.add(values["src"])
            if tag == "meta" and values.get("property") in {"og:image","og:image:url"} and values.get("content"):
                self.refs.add(values["content"])
    try:
        observation = {}
        kind, body = reader(entry["publisher_page"],max_bytes=2_000_000,observation=observation)
        if kind != "text/html" or len(body)>2_000_000 or observation.get("host") != urlsplit(entry["publisher_page"]).hostname:
            raise ValueError("Unverified publisher page")
        parser = Images()
        parser.feed(body.decode("utf-8"))
        linked = entry["logo_url"] in {urljoin(entry["publisher_page"],ref) for ref in parser.refs}
        return {"publisher_logo_link_observed":linked,"independent_channel_identity_verified":False}
    except Exception:
        return {"publisher_logo_link_observed":False,"independent_channel_identity_verified":False}


def restore_decisions(env,tmp):
    blob, expected = verified_decision_blob(env)
    target=tmp/"common-decisions.enc"
    atomic_write(target,blob)
    if target.read_bytes()!=blob:
        raise ValueError("Decision ciphertext mismatch")
    rows=load_decisions(target,env["V2_ARCHIVE_PASSPHRASE"])
    if rows != expected:
        raise ValueError("Decision contents mismatch")
    return {
        "status": "AUTHENTICATED_DECISION_INDEX",
        "decision_count": len(expected),
        "runtime_integration_accepted": False,
        "isolated_restore_verified": True,
        "external_storage_verified": False,
    }

def restore_vault(env,tmp):
    blob=decode_archive(env.get("V2_AUTHORIZED_VAULT_SOURCE_B64"))
    digest=env["V2_AUTHORIZED_VAULT_SHA256"]
    if sha(blob)!=digest:
        raise ValueError("Pinned vault digest mismatch")
    source,copy=tmp/"vault-source.enc",tmp/"vault-copy.enc"
    atomic_write(source,blob)
    atomic_write(copy,blob)
    result=verify_retrieved_vault(source,copy,digest,env["V2_AUTHORIZED_VAULT_FERNET_KEY"])
    return {"status":"LOCAL_CRYPTOGRAPHIC_RESTORE","isolated_restore_verified":result["isolated_restore_contents_identical"],"restored_entry_count":result["restored_entry_count"],"external_storage_verified":False}

def attempt(fn):
    try:
        return fn()
    except Exception:
        return {"status":"MISSING_OR_UNVERIFIED_EVIDENCE"}

def vault_readiness(env, tmp):
    """Distinguish unavailable inputs from a failed keyed restore without publishing secrets."""
    names = ("V2_AUTHORIZED_VAULT_SOURCE_B64", "V2_AUTHORIZED_VAULT_SHA256",
             "V2_AUTHORIZED_VAULT_FERNET_KEY")
    missing = [key for key, name in zip(("ciphertext", "digest", "key"), names)
               if not env.get(name)]
    if missing:
        return {"status": "MISSING_OR_UNVERIFIED_EVIDENCE", "missing_components": missing,
                "isolated_restore_verified": False, "external_storage_verified": False}
    result = attempt(lambda: restore_vault(env, tmp))
    return dict(result, missing_components=[], external_storage_verified=False)

def archive_restore_receipts(root, tmp, env):
    """Reuse the production input resolver for actual sealed archive restore evidence."""
    from v2.package8_repository_inputs import NAMES, repository_inputs
    from v2.package_b_readonly_acceptance import archive_coverage
    failure = {"status": "MISSING_OR_UNVERIFIED_EVIDENCE"}
    try:
        # Partial/mismatched repository and secret inputs are never substituted.
        inputs = repository_inputs(root, env)
        if not all(inputs.get(name + suffix) for name in NAMES for suffix in ("_B64", "_SHA256")):
            raise ValueError("Missing authenticated archives")
        deleted, dedup = (decode_archive(inputs[name + "_B64"]) for name in NAMES[:2])
        coverage = archive_coverage(deleted, dedup, inputs)
        if not coverage.get("all_record_hashes_covered"):
            raise ValueError("Incomplete encrypted archive coverage")
    except Exception:
        return {key: dict(failure) for key in ("item46", "item47", "items50_51")}
    source = ("GITHUB_SECRETS" if all(env.get(name + suffix) for name in NAMES
                                      for suffix in ("_B64", "_SHA256"))
              else "PINNED_REPOSITORY_CIPHERTEXT")
    report = {}
    for item, kind in ((46, "DELETED_BROKEN_ARCHIVE"), (47, "DEDUP_ARCHIVE")):
        result = attempt(lambda: secret_archive_evidence(tmp, kind, inputs))
        if result.get("isolated_restore") is True:
            result["archive_source"] = source
        report["item"+str(item)] = result
    decisions = attempt(lambda: restore_decisions(inputs, tmp))
    if decisions.get("isolated_restore_verified") is True:
        decisions["archive_source"] = source
    report["items50_51"] = decisions
    return report


def main():
    if os.environ.get("GITHUB_EVENT_NAME")!="push" or os.environ.get("GITHUB_REF")!="refs/heads/main":
        raise SystemExit("Trusted main push required")
    state=json.loads((ROOT/"v2/tasks/state.json").read_text())["owner_system_first_plan_20261208"]
    if any(state.get(k) is not False for k in ("channel_search_enabled","channel_transfer_enabled","section2_enabled","scheduler_enabled")):
        raise SystemExit("Production hold required")
    report={"playlist_modified":False,"publication_authorized":False,"channel_discovery":False,"item38":{"status":"PINNED_OFFLINE_MATRIX_CI_SEPARATE","positive_real_owner_acceptance":False}}
    with tempfile.TemporaryDirectory(prefix="package-c-") as directory:
        tmp=Path(directory)
        report.update(archive_restore_receipts(ROOT,tmp,os.environ))
        report["item48"]=vault_readiness(os.environ,tmp)
    entries=list(approved_entries((ROOT/"v2/approved_logo_sources.json").read_bytes()).values())
    # Deduplicate approved identical images to avoid repeated upstream traffic.
    assets={(r["logo_url"],r["logo_sha256"]):r for r in entries}
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(logo_receipt,assets.values()))
    asset_evidence = [
        {"asset_url_sha256": sha(url.encode()), "registered_sha256": expected, **result}
        for (url, expected), result in zip(assets, results, strict=True)
    ]
    publisher_assets={(r["publisher_page"],r["logo_url"]):r for r in entries}
    with ThreadPoolExecutor(max_workers=2) as pool:
        links=list(pool.map(publisher_logo_link_receipt,publisher_assets.values()))
    report["item44"]={"publisher_asset_pairs":len(links),"publisher_logo_links_observed":sum(r["publisher_logo_link_observed"] for r in links),"registered_unique_assets":len(assets),"current_digest_matches":sum(r["status"]=="CURRENT_IMAGE_DIGEST_MATCH" for r in results),"changed_assets":sum(r["status"]=="IMAGE_CHANGED_REVIEW_REQUIRED" for r in results),"unverified_assets":sum(r["status"]=="UNVERIFIED_IMAGE" for r in results),"independent_publisher_identity_reverified":False}
    report["item44"]["asset_evidence"] = asset_evidence
    report["item44"]["svg_structure_matches"] = sum(
        item["status"] == "PINNED_SVG_STRUCTURE_MATCH" for item in asset_evidence
    )
    (Path(os.environ["RUNNER_TEMP"])/"package-c-acceptance.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
