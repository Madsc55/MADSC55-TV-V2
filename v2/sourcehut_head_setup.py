"""Fixed read-only SourceHut Git advertisement check; never clone or fetch objects."""
import hashlib
import re
from http.client import HTTPException
from urllib.error import HTTPError
from v2.shared_url_safe_probe import SafeFetchError
from v2.source_provider_setup import read_fixture
from v2.source_setup_failure import setup_failure_reason

ENDPOINT="https://git.sr.ht/~sircmpwn/scdoc/info/refs?service=git-upload-pack"
LIMIT=192_000
MIME="application/x-git-upload-pack-advertisement"


def advertised_head(data):
    """Consume bounded smart-HTTP pkt-lines, requiring one nonzero HEAD and final flush."""
    if not isinstance(data,bytes) or not 0<len(data)<=LIMIT:
        raise ValueError("Invalid Git advertisement size")
    frames=[]
    pos=0
    while pos<len(data):
        header=data[pos:pos+4]
        if not re.fullmatch(rb"[0-9a-fA-F]{4}",header):
            raise ValueError("Malformed packet length")
        length=int(header,16)
        if length==0:
            frames.append(None)
            pos+=4
            continue
        if length<5 or pos+length>len(data):
            raise ValueError("Truncated or unsupported packet")
        frames.append(data[pos+4:pos+length])
        pos+=length
    if (len(frames)<4 or frames[0]!=b"# service=git-upload-pack\n"
            or frames[1] is not None or frames[-1] is not None
            or any(frame is None for frame in frames[2:-1])):
        raise ValueError("Invalid Git advertisement framing")
    heads=[]
    for frame in frames[2:-1]:
        entry=frame.rstrip(b"\n").split(b"\0",1)[0]
        match=re.fullmatch(rb"([0-9a-f]{40}) ([^\x00-\x20\x7f]+)",entry)
        if not match:
            raise ValueError("Malformed advertised ref")
        revision, ref=match.groups()
        if ref==b"HEAD":
            heads.append(revision)
    if len(heads)!=1 or heads[0]==b"0"*40:
        raise ValueError("Unverified HEAD identity")
    return heads[0].decode("ascii")


def check_sourcehut_head(reader=read_fixture):
    row=dict(provider="sourcehut-scdoc",endpoint=ENDPOINT,
             scope="GIT_HEAD_ADVERTISEMENT_ONLY",full_provider_acceptance=False)
    try:
        kind, data=reader(ENDPOINT,max_bytes=LIMIT)
        if kind!=MIME:
            return dict(row,status="UNEXPECTED_RESPONSE")
        revision=advertised_head(data)
        return dict(row,status="GIT_HEAD_ADVERTISED",revision=revision,sha256=hashlib.sha256(data).hexdigest())
    except HTTPError as error:
        error.close()
        return dict(row,status="HTTP_BLOCKED",http_status=error.code)
    except (OSError,ValueError,TypeError,HTTPException,SafeFetchError) as error:
        return dict(row,status="READ_OR_DECODE_ERROR",reason=setup_failure_reason(error))
