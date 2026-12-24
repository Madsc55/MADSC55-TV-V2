import json
import unittest
from v2 import stream_health_monitor as p
from v2 import stream_health_runner as r

def channel(name="TV HD", group="🇹🇷 ULUSAL-HEPSİ (1)", path="private-token/live.m3u8", attrs=""):
    return ('#EXTINF:-1 group-title="'+group+'" '+attrs+','+name+'\nhttps://example.com/'+path+'\n').encode()
def playlist(*rows):
    return b"#EXTM3U\n" + b"".join(rows)
def run(raw, probe, **kw):
    return r.run_day(lambda:raw,expected_sha256=p.digest(raw),today="2026-12-16",
                     blocked=set(),archive_complete=False,probe=probe,
                     eligible=lambda record:True,**kw)

class FakeResponse:
    def __init__(self,status,body=b"",headers=None,closed=True):
        self.status=status
        self.body=body
        self.headers=headers or {}
        self.closed=closed
    def getheader(self,key,default=None):
        return self.headers.get(key,default)
    def read(self,n):
        return self.body[:n]
    def isclosed(self):
        return self.closed

def root(response):
    class Connection:
        def __init__(self,*args): pass
        def request(self,*args,**kwargs): pass
        def getresponse(self): return response
        def close(self): pass
    return r.root_http("https://example.com/private-token/live.m3u8",
        vetted=lambda u:("https","example.com",443,"93.184.216.34","/private-token/live.m3u8"),
        http=Connection,https=Connection)

class ReadonlyRunnerTests(unittest.TestCase):
    def test_existing_media_uses_authenticated_decisions_and_archives(self):
        from unittest.mock import patch
        from urllib.parse import urlsplit
        from v2.step7_existing_health import existing_media_exclusions
        from v2.step7_existing_quality import existing_media_exclusions as quality_exclusions
        from v2.shared_url_identity import url_hashes
        from shared_url_safe_probe import owner_iptv_scope, _check_owner_target, SafeFetchError
        root = "https://example.com/known-current.m3u8"
        rejected = "https://example.com/rejected-segment.ts"
        root_hash = next(iter(url_hashes(root)))
        rejected_hash = next(iter(url_hashes(rejected)))
        archived = {"a" * 64}
        historical = {"b" * 64}
        decisions = {root_hash: "REJECT", rejected_hash: "REJECT"}
        # Both existing read-only routes must use the same sealed decision input.
        with patch("v2.package8_repository_inputs.sealed_runtime_inputs",
                   return_value=({"V2_ARCHIVE_PASSPHRASE": "fixture"}, b"a", b"b", decisions)), patch(
                   "v2.package_a_transaction.authenticated_blocks", return_value=archived), patch(
                   "v2.package7_production_proposal.historical_blocks", return_value=historical):
            blocked = existing_media_exclusions(None, None, {})
            self.assertEqual(quality_exclusions(None, None, {}), blocked)
        self.assertEqual(blocked, archived | historical | set(decisions))
        with owner_iptv_scope(root, blocked, {root}, active_audit=True,
                              diagnostic_current_root=True):
            # Existing exact-root diagnostic exception is unchanged, not a
            # candidate/publication permission or a redirect exception.
            _check_owner_target(root, urlsplit(root))
            with self.assertRaisesRegex(SafeFetchError, "PROTECTED_URL"):
                _check_owner_target(rejected, urlsplit(rejected))

    def test_existing_media_exclusions_fail_closed_when_sealed_inputs_fail(self):
        from unittest.mock import patch
        from v2.step7_existing_health import existing_media_exclusions
        with patch("v2.package8_repository_inputs.sealed_runtime_inputs",
                   side_effect=ValueError("Invalid decision input")), patch(
                   "v2.package7_production_proposal.historical_blocks") as historical:
            with self.assertRaisesRegex(ValueError, "Invalid decision input"):
                existing_media_exclusions(None, None, {})
            historical.assert_not_called()

    def test_root_only_http_codes_and_no_redirect(self):
        for status in (404,410):
            self.assertEqual(root(FakeResponse(status))["status"],p.DEAD)
        for status in (301,401,403,429,500,206):
            self.assertEqual(root(FakeResponse(status))["status"],p.UNCERTAIN)
    def test_complete_manifest_only(self):
        for body in (b"",b"<html>not available</html>",b"#EXTM3U\n"):
            self.assertEqual(root(FakeResponse(200,body,{"Content-Length":str(len(body))}))["status"],p.DEAD)
            self.assertEqual(root(FakeResponse(200,body,{"Content-Length":str(len(body)+4)}))["status"],p.UNCERTAIN)
            self.assertEqual(root(FakeResponse(200,body,closed=False))["status"],p.UNCERTAIN)
        self.assertIsNone(root(FakeResponse(200,b"#EXTM3U\n#EXTINF:4,\na.ts\n")))
    def test_exact_url_dedup_without_record_loss(self):
        raw=playlist(channel(),channel(group="⭐ FAVORİLER (1)"),
                    channel(group="⚠️ ÇALIŞMAYANLAR (139)"),
                    channel(group="YABANCI ARŞİVİ (15872)"),
                    channel(attrs='tvg-country="GB"'))
        calls=[]
        def probe(url,blocked,**kwargs):
            calls.append(url)
            return p.outcome(p.DEAD,"http_404")
        result=run(raw,probe)
        self.assertEqual(len(calls),3)
        self.assertEqual(result["scope_records"],3)
        self.assertEqual(result["unique_urls"],1)
        self.assertEqual(result["candidate_count"],0)
        self.assertEqual(result["status_counts"],{"DEAD":1})
        self.assertNotIn("private-token",r.encode_report(result).decode())
        self.assertNotIn("https://",r.encode_report(result).decode())
    def test_mixed_and_exceptions_uncertain(self):
        raw=playlist(channel())
        seq=iter([p.outcome(p.DEAD,"http_404"),p.outcome(p.DEAD,"http_410"),p.outcome(p.DEAD,"http_404")])
        self.assertEqual(run(raw,lambda *a,**k:next(seq))["status_counts"],{"UNCERTAIN":1})
        def fail(*a,**k):
            raise RuntimeError("https://example.com/secret")
        result=run(raw,fail)
        self.assertEqual(result["status_counts"],{"UNCERTAIN":1})
        self.assertNotIn("secret",json.dumps(result))
    def test_source_digest_before_after(self):
        raw=playlist(channel())
        incoming=iter([raw,raw+b"\n"])
        with self.assertRaisesRegex(ValueError,"changed"):
            r.run_day(lambda:next(incoming),expected_sha256=p.digest(raw),today="2026-12-16",
                      blocked=set(),archive_complete=False,
                      probe=lambda *a,**k:p.outcome(p.OK,"decoded_av"),eligible=lambda x:True)
    def test_no_protected_or_unsafe_probe(self):
        raw=playlist(channel(name="https://example.com/token"),
                     channel(group="ANA ARŞİV"),channel(path="a",attrs='tvg-country="US"'),
                     channel(name="OK"))
        result=run(raw,lambda *a,**k:p.outcome(p.OK,"decoded_av"))
        self.assertEqual(result["scope_records"],1)
        self.assertEqual(result["candidate_count"],0)
        self.assertFalse(result["automatic_move_allowed"])
    def test_duplicate_records_preserved_and_alternatives_not_inferred(self):
        raw=playlist(channel(),channel(),channel(path="other/live.m3u8"))
        result=run(raw,lambda *a,**k:p.outcome(p.OK,"decoded_av"))
        self.assertEqual(result["scope_records"],3)
        self.assertEqual(result["unique_urls"],2)
        self.assertTrue(all(x["alternative_verified"] is False for x in result["records"]))
        self.assertEqual([x["category_position"] for x in result["records"]],[1,2,3])
    def test_program_fragment_is_deferred_not_stripped(self):
        raw=playlist(channel(path="a.m3u8#program=2"),channel(name="TV 24/7"))
        result=run(raw,lambda *a,**k:p.outcome(p.OK,"decoded_av"))
        self.assertEqual(result["scope_records"],1)
        self.assertEqual(result["skipped"]["UNSUPPORTED_URL_FRAGMENT"],1)
        self.assertEqual(result["records"][0]["channel"],"TV 24/7")

    def test_missing_exclusion_inputs_stop_before_probe(self):
        raw=playlist(channel())
        with self.assertRaisesRegex(ValueError,"exclusion"):
            r.run_day(lambda:raw,expected_sha256=p.digest(raw),today="2026-12-16",
                      blocked=None,archive_complete=False,
                      probe=lambda *a,**k:self.fail("network"),eligible=lambda x:True)

if __name__=="__main__":
    unittest.main()
