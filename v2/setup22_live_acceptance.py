"""Manual setup acceptance: fixed identity metadata and existing private evidence only.
Never searches channels, requests streams, writes S3 or changes a playlist.
Unavailable evidence remains blocked; machine checks are not device certification.
"""
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from v2.source_metadata_adapters import verify
from v2.private_source_clients import load_s3_archives, create_s3_client, s3_settings
from v2.package5_archive_ibo import restore_independent
from v2.authorized_vault_external_restore_acceptance import verify_retrieved_vault
from v2.package6_setup_security import playlist_integrity

ROOT = Path(__file__).resolve().parents[1]
ITEMS = tuple(range(13,28)) + (46,47,48,49,52,53,54)
FIXED = {
    13: ("github-api",), 14: ("gitlab-api",), 15: ("codeberg-repository",),
    16: ("gitea-repository",), 17: ("bitbucket",),
    18: ("hugging-face-api","launchpad-ubuntu-identity"),
    19: ("gitee","internet-archive"),
    27: ("iptv-org","free-tv","legal-iptv","sphinxroot-iptv"),
}
# No generic search, playlist endpoint, API query, or provider redirect is permitted.

def require_manual(env, state):
    expected = {"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REF":"refs/heads/main",
                "GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2","GITHUB_ACTOR":"Madsc55",
                "GITHUB_TRIGGERING_ACTOR":"Madsc55"}
    if any(env.get(k)!=v for k,v in expected.items()):
        raise ValueError("Manual OWNER main dispatch required")
    plan=state["owner_system_first_plan_20261208"]
    if any(plan.get(k) is not False for k in ("section2_enabled","channel_search_enabled",
                                             "channel_transfer_enabled","scheduler_enabled")):
        raise ValueError("Setup hold not intact")

def pinned_object(client, bucket, key, version, digest, limit=64*1024*1024):
    if not version or version=="null" or not re.fullmatch(r"[a-f0-9]{64}",digest):
        raise ValueError("Independent pinned object reference required")
    response=client.get_object(Bucket=bucket,Key=key,VersionId=version)
    body=response["Body"]
    try:
        n=response.get("ContentLength")
        if response.get("VersionId")!=version or type(n) is not int or not 0<n<=limit:
            raise ValueError("Object version or size mismatch")
        data=body.read(n+1)
        if len(data)!=n or hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError("Object digest mismatch")
        return data
    finally:
        body.close()

def run(root, env):
    root=Path(root)
    require_manual(env,json.loads((root/"v2/tasks/state.json").read_text()))
    before=playlist_integrity(root)
    rows={i:{"status":"BLOCKED","reason":"No independently approved evidence for full item"} for i in ITEMS}
    for item, providers in FIXED.items():
        results={}
        for provider in providers:
            try:
                results[provider]=verify(provider)["status"]
            except Exception:
                results[provider]="READ_FAILED"
        rows[item]={"status":"PARTIAL" if any(v=="METADATA_IDENTITY_OK" for v in results.values()) else "BLOCKED",
                    "fixed_identity_checks":results,"full_api_acceptance":False}
    with tempfile.TemporaryDirectory(prefix="setup22-") as directory:
        tmp=Path(directory)
        try:
            a,b=load_s3_archives(env)
            for item,kind,blob in ((46,"DELETED_BROKEN_ARCHIVE",a),(47,"DEDUP_ARCHIVE",b)):
                receipt=restore_independent(kind,blob,tmp/(kind+".enc"),env[kind+"_SHA256"],env["V2_ARCHIVE_PASSPHRASE"])
                rows[item]={"status":"VERIFIED","isolated_restore":receipt["isolated_restore_verified"]}
            rows[49]={"status":"PARTIAL","versioned_s3_readback_verified":True,
                      "new_backup_created":False,"reason":"Read-only check cannot certify a new S3 write"}
        except Exception:
            pass
        try:
            _,bucket,prefix=s3_settings(env)
            client=create_s3_client(env)
            if client.get_bucket_versioning(Bucket=bucket).get("Status")!="Enabled":
                raise ValueError("Versioning required")
            digest=env["V2_AUTHORIZED_VAULT_SHA256"]
            key=prefix+"/AUTHORIZED_TURKISH_VAULT/"+digest+".enc"
            data=pinned_object(client,bucket,key,env["V2_AUTHORIZED_VAULT_S3_VERSION_ID"],digest)
            import base64
            source=tmp/"vault-source.enc"
            copy=tmp/"vault-copy.enc"
            original=base64.b64decode(env["V2_AUTHORIZED_VAULT_SOURCE_B64"],validate=True)
            if not 0<len(original)<=64*1024*1024:
                raise ValueError("Source size")
            for path,blob in ((source,original),(copy,data)):
                with path.open("xb") as f:
                    os.fchmod(f.fileno(),0o600)
                    f.write(blob)
            verify_retrieved_vault(source,copy,digest,env["V2_AUTHORIZED_VAULT_FERNET_KEY"])
            rows[48]={"status":"VERIFIED","isolated_restore":True,"versioned_s3_readback_verified":True}
        except Exception:
            pass
        # Device observation must come from an actual device. A runner cannot
        # manufacture evidence of cache behavior or favorite interaction.
        try:
            from v2.ibo_device_acceptance import validate_category_report
            raw=(root/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
            report=json.loads(env["V2_SETUP_IBO_CATEGORY_REPORT_JSON"])
            result=validate_category_report(report,raw)
            rows[52]={"status":"PARTIAL","category_status":result["status"],
                      "device_origin_review_required":True}
        except Exception:
            pass
        rows[53]["reason"]="Existing device favorite interaction evidence and independent review required"
        rows[54]["reason"]="Existing 1000/2000/2500 package bytes and independently bound evidence required"
    after=playlist_integrity(root)
    if before!=after:
        raise ValueError("Playlist integrity changed")
    return {"schema":1,"items":rows,"verified":sum(r["status"]=="VERIFIED" for r in rows.values()),
            "channel_search_ran":False,"stream_requested":False,"playlist_modified":False,
            "s3_write_performed":False,"scheduler_enabled":False,"section2_enabled":False,
            "full_acceptance":all(r["status"]=="VERIFIED" for r in rows.values())}

def main():
    try:
        report=run(ROOT,os.environ)
        output=Path(os.environ["RUNNER_TEMP"])/"setup22-summary.json"
        with output.open("x",encoding="utf-8") as f:
            json.dump(report,f,indent=2,sort_keys=True)
        print(json.dumps(report,sort_keys=True))
        return 0 if report["full_acceptance"] else 2
    except Exception:
        print("Setup acceptance stopped; no private data disclosed")
        return 1

if __name__=="__main__":
    raise SystemExit(main())
