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

def _promote_no_replace(parent_fd, source, destination):
    """Linux atomic directory publication without an empty target reservation."""
    import ctypes
    import errno
    import os
    libc=ctypes.CDLL(None,use_errno=True)
    renameat2=getattr(libc,"renameat2",None)
    if renameat2 is None:
        raise OSError(errno.ENOSYS,"Atomic no-replace directory promotion unavailable")
    renameat2.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
    renameat2.restype=ctypes.c_int
    if renameat2(parent_fd,os.fsencode(source),parent_fd,os.fsencode(destination),1)!=0:
        error=ctypes.get_errno()
        raise OSError(error,os.strerror(error),destination)


def _staging_identity(output):
    import hashlib
    import os
    identity=hashlib.sha256(os.fsencode(output.name)).hexdigest()
    return ".owner-proposal-"+identity[:24]+"-", ("MADSC55_ISOLATED_STAGE_V1:"+identity+"\n").encode()


def _remove_owned_staging(parent, prefix, marker):
    """Under the parent lock, clean only positively identified private stage roots."""
    import os
    import shutil
    import stat
    if not shutil.rmtree.avoids_symlink_attacks:
        raise OSError("Safe staging cleanup unavailable")
    for candidate in parent.glob(prefix+"*"):
        try:
            st=candidate.lstat()
            if (not stat.S_ISDIR(st.st_mode) or st.st_uid!=os.getuid()
                    or stat.S_IMODE(st.st_mode)!=0o700):
                continue
            marker_path=candidate/".stage-owner"
            mark=marker_path.lstat()
            if (not stat.S_ISREG(mark.st_mode) or mark.st_uid!=os.getuid()
                    or stat.S_IMODE(mark.st_mode)!=0o600 or mark.st_nlink!=1
                    or _read_regular_bounded(marker_path,1024)!=marker):
                continue
        except (FileNotFoundError,ValueError):
            # A process can die before completing its marker. Never remove
            # an unrecognized directory; it cannot contain staged payload.
            continue
        shutil.rmtree(candidate)


def materialize_isolated_files(output, files, verify, *, max_file=MAX_FILE):
    """Expose only a complete independently read-back directory; restart safely."""
    import fcntl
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
    if not output.parent.is_dir():
        raise ValueError("Existing isolated parent required")
    if not files or any(not isinstance(name,str) or not name or Path(name).is_absolute()
                         or ".." in Path(name).parts or "\\" in name
                         or not isinstance(data,bytes) or len(data)>max_file
                         for name,data in files.items()):
        raise ValueError("Unsafe isolated payload")
    # Kernel releases this advisory lock even after SIGKILL. No lock file
    # or visible empty reservation is needed. All project writers serialize.
    parent_fd=os.open(output.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    staged=None
    installed=False
    owned_inode=None
    try:
        fcntl.flock(parent_fd,fcntl.LOCK_EX)
        prefix, marker=_staging_identity(output)
        _remove_owned_staging(output.parent,prefix,marker)
        if output.exists() or output.is_symlink():
            raise FileExistsError(output)
        staged=Path(tempfile.mkdtemp(prefix=prefix,dir=output.parent))
        atomic_write(staged/".stage-owner",marker)
        payload=staged/"payload"
        payload.mkdir(mode=0o700)
        for name,data in files.items():
            atomic_write(payload/name,data)
        actual={p.relative_to(payload).as_posix():_read_regular_bounded(p,max_file)
                for p in payload.rglob("*") if p.is_file()}
        if actual!=files:
            raise ValueError("Proposal readback mismatch")
        if verify(payload)!=files:
            raise ValueError("Proposal verification mismatch")
        # Atomic no-clobber rename: an existing target, even empty, survives.
        st=payload.stat()
        owned_inode=(st.st_dev,st.st_ino)
        _promote_no_replace(parent_fd,staged.name+"/payload",output.name)
        installed=True
        os.fsync(parent_fd)
    except BaseException:
        if installed and output.is_dir() and not output.is_symlink():
            st=output.stat()
            if (st.st_dev,st.st_ino)==owned_inode:
                shutil.rmtree(output)
        raise
    finally:
        try:
            if staged is not None and staged.exists():
                shutil.rmtree(staged)
        finally:
            os.close(parent_fd)


def reconcile_isolated_files(output, files, verify, *, max_file=MAX_FILE):
    """Acknowledge an already promoted exact package after process loss; never overwrite."""
    import fcntl
    import os
    import stat
    from v2.secure_archive import MAX_INPUT
    output=Path(output)
    if (type(max_file) is not int or not 0<max_file<=MAX_INPUT or not files
            or any(p.is_symlink() for p in (output,*output.parents))
            or output.resolve()==ROOT or ROOT in output.resolve().parents
            or any(not isinstance(n,str) or not n or Path(n).is_absolute()
                   or Path(n).as_posix()!=n or ".." in Path(n).parts or "\\" in n
                   or not isinstance(d,bytes) or len(d)>max_file for n,d in files.items())):
        raise ValueError("Invalid exact recovery input")
    parent_fd=os.open(output.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        fcntl.flock(parent_fd,fcntl.LOCK_EX)
        st=output.lstat()
        if (not stat.S_ISDIR(st.st_mode) or st.st_uid!=os.getuid()
                or stat.S_IMODE(st.st_mode)!=0o700):
            raise ValueError("Recovery target not an owned private directory")
        expected_dirs={p.as_posix() for n in files for p in Path(n).parents if p!=Path(".")}
        seen_dirs=set()
        actual={}
        for path in output.rglob("*"):
            name=path.relative_to(output).as_posix()
            st=path.lstat()
            if stat.S_ISDIR(st.st_mode):
                seen_dirs.add(name)
            elif stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1:
                actual[name]=_read_regular_bounded(path,max_file)
            else:
                raise ValueError("Unsafe recovery target entry")
        if seen_dirs!=expected_dirs or actual!=files or verify(output)!=files:
            raise ValueError("Existing output does not match exact prepared payload")
        # Previous writer may have died after rename but before parent fsync.
        os.fsync(parent_fd)
        prefix,marker=_staging_identity(output)
        _remove_owned_staging(output.parent,prefix,marker)
        os.fsync(parent_fd)
        return {"status":"EXACT_PROMOTED_PAYLOAD_RECONCILED","files":len(files),
                "rewritten":False}
    finally:
        os.close(parent_fd)


def materialize_bundle(output, files, expected_sha, *, expected_parts=None, resume_exact=False):
    validate_bundle(files,expected_sha,expected_parts=expected_parts)
    if type(resume_exact) is not bool:
        raise ValueError("Explicit exact resume flag required")
    verifier=lambda path:load_bundle(path,expected_sha,expected_parts=expected_parts)
    if resume_exact and Path(output).exists():
        return reconcile_isolated_files(output,files,verifier)
    return materialize_isolated_files(output,files,verifier)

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
