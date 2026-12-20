"""Explicit private storage and scoped provider API clients; no import-time IO."""
import hashlib
import json
import re
from urllib.parse import urlencode
from urllib.error import HTTPError
from v2.shared_url_safe_probe import vetted_target, PinnedHTTPS

KINDS=("DELETED_BROKEN_ARCHIVE","DEDUP_ARCHIVE")
SHA=re.compile(r"[0-9a-f]{64}")
BUCKET=re.compile(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]")
PREFIX=re.compile(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*")
PROVIDERS={
    "github":("https://api.github.com/search/repositories","q","GITHUB_READ_API_TOKEN","Authorization","Bearer "),
    "gitlab":("https://gitlab.com/api/v4/projects","search","GITLAB_READ_API_TOKEN","PRIVATE-TOKEN",""),
    "codeberg":("https://codeberg.org/api/v1/repos/search","q","CODEBERG_READ_API_TOKEN","Authorization","token "),
    "brave":("https://api.search.brave.com/res/v1/web/search","q","BRAVE_SEARCH_API_KEY","X-Subscription-Token",""),
}
QUERIES=("Türk IPTV","TR IPTV","IPTV TR","Türkiye IPTV","TR M3U8","TR m3u listesi","Türkiye M3U","Türkçe M3U8","Türkçe canlı TV","Azerbaycan TV","KKTC TV","Türkmen TV","Kazak TV","Özbek TV","Kırgız TV","Türk diaspora TV")

def required(env, key):
    value=env.get(key)
    if not isinstance(value,str) or not value.strip() or any(ord(c)<32 or ord(c)==127 for c in value):
        raise ValueError("Required private configuration missing: "+key)
    return value

def s3_settings(env):
    region=required(env,"AWS_REGION")
    bucket=required(env,"V2_ARCHIVE_S3_BUCKET")
    prefix=required(env,"V2_ARCHIVE_S3_PREFIX")
    if not re.fullmatch(r"[a-z]{2}(?:-gov)?-[a-z]+-\d",region) or not BUCKET.fullmatch(bucket) or not PREFIX.fullmatch(prefix):
        raise ValueError("Invalid archive storage configuration")
    return region,bucket,prefix

def create_s3_client(env, *, factory=None):
    region,_,_=s3_settings(env)
    access=required(env,"AWS_ACCESS_KEY_ID")
    secret=required(env,"AWS_SECRET_ACCESS_KEY")
    session=required(env,"AWS_SESSION_TOKEN") if env.get("AWS_SESSION_TOKEN") else None
    if factory is None:
        import boto3
        from botocore.config import Config
        factory=boto3.client
        options={"config":Config(connect_timeout=8,read_timeout=20,retries={"total_max_attempts":2},s3={"addressing_style":"virtual"},proxies={})}
    else:
        options={}
    return factory("s3",region_name=region,aws_access_key_id=access,
                   aws_secret_access_key=secret,aws_session_token=session,**options)

def load_s3_archives(env, *, factory=None):
    # Provider-only receipt jobs do not load archive dependencies.
    from v2.discovery_archive_readiness import verify_archives, MAX_ARCHIVE_BYTES

    _,bucket,prefix=s3_settings(env)
    passphrase=required(env,"V2_ARCHIVE_PASSPHRASE")
    specs=[]
    for kind in KINDS:
        digest=required(env,kind+"_SHA256")
        version=required(env,kind+"_S3_VERSION_ID")
        if not SHA.fullmatch(digest) or version=="null" or len(version)>1024:
            raise ValueError("Invalid reviewed archive reference")
        specs.append((kind,digest,version))
    client=create_s3_client(env,factory=factory)
    if client.get_bucket_versioning(Bucket=bucket).get("Status")!="Enabled":
        raise ValueError("Versioned archive storage required")
    payloads=[]
    for kind,digest,version in specs:
        response=client.get_object(Bucket=bucket,Key=prefix+"/"+kind+"/"+digest+".enc",VersionId=version)
        body=response["Body"]
        try:
            length=response.get("ContentLength")
            if response.get("VersionId")!=version or type(length) is not int or not 0<length<=MAX_ARCHIVE_BYTES:
                raise ValueError("Archive version or size mismatch")
            data=body.read(length+1)
            if len(data)!=length or hashlib.sha256(data).hexdigest()!=digest:
                raise ValueError("Archive digest mismatch")
            payloads.append(data)
        finally:
            body.close()
    verify_archives(*payloads,deleted_sha256=specs[0][1],dedup_sha256=specs[1][1],secret=passphrase)
    return tuple(payloads)

def backup_s3_archive(env,kind,blob,*,factory=None):
    _,bucket,prefix=s3_settings(env)
    secret=required(env,"V2_ARCHIVE_PASSPHRASE")
    if kind not in KINDS:
        raise ValueError("Unknown archive kind")
    from v2.package5_archive_ibo import s3_backup, verify_archive
    verify_archive(kind,blob,hashlib.sha256(blob).hexdigest(),secret)
    return s3_backup(create_s3_client(env,factory=factory),bucket,prefix,kind,blob,secret)

def api_read(url,headers,limit=2_000_000, *, with_headers=False):
    scheme,host,port,ip,path=vetted_target(url)
    if scheme!="https" or port!=443:
        raise ValueError("HTTPS required")
    conn=PinnedHTTPS(host,port,ip,8)
    try:
        conn.request("GET",path,headers={**headers,"Accept-Encoding":"identity","Accept":"application/json","User-Agent":"MADSC55-TV-V2"})
        response=conn.getresponse()
        if response.status!=200:
            raise HTTPError(url,response.status,"Provider request failed",dict(response.getheaders()),None)
        length=response.getheader("Content-Length")
        if response.getheader("Content-Encoding","identity").lower()!="identity" or (length is not None and (not length.isdecimal() or int(length)>limit)):
            raise ValueError("Unsupported API response")
        raw=response.read(limit+1)
        if not (0 <= len(raw) <= limit if with_headers else 0 < len(raw) <= limit) or (length is not None and len(raw)!=int(length)):
            raise ValueError("Incomplete API response")
        if with_headers:
            return raw, {k.lower(): response.getheader(k) for k in ("Link", "X-Next-Page", "X-Total", "X-Total-Pages") if response.getheader(k) is not None}
        return raw
    finally:
        conn.close()

def decode_metadata_json(raw):
    """Bounded API metadata decoder; ambiguous or error envelopes cannot pass."""
    if not isinstance(raw, bytes) or not 0 < len(raw) <= 2_000_000:
        raise ValueError("Invalid API response bytes")
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate API metadata key")
            result[key] = value
        return result
    doc = json.loads(raw, object_pairs_hook=unique_pairs)
    if not isinstance(doc, (dict, list)) or (isinstance(doc, dict) and
            any(key in doc for key in ("error", "errors"))):
        raise ValueError("Invalid API response envelope")
    return doc


def provider_search(provider,query,env,*,read=api_read):
    """One bounded page of metadata; results never establish stream rights."""
    if provider not in PROVIDERS or query not in QUERIES:
        raise ValueError("Unapproved provider or query")
    endpoint,param,key,header,prefix=PROVIDERS[provider]
    token=required(env,key)
    if len(token)>4096:
        raise ValueError("Oversized API token")
    raw=read(endpoint+"?"+urlencode({param:query}),{header:prefix+token})
    if not isinstance(raw,bytes) or not 0<len(raw)<=2_000_000:
        raise ValueError("Invalid API response")
    doc=decode_metadata_json(raw)
    if provider=="github":
        if doc.get("incomplete_results") is not False:
            raise ValueError("Incomplete GitHub results")
        rows=doc["items"]
        valid=lambda row: row.get("private") is False and row.get("archived") is False and row.get("disabled") is False
    elif provider=="gitlab":
        rows=doc
        valid=lambda row: row.get("visibility")=="public" and row.get("archived") is False
    elif provider=="codeberg":
        if doc.get("ok") is not True:
            raise ValueError("Incomplete Codeberg response")
        rows=doc["data"]
        valid=lambda row: row.get("private") is False and row.get("archived") is False
    else:
        rows=doc["web"]["results"]
        valid=lambda row: isinstance(row.get("url"),str)
    if not isinstance(rows,list) or len(rows)>100 or any(not isinstance(x,dict) for x in rows):
        raise ValueError("Invalid provider result shape")
    return [row for row in rows if valid(row)]


def vault_s3_roundtrip(env,source,destination,*,factory=None):
    """Explicit foreground backup and isolated restore of the existing authorized vault."""
    import base64
    from pathlib import Path
    from v2.turk_authorized_vault import Vault,_private_bytes,MAX_VAULT_BYTES
    from v2.secure_archive import atomic_write
    _,bucket,prefix=s3_settings(env)
    key=required(env,"V2_AUTHORIZED_VAULT_FERNET_KEY")
    expected=required(env,"V2_AUTHORIZED_VAULT_SHA256")
    if not SHA.fullmatch(expected):
        raise ValueError("Invalid vault digest")
    source,target=Path(source),Path(destination)
    if target.exists() or any(p.is_symlink() for p in (target,*target.parents)):
        raise ValueError("Unsafe isolated vault destination")
    raw=_private_bytes(source)
    if raw is None or hashlib.sha256(raw).hexdigest()!=expected:
        raise ValueError("Vault source mismatch")
    vault=Vault(source,key)
    original=vault._decode(raw)
    client=create_s3_client(env,factory=factory)
    if client.get_bucket_versioning(Bucket=bucket).get("Status")!="Enabled":
        raise ValueError("Versioned vault bucket required")
    object_key=prefix+"/AUTHORIZED_TURKISH_VAULT/"+expected+".enc"
    receipt=client.put_object(Bucket=bucket,Key=object_key,Body=raw,IfNoneMatch="*",ServerSideEncryption="AES256",ChecksumSHA256=base64.b64encode(bytes.fromhex(expected)).decode())
    version=receipt.get("VersionId")
    if not isinstance(version,str) or not version or version=="null":
        raise ValueError("Missing vault version")
    response=client.get_object(Bucket=bucket,Key=object_key,VersionId=version)
    body=response["Body"]
    try:
        length=response.get("ContentLength")
        if response.get("VersionId")!=version or type(length) is not int or not 0<length<=MAX_VAULT_BYTES:
            raise ValueError("Vault version or size mismatch")
        restored=body.read(length+1)
        if restored!=raw or len(restored)!=length or vault._decode(restored)!=original:
            raise ValueError("Vault restore mismatch")
    finally:
        body.close()
    atomic_write(target,restored)
    if _private_bytes(target)!=raw:
        raise ValueError("Vault restore readback mismatch")
    return {"cipher_sha256":expected,"version_id":version,"entries":len(original["entries"]),"isolated_restore_verified":True,"external_acceptance_certified":False}
