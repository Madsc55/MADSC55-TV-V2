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
    13: ("github-api",), 14: ("gitlab-runner-diagnostic",), 15: ("codeberg-repository",),
    16: ("codeberg-forgejo-version","disroot-forgejo-version"), 17: ("bitbucket-python-diagnostic",),
    18: ("hugging-face-api","launchpad-ubuntu-identity"),
    19: ("gitee","internet-archive"),
    27: ("iptv-org","free-tv","legal-iptv","sphinxroot-iptv"),
}
# Only these fixed metadata identities are queried; no generic search or playlist endpoints.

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

ARCHIVE_KEYS=("AWS_REGION","AWS_ACCESS_KEY_ID","AWS_SECRET_ACCESS_KEY","V2_ARCHIVE_S3_BUCKET","V2_ARCHIVE_S3_PREFIX","V2_ARCHIVE_PASSPHRASE")
VAULT_KEYS=("V2_AUTHORIZED_VAULT_SHA256","V2_AUTHORIZED_VAULT_S3_VERSION_ID","V2_AUTHORIZED_VAULT_SOURCE_B64","V2_AUTHORIZED_VAULT_FERNET_KEY")

def missing(env, keys):
    return [k for k in keys if not env.get(k,"").strip()]

def diagnostic(error):
    # Never emit exception strings, URLs, credentials or plaintext.
    response=getattr(error,"response",{})
    code=response.get("Error",{}).get("Code") if isinstance(response,dict) else None
    return code if code in {"AccessDenied","NoSuchKey","NoSuchVersion","InvalidAccessKeyId","ExpiredToken","SignatureDoesNotMatch","NoSuchBucket"} else type(error).__name__

def inventory_evidence(raw, integrity):
    from collections import defaultdict
    from v2.playlist_parts_manager import split_records
    from v2.ibo_import_visibility_audit import audit, record_fields
    from v2.channel_command_engine import record_url
    from v2.shared_url_identity import normalized_url
    _,records=split_records(raw)
    result=audit(raw)
    ids=defaultdict(set)
    empty=0
    ambiguous=0
    for record in records:
        try:
            attrs,_,_=record_fields(record)
            values=attrs.get(b"tvg-id",[])
            if len(values)>1:
                ambiguous+=1
                continue
            if not values or not values[0].strip():
                empty+=1
                continue
            url=normalized_url(record_url(record))
            if not url:
                ambiguous+=1
                continue
            ids[values[0].decode("utf-8").strip().casefold()].add(url)
        except (ValueError,UnicodeError):
            ambiguous+=1
    packages={}
    for target in (1000,2000,2500):
        subset=records[:target]
        packages[str(target)]={"records":len(subset),"exact_target":len(subset)==target,
            "unique_record_count":len(set(subset)),
            "record_sequence_sha256":hashlib.sha256(b"".join(subset)).hexdigest(),
            "av_evidence_verified":False}
    return {"playlist_sha256":integrity["playlist_sha256"],"parts":integrity["parts"],
        "physical_records":len(records),"category_count":len(result["categories"]),
        "category_header_mismatches":sum(v["header_matches_records"] is not True for v in result["categories"].values()),
        "distinct_stream_id_collision_groups":sum(len(v)>1 for v in ids.values()),
        "missing_tvg_id_records":empty,"ambiguous_records":ambiguous,"packages":packages}

# Fixed local locations only; no recursive discovery or arbitrary path input.
LOCAL_DIRS=("", "v2", "v2/archives", "v2/private", "archives", "private")

def local_encrypted(root, name, digest, limit=64*1024*1024):
    import stat
    if name not in ("DELETED_BROKEN_ARCHIVE.enc","DEDUP_ARCHIVE.enc","AUTHORIZED_TURKISH_VAULT.enc"):
        raise ValueError("Unregistered encrypted input")
    if not re.fullmatch(r"[a-f0-9]{64}",digest or ""):
        raise ValueError("Independent pinned digest required")
    root=Path(root)
    candidates=[]
    for directory in LOCAL_DIRS:
        path=root/directory/name
        if any(p.is_symlink() for p in (path,*path.parents)):
            raise ValueError("Symlink encrypted input")
        if path.exists():
            candidates.append(path)
    if not candidates:
        raise FileNotFoundError("No approved local encrypted file")
    found=None
    for path in candidates:
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        try:
            info=os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or not 0<info.st_size<=limit:
                raise ValueError("Invalid encrypted input")
            with os.fdopen(fd,"rb",closefd=False) as stream:
                raw=stream.read(limit+1)
            if len(raw)!=info.st_size or hashlib.sha256(raw).hexdigest()!=digest:
                raise ValueError("Local digest mismatch")
            if found is not None and found!=raw:
                raise ValueError("Conflicting local encrypted files")
            found=raw
        finally:
            os.close(fd)
    return found

def secret_archive_evidence(tmp,kind,env):
    # Reuse the production decoder, never its discovery entrypoint.
    from v2.package7_manual_discovery import decode_archive
    if kind not in ("DELETED_BROKEN_ARCHIVE","DEDUP_ARCHIVE"):
        raise ValueError("Unsupported archive")
    if missing(env,(kind+"_B64",kind+"_SHA256","V2_ARCHIVE_PASSPHRASE")):
        raise ValueError("Missing encrypted archive configuration")
    digest=env[kind+"_SHA256"]
    if not re.fullmatch(r"[a-f0-9]{64}",digest):
        raise ValueError("Invalid archive digest")
    blob=decode_archive(env[kind+"_B64"])
    receipt=restore_independent(kind,blob,tmp/(kind+".enc"),digest,env["V2_ARCHIVE_PASSPHRASE"])
    return {"secret_archive_verified":True,"isolated_restore":receipt["isolated_restore_verified"],
            "external_storage_verified":False,"archive_source":"GITHUB_SECRETS"}


def local_archive_evidence(root,tmp,kind,env):
    digest=env.get(kind+"_SHA256","")
    secret=env.get("V2_ARCHIVE_PASSPHRASE","")
    if not secret:
        raise ValueError("Missing archive key")
    blob=local_encrypted(root,kind+".enc",digest)
    receipt=restore_independent(kind,blob,tmp/(kind+".enc"),digest,secret)
    return {"local_restore_verified":receipt["isolated_restore_verified"],
            "external_storage_verified":False}

def local_vault_evidence(root,tmp,env):
    digest=env.get("V2_AUTHORIZED_VAULT_SHA256","")
    key=env.get("V2_AUTHORIZED_VAULT_FERNET_KEY","")
    if not key:
        raise ValueError("Missing vault key")
    blob=local_encrypted(root,"AUTHORIZED_TURKISH_VAULT.enc",digest)
    paths=(tmp/"local-vault-source.enc",tmp/"local-vault-copy.enc")
    for path in paths:
        with path.open("xb") as stream:
            os.fchmod(stream.fileno(),0o600)
            stream.write(blob)
    receipt=verify_retrieved_vault(*paths,digest,key)
    return {"local_restore_verified":receipt["isolated_restore_contents_identical"],
            "external_storage_verified":False}

# Non-channel setup fixtures, not search endpoints or catalogue downloads.
FIXED_SETUP_FIXTURES={
    20:(),
    21:("pastebin","rentry"),
    22:("githubusercontent-connection",),
}
# HEAD requests to fixed public service roots only; no response body or search.
FIXED_SERVICE_ROOTS={
    20:{"gitlab-pages":"https://pages.gitlab.io/"},
    21:{"dpaste":"https://dpaste.org/"},
    22:{"statically":"https://cdn.statically.io/"},
    25:{"trt":"https://www.trt.net.tr/","aztv":"https://aztv.az/"},
    23:{"brave-search":"https://api.search.brave.com/","google-custom-search":"https://customsearch.googleapis.com/"},
    24:{"youtube":"https://www.googleapis.com/"},
    26:{"onureroz-catalogue":"https://onureroz.com/"},
}
def _service_head_once(url):
    from v2.shared_url_safe_probe import vetted_target,PinnedHTTPS
    if url not in {u for group in FIXED_SERVICE_ROOTS.values() for u in group.values()}:
        raise ValueError("Unregistered service root")
    scheme,host,port,ip,path=vetted_target(url)
    if scheme!="https" or port!=443 or path!="/":
        raise ValueError("Fixed HTTPS root required")
    conn=PinnedHTTPS(host,port,ip,8)
    try:
        conn.request("HEAD",path,headers={"User-Agent":"MADSC55-TV-V2/2.0 setup","Accept":"application/json, text/html"})
        response=conn.getresponse()
        return {"status":"HTTPS_RESPONSE","http_status":response.status,"api_verified":False,
                "http_success":200<=response.status<300}
    finally:
        conn.close()

def service_head(url):
    # Retry only transport failures, never HTTP access denials or rate limits.
    # Each attempt independently resolves and pins a public HTTPS address.
    for attempt in range(2):
        try:
            return dict(_service_head_once(url),attempts=attempt+1)
        except (OSError,TimeoutError):
            if attempt==1:
                raise

def verify_with_transport_retry(provider):
    result=verify(provider)
    if result.get("status")=="READ_ERROR":
        result=verify(provider)
        return dict(result,attempts=2)
    return dict(result,attempts=1)

def additional_source_evidence():
    from v2.source_provider_setup import check_provider
    from v2.package2_connectors import registry
    result={}
    for item in range(20,27):
        rows={}
        for name in FIXED_SETUP_FIXTURES.get(item,()):
            try:
                rows[name]=check_provider(name)["status"]
            except Exception as error:
                rows[name]=diagnostic(error)
        if item == 20:
            from v2.source_pages_setup import FIXTURES as PAGES, observe as pages_observe
            receipt = pages_observe(tuple(PAGES))
            for row in receipt["results"]:
                rows[row["provider"]] = row
        if item == 22:
            from v2.source_setup_pinned_file import observe as pinned_observe
            receipt = pinned_observe()
            for row in receipt["results"]:
                rows[row["provider"]] = row
        for name,url in FIXED_SERVICE_ROOTS.get(item,{}).items():
            if item in (20,22):
                # Exact Pages deployments and pinned files supersede the HEAD-only diagnostics.
                continue
            try:
                rows[name]=service_head(url)
            except Exception as error:
                rows[name]={"status":"READ_ERROR","diagnostic":diagnostic(error)}
        pending=[name for name,row in registry().items() if row["item"]==item and row["mode"] in ("approved_instance_required","legacy_credentials_required")]
        ok=any(v=="SETUP_FIXTURE_OK" or isinstance(v,dict) and v.get("status") in {"HTTPS_RESPONSE","PINNED_BYTES_OK","PAGES_DEPLOYMENT_OK"} for v in rows.values())
        result[item]={"status":"PARTIAL" if ok else "BLOCKED","fixed_access_checks":rows,
                      "configuration_required":pending,"full_api_acceptance":False}
    return result

def isolated_crypto_selftest(passphrase):
    # Synthetic payload only. No actual archive, playlist, or vault data is read.
    import base64
    from cryptography.fernet import Fernet,InvalidToken
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
    from cryptography.exceptions import InvalidTag
    from v2.secure_archive import encrypt,decrypt
    raw=os.urandom(128)
    expected=hashlib.sha256(raw).digest()
    encrypted=encrypt(raw,passphrase)
    recovered=decrypt(encrypted,passphrase)
    if recovered!=raw or hashlib.sha256(recovered).digest()!=expected:
        raise ValueError("AES roundtrip mismatch")
    try:
        decrypt(encrypted[:-1]+bytes([encrypted[-1]^1]),passphrase)
    except InvalidTag:
        pass
    else:
        raise ValueError("AES tamper accepted")
    salt=os.urandom(16)
    key=base64.urlsafe_b64encode(Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(passphrase.encode()))
    f=Fernet(key)
    token=f.encrypt(raw)
    restored=f.decrypt(token)
    if restored!=raw or hashlib.sha256(restored).digest()!=expected:
        raise ValueError("Fernet roundtrip mismatch")
    try:
        f.decrypt(token[:-4]+b"AAAA")
    except InvalidToken:
        pass
    else:
        raise ValueError("Fernet tamper accepted")
    return {"aes_gcm_roundtrip_verified":True,"fernet_roundtrip_verified":True,
            "sha256_verified":True,"tamper_rejected":True,"synthetic_fixture_only":True,
            "real_archive_restore_verified":False,"external_storage_verified":False}

def run(root, env):
    root=Path(root)
    require_manual(env,json.loads((root/"v2/tasks/state.json").read_text()))
    before=playlist_integrity(root)
    rows={i:{"status":"BLOCKED","reason":"No independently approved evidence for full item"} for i in ITEMS}
    for item, providers in FIXED.items():
        results={}
        diagnostics={}
        for provider in providers:
            try:
                result=verify_with_transport_retry(provider)
                results[provider]=result["status"]
                if result.get("diagnostic"):
                    diagnostics[provider]=result["diagnostic"]
            except Exception:
                results[provider]="READ_FAILED"
        if item==16 and not any(v=="METADATA_IDENTITY_OK" for v in results.values()):
            # Optional legacy fallback; never replace the independent Forgejo identities.
            try:
                fallback=verify_with_transport_retry("gitea-version-diagnostic")
                results["gitea-version-diagnostic"]=fallback["status"]
                if fallback.get("diagnostic"):
                    diagnostics["gitea-version-diagnostic"]=fallback["diagnostic"]
            except Exception:
                results["gitea-version-diagnostic"]="READ_FAILED"
        rows[item]={"status":"PARTIAL" if any(v=="METADATA_IDENTITY_OK" for v in results.values()) else "BLOCKED",
                    "fixed_identity_checks":results,"provider_diagnostics":diagnostics,"full_api_acceptance":False}
    from v2.source_setup_contracts import setup_item
    item17 = setup_item(17)
    rows[17]["fixed_setup_checks"] = item17["results"]
    if any(r["status"] in {"FIXED_PROJECT_IDENTITY_OK","GIT_HEAD_ADVERTISED"} for r in item17["results"]):
        rows[17]["status"] = "PARTIAL"
    rows.update(additional_source_evidence())
    raw=(root/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
    try:
        evidence=inventory_evidence(raw,before)
        rows[52]={"status":"PARTIAL","file_records":evidence["physical_records"],"category_count":evidence["category_count"],"category_header_mismatches":evidence["category_header_mismatches"],"device_origin_review_required":True}
        rows[53]={"status":"PARTIAL","distinct_stream_id_collision_groups":evidence["distinct_stream_id_collision_groups"],"missing_tvg_id_records":evidence["missing_tvg_id_records"],"ambiguous_records":evidence["ambiguous_records"],"device_verified":False}
        rows[54]={"status":"PARTIAL","parts":evidence["parts"],"packages":evidence["packages"],"device_verified":False}
    except Exception as error:
        for i in (52,53,54):
            rows[i]["diagnostic"]=diagnostic(error)
    with tempfile.TemporaryDirectory(prefix="setup22-") as directory:
        tmp=Path(directory)
        for item,kind in ((46,"DELETED_BROKEN_ARCHIVE"),(47,"DEDUP_ARCHIVE")):
            secret_absent=missing(env,(kind+"_B64",kind+"_SHA256","V2_ARCHIVE_PASSPHRASE"))
            if secret_absent:
                rows[item]["missing_secret_configuration"]=secret_absent
            else:
                try:
                    with tempfile.TemporaryDirectory(prefix="secret-archive-",dir=tmp) as local:
                        evidence=secret_archive_evidence(Path(local),kind,env)
                    rows[item].update(evidence,status="PARTIAL",reason="GitHub Secrets restore verified; external storage acceptance pending")
                except Exception as error:
                    rows[item]["secret_diagnostic"]=diagnostic(error)
                    # A configured but invalid primary source cannot be masked by a fallback.
                    continue
            absent=missing(env,ARCHIVE_KEYS+(kind+"_SHA256",kind+"_S3_VERSION_ID"))
            if absent:
                rows[item]["missing_configuration"]=absent
            else:
                try:
                    _,bucket,prefix=s3_settings(env)
                    client=create_s3_client(env)
                    if client.get_bucket_versioning(Bucket=bucket).get("Status")!="Enabled":
                        raise ValueError("Versioning required")
                    digest=env[kind+"_SHA256"]
                    blob=pinned_object(client,bucket,prefix+"/"+kind+"/"+digest+".enc",env[kind+"_S3_VERSION_ID"],digest)
                    receipt=restore_independent(kind,blob,tmp/(kind+".enc"),digest,env["V2_ARCHIVE_PASSPHRASE"])
                    rows[item].update(status="VERIFIED",isolated_restore=receipt["isolated_restore_verified"],versioned_s3_readback_verified=True,external_storage_verified=True,reason="Versioned S3 restore verified")
                except Exception as error:
                    rows[item]["diagnostic"]=diagnostic(error)
        rows[49]={"status":"PARTIAL" if all(rows[i]["status"]=="VERIFIED" for i in (46,47)) else "BLOCKED",
                  "versioned_s3_readback_verified":all(rows[i]["status"]=="VERIFIED" for i in (46,47)),
                  "new_backup_created":False,"missing_configuration":missing(env,ARCHIVE_KEYS),
                  "reason":"Read-only check cannot certify a new S3 write"}
        try:
            absent=missing(env,ARCHIVE_KEYS+VAULT_KEYS)
            if absent:
                rows[48]["missing_configuration"]=absent
                raise ValueError("Missing vault configuration")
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
        except Exception as error:
            rows[48]["diagnostic"]=diagnostic(error)
        # A local cryptographic restore is useful evidence, not S3/provider proof.
        for item,kind in ((46,"DELETED_BROKEN_ARCHIVE"),(47,"DEDUP_ARCHIVE"),(48,"AUTHORIZED_TURKISH_VAULT")):
            if rows[item]["status"]=="VERIFIED" or rows[item].get("secret_archive_verified") or rows[item].get("secret_diagnostic"):
                continue
            try:
                with tempfile.TemporaryDirectory(prefix="local-archive-",dir=tmp) as local:
                    evidence=(local_vault_evidence(root,Path(local),env) if item==48
                              else local_archive_evidence(root,Path(local),kind,env))
                rows[item].update(evidence,status="PARTIAL",reason="Local cryptographic restore verified; external acceptance pending")
            except Exception as error:
                rows[item]["local_diagnostic"]=diagnostic(error)
        # A synthetic cryptographic acceptance is distinct from restoring historical bytes.
        if env.get("V2_ARCHIVE_PASSPHRASE"):
            try:
                selftest=isolated_crypto_selftest(env["V2_ARCHIVE_PASSPHRASE"])
                for item in (46,47,48,49):
                    if rows[item]["status"]!="VERIFIED":
                        rows[item]["isolated_crypto_selftest"]=selftest
                        if rows[item]["status"]=="BLOCKED" and not rows[item].get("secret_diagnostic"):
                            rows[item]["status"]="PARTIAL"
                            rows[item]["reason"]="Synthetic cryptography passed; actual archive/storage acceptance pending"
            except Exception as error:
                for item in (46,47,48,49):
                    rows[item]["crypto_selftest_diagnostic"]=diagnostic(error)
        # Device observation must come from an actual device. A runner cannot
        # manufacture evidence of cache behavior or favorite interaction.
        try:
            from v2.ibo_device_acceptance import validate_category_report
            raw=(root/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
            report=json.loads(env["V2_SETUP_IBO_CATEGORY_REPORT_JSON"])
            result=validate_category_report(report,raw)
            rows[52].update(category_status=result["status"],device_origin_review_required=True)
        except Exception as error:
            rows[52]["missing_configuration"]=missing(env,("V2_SETUP_IBO_CATEGORY_REPORT_JSON",))
            rows[52]["device_diagnostic"]=diagnostic(error)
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
        if not report["full_acceptance"]:
            print("ACCEPTANCE_INCOMPLETE: required independent evidence remains unverified; exit 2 is intentional")
        return 0 if report["full_acceptance"] else 2
    except Exception:
        print("Setup acceptance stopped; no private data disclosed")
        return 1

if __name__=="__main__":
    raise SystemExit(main())
