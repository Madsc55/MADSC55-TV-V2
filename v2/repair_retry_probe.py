"""Explicit existing-TV retry only; retain public-IP, redirect and DRM guards."""
from functools import partial
from shared_url_safe_probe import owner_iptv_scope, bounded_get
from v2.full_playlist_av_decode import decode_url

def retry_probe(url, blocked):
    with owner_iptv_scope(url,blocked,{url},active_audit=True):
        return decode_url(url,follow_manifest_redirect=True,fetch_timeout=12,
                          process_timeout=18,fetcher=partial(bounded_get,retry_profile=True))
