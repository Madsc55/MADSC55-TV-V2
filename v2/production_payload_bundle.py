"""Shared isolated production proposal validation; never writes canonical files."""
import json
from pathlib import Path
from v2.owner_physical_pr import PLAYLIST, PARTS, AUTH, PART, verify_payloads, encode
from v2.playlist_parts_manager import ROOT, checksum, split_records
from v2.channel_command_engine import parts_for
from v2.secure_archive import atomic_write, _read_regular_bounded

MAX_FILE = 64 * 1024 * 1024

def build_payloads(raw, result, authorization, *, expected_parts=None):
    if not isinstance(raw, bytes) or not isinstance(result, bytes) or raw == result:
        raise ValueError("Nonempty physical change required")
    if len(raw)>MAX_FILE or len(result)>MAX_FILE:
        raise ValueError("Playlist too large")
    if split_records(raw)[0] != split_records(result)[0]:
        raise ValueError("Playlist header changed")
    if not isinstance(authorization, dict) or set(authorization) != {"operation","request","channels","base_sha256","result_sha256"}:
        raise ValueError("Invalid authorization manifest")
    if (authorization["operation"] not in {"add","metadata","move","rename","reorder","remove","copy","category"}
            or not isinstance(authorization["request"],str) or len(authorization["request"].strip())<12
            or not isinstance(authorization["channels"],list) or not 1<=len(authorization["channels"])<=2500
            or any(not isinstance(n,str) or not n.strip() for n in authorization["channels"])):
        raise ValueError("Invalid authorization scope")
    parts, manifest = parts_for(result, checksum(raw))
    files = {PLAYLIST:result, AUTH:encode(authorization), PARTS+"manifest.json":encode(manifest)}
    files.update({PARTS+k:v for k,v in parts.items()})
    validate_bundle(files, checksum(raw), expected_parts=expected_parts)
    return files

def validate_bundle(files, expected_sha, *, expected_parts=None):
    fixed = {PLAYLIST, AUTH, PARTS+"manifest.json"}
    if not fixed <= set(files) or any(p not in fixed and not PART.fullmatch(p) for p in files):
        raise ValueError("Unexpected publication payload")
    if any(not isinstance(v,bytes) or len(v)>MAX_FILE for v in files.values()):
        raise ValueError("Invalid payload bytes")
    count = sum(bool(PART.fullmatch(p)) for p in files)
    if expected_parts is not None and count != expected_parts:
        raise ValueError("Unexpected part count")
    manifest = json.loads(files[PARTS+"manifest.json"])
    if manifest.get("version") != 1 or not count:
        raise ValueError("Invalid parts manifest version")
    auth=json.loads(files[AUTH])
    if not isinstance(auth,dict) or set(auth)!={"operation","request","channels","base_sha256","result_sha256"} or auth["operation"] not in {"add","metadata","move","rename","reorder","remove","copy","category"} or not isinstance(auth["request"],str) or len(auth["request"].strip())<12 or not isinstance(auth["channels"],list) or not 1<=len(auth["channels"])<=2500 or any(not isinstance(n,str) or not n.strip() for n in auth["channels"]):
        raise ValueError("Invalid bundle authorization")
    if auth["base_sha256"]==auth["result_sha256"]:
        raise ValueError("No-change bundle")
    return verify_payloads(files,expected_sha)

def materialize_isolated_files(output, files, verify, *, max_file=MAX_FILE):
    """Expose a directory only after complete byte readback; never clobber."""
    import os
    import shutil
    import tempfile
    from v2.secure_archive import MAX_INPUT
    if type(max_file) is not int or not 0 < max_file <= MAX_INPUT:
        raise ValueError("Invalid isolated file size limit")
    output=Path(output)
    if any(p.is_symlink() for p in (output,*output.parents)):
        raise ValueError("Unsafe output path")
    if output.resolve()==ROOT or ROOT in output.resolve().parents:
        raise ValueError("Isolated output outside checkout required")
    if output.exists():
        raise FileExistsError(output)
    if not output.parent.is_dir():
        raise ValueError("Existing isolated parent required")
    if not files or any(not isinstance(name,str) or not name or Path(name).is_absolute()
                         or ".." in Path(name).parts or "\\" in name
                         or not isinstance(data,bytes) or len(data)>max_file
                         for name,data in files.items()):
        raise ValueError("Unsafe isolated payload")
    staged=Path(tempfile.mkdtemp(prefix=".owner-proposal-",dir=output.parent))
    reserved=False
    installed=False
    try:
        for name,data in files.items():
            atomic_write(staged/name,data)
        actual={p.relative_to(staged).as_posix():_read_regular_bounded(p,max_file)
                for p in staged.rglob("*") if p.is_file()}
        if actual!=files:
            raise ValueError("Proposal readback mismatch")
        if verify(staged)!=files:
            raise ValueError("Proposal verification mismatch")
        # No-clobber reservation occurs only after the staging tree is complete.
        output.mkdir(mode=0o700,parents=False,exist_ok=False)
        reserved=True
        os.replace(staged,output)
        installed=True
        fd=os.open(output.parent,os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except BaseException:
        if installed:
            shutil.rmtree(output)
        elif reserved:
            output.rmdir()
        raise
    finally:
        if staged.exists():
            shutil.rmtree(staged)


def materialize_bundle(output, files, expected_sha, *, expected_parts=None):
    validate_bundle(files,expected_sha,expected_parts=expected_parts)
    materialize_isolated_files(output,files,
        lambda path:load_bundle(path,expected_sha,expected_parts=expected_parts))

def load_bundle(output, expected_sha, *, expected_parts=None):
    output=Path(output)
    if not output.is_dir() or any(p.is_symlink() for p in (output,*output.parents)):
        raise ValueError("Invalid proposal directory")
    files={}
    for path in output.rglob("*"):
        if path.is_symlink():
            raise ValueError("Symlink in proposal")
        if path.is_dir():
            continue
        name=path.relative_to(output).as_posix()
        if name not in {PLAYLIST,AUTH,PARTS+"manifest.json"} and not PART.fullmatch(name):
            raise ValueError("Unexpected proposal path")
        files[name]=_read_regular_bounded(path,MAX_FILE)
    validate_bundle(files,expected_sha,expected_parts=expected_parts)
    return files
