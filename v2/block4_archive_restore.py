"""Independent authenticated backup and restore checks for the three archive types."""
import json
from hashlib import sha256
from v2.secure_archive import encrypt,decrypt
from v2.dedup_archive import SCHEMA

SCHEMAS={"DELETED_BROKEN_ARCHIVE":("schema",1,"entries"),
         "DEDUP_ARCHIVE":("schema",SCHEMA,"entries"),
         "HIDDEN_CATEGORY_ARCHIVE":("schema",1,"categories")}

def verify_bundle(blobs,keys,backup_key):
    if set(blobs)!=set(SCHEMAS) or set(keys)!=set(SCHEMAS) or not backup_key:
        raise ValueError("Incomplete archive bundle")
    if any(not keys[n] for n in SCHEMAS):
        raise ValueError("Missing archive key")
    payloads={}
    for name,(field,expected,collection) in SCHEMAS.items():
        plain=decrypt(blobs[name],keys[name])
        doc=json.loads(plain)
        if doc.get(field)!=expected or not isinstance(doc.get(collection),dict):
            raise ValueError("Wrong archive schema")
        payloads[name]=plain
    import base64
    package=json.dumps({n:{"cipher":base64.b64encode(blobs[n]).decode(),"sha256":sha256(blobs[n]).hexdigest()} for n in SCHEMAS},sort_keys=True).encode()
    encrypted=encrypt(package,backup_key)
    restored=restore_bundle(encrypted,keys,backup_key)
    if restored!=blobs:
        raise ValueError("Restore mismatch")
    return encrypted,{n:sha256(payloads[n]).hexdigest() for n in SCHEMAS}

def restore_bundle(encrypted,keys,backup_key):
    import base64
    doc=json.loads(decrypt(encrypted,backup_key))
    if set(doc)!=set(SCHEMAS) or set(keys)!=set(SCHEMAS):
        raise ValueError("Incomplete archive bundle")
    result={}
    for name,(field,expected,collection) in SCHEMAS.items():
        row=doc[name]
        blob=base64.b64decode(row["cipher"],validate=True)
        if sha256(blob).hexdigest()!=row["sha256"]:
            raise ValueError("Archive checksum mismatch")
        plain=json.loads(decrypt(blob,keys[name]))
        if plain.get(field)!=expected or not isinstance(plain.get(collection),dict):
            raise ValueError("Archive schema mismatch")
        result[name]=blob
    return result
