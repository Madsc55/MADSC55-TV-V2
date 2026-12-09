"""Explicit repair review of clear media only, with existing pinned network guards."""
import re
from urllib.parse import urljoin,urlsplit
from v2.safe_dash_review import review_dash, validate_fragment, decode_track, MAX_FRAGMENT
from v2.clear_stream_policy import manifest_status
from v2.shared_url_identity import url_hashes

def hls_fragments(data, root, blocked):
    if blocked is None or manifest_status(data)!="CLEAR" or len(data)>256000:
        raise ValueError("Clear media manifest required")
    text=data.decode("utf-8-sig")
    if any(x in text for x in ("#EXT-X-BYTERANGE", "#EXT-X-DISCONTINUITY", "#EXT-X-MEDIA:", "#EXT-X-STREAM-INF:")):
        raise ValueError("Unsupported HLS layout")
    maps=re.findall(r'^#EXT-X-MAP:URI="([^"]+)"\s*$',text,re.M)
    refs=[x.strip() for x in text.splitlines() if x.strip() and not x.startswith("#")]
    if len(maps)!=1 or not refs:
        raise ValueError("Unambiguous fMP4 map required")
    def checked(ref):
        u=urljoin(root,ref)
        a,b=urlsplit(root),urlsplit(u)
        if (a.scheme!="https" or b.scheme!="https" or a.hostname!=b.hostname
                or a.port not in (None,443) or b.port not in (None,443)
                or b.username is not None or b.password is not None or b.fragment
                or url_hashes(u)&blocked):
            raise ValueError("Unapproved media reference")
        return u
    return [checked(maps[0]),checked(refs[-1])]

def review_fmp4(data,root,blocked,*,read,runner=None):
    refs=hls_fragments(data,root,blocked)
    chunks=[validate_fragment(read(ref,MAX_FRAGMENT),i==0) for i,ref in enumerate(refs)]
    kwargs={} if runner is None else {"runner":runner}
    tracks={kind:decode_track(b"".join(chunks),kind,seconds=3,**kwargs) for kind in ("video","audio")}
    return {"tracks":tracks,"identity_verified":False,"publication_authorized":False}

def review_clear_dash(root,blocked,*,read,runner=None):
    kwargs={} if runner is None else {"runner":runner}
    return review_dash(root,blocked,read=read,seconds=3,**kwargs)
