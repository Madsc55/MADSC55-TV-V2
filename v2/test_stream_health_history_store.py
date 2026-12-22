import datetime
import io
import unittest
from v2 import stream_health_monitor as p
from v2 import stream_health_runner as r
from v2 import stream_health_history_store as h

KEY=b"x"*32
SOURCE=dict(repository=h.REPO,ref="refs/heads/main",event="schedule",
            head_sha="a"*40,run_id=123,run_attempt=1)
MONDAY="2026-12-21"
def source(date):
    return dict(SOURCE,run_id=datetime.date.fromisoformat(date).toordinal())
def daily(date=MONDAY,group="⚠️ ÇALIŞMAYANLAR (139)",status=p.OK,complete=True):
    raw=('#EXTM3U\n#EXTINF:-1 group-title="'+group+'",TV HD\nhttps://example.com/hidden/token\n').encode()
    reason="decoded_av" if status==p.OK else "http_404"
    return r.run_day(lambda:raw,expected_sha256=p.digest(raw),today=date,
                    blocked=set(),archive_complete=complete,
                    probe=lambda *a,**k:p.outcome(status,reason),eligible=lambda x:True)

class S3Error(Exception):
    def __init__(self,code): self.response={"Error":{"Code":code}}

class FakeS3:
    def __init__(self):
        self.items={}
        self.versioning="Enabled"
        self.lifecycle={}
        self.lock={"ObjectLockEnabled":"Enabled","Rule":{"DefaultRetention":{"Mode":"COMPLIANCE","Years":1}}}
        self.tamper=False
    def get_bucket_versioning(self,**kw): return {"Status":self.versioning}
    def get_object_lock_configuration(self,**kw): return {"ObjectLockConfiguration":self.lock}
    def get_bucket_lifecycle_configuration(self,**kw): return self.lifecycle
    def put_object(self,**kw):
        assert kw["IfNoneMatch"]=="*"
        key=kw["Key"]
        if key in self.items: raise S3Error("PreconditionFailed")
        self.items[key]=kw["Body"]
        return {"VersionId":"v1"}
    def get_object(self,**kw):
        key=kw["Key"]
        if key not in self.items: raise S3Error("NoSuchKey")
        blob=self.items[key]+(b"x" if self.tamper else b"")
        return {"VersionId":"v1","ContentLength":len(blob),"Body":io.BytesIO(blob),
                "ObjectLockMode":"COMPLIANCE","ObjectLockRetainUntilDate":datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=365)}

class DurableHistoryTests(unittest.TestCase):
    def store(self,client=None):
        return h.DailyStore(client or FakeS3(),"health-bucket",KEY)
    def test_create_once_readback_and_no_token(self):
        client=FakeS3(); store=self.store(client)
        receipt=store.append(daily(),SOURCE)
        self.assertTrue(receipt["durable_readback_verified"])
        self.assertNotIn(b"hidden/token",next(iter(client.items.values())))
        self.assertEqual(store.read(MONDAY)[0]["source"],SOURCE)
        with self.assertRaisesRegex(ValueError,"create rejected"):
            store.append(daily(),SOURCE)
        self.assertEqual(len(client.items),1)
    def test_scoped_missing_key_with_403(self):
        class RestrictedS3(FakeS3):
            def get_object(self, **kw):
                if kw["Key"] not in self.items:
                    raise S3Error("AccessDenied")
                return super().get_object(**kw)
            def list_objects_v2(self, **kw):
                self.list_request = kw
                return {"IsTruncated":False,"KeyCount":0}
        client=RestrictedS3()
        store=self.store(client)
        self.assertIsNone(store.read(MONDAY))
        self.assertEqual(client.list_request, {"Bucket":"health-bucket",
                         "Prefix":h.PREFIX+"/"+MONDAY+".json","MaxKeys":1})
        store.append(daily(), SOURCE)
        self.assertEqual(h.durable_progress(store,MONDAY)["consecutive_complete_durable_days"],1)
        self.assertFalse(h.weekly_review(store,MONDAY)["trusted_history"])
    def test_403_is_never_assumed_missing(self):
        class RestrictedS3(FakeS3):
            def get_object(self, **kw):
                raise S3Error("403")
            def list_objects_v2(self, **kw):
                if isinstance(self.result, Exception):
                    raise self.result
                return self.result
        client=RestrictedS3()
        store=self.store(client)
        for result in (S3Error("AccessDenied"), {}, {"IsTruncated":True,"KeyCount":0},
                       {"IsTruncated":False,"KeyCount":1,"Contents":[{"Key":h.PREFIX+"/"+MONDAY+".json"}]},
                       {"IsTruncated":False,"KeyCount":0,"Contents":[{"Key":"unexpected"}]},
                       {"IsTruncated":False,"KeyCount":0,"Contents":None}):
            client.result=result
            with self.assertRaisesRegex(ValueError,"read failed"):
                store.read(MONDAY)
        client.result={"IsTruncated":False,"KeyCount":0}
        with self.assertRaisesRegex(ValueError,"read failed"):
            store.read(MONDAY,version="v1")
    def test_not_main_and_wrong_key_rejected(self):
        with self.assertRaises(ValueError):
            h.seal(daily(),dict(SOURCE,ref="refs/heads/dev"),KEY)
        with self.assertRaises(ValueError):
            h.unseal(h.seal(daily(),SOURCE,KEY),b"y"*32)
    def test_no_expiration_and_lock_required(self):
        for kind in ("version","lock","lifecycle"):
            c=FakeS3()
            if kind=="version": c.versioning="Suspended"
            if kind=="lock": c.lock={}
            if kind=="lifecycle": c.lifecycle={"Rules":[{"Expiration":{"Days":90}}]}
            with self.assertRaises(ValueError):
                self.store(c)
    def test_corrupted_readback_rejected(self):
        c=FakeS3(); store=self.store(c); c.tamper=True
        with self.assertRaises(ValueError):
            store.append(daily(),SOURCE)
    def test_missing_day_and_incomplete_archive_block(self):
        store=self.store()
        for date in ("2026-12-19",MONDAY):
            store.append(daily(date),source(date))
        self.assertFalse(h.weekly_review(store,MONDAY)["trusted_history"])
        store.append(daily("2026-12-20",complete=False),source("2026-12-20"))
        self.assertFalse(h.weekly_review(store,MONDAY)["trusted_history"])
    def test_three_distinct_days_only_restore_report(self):
        store=self.store()
        for date in ("2026-12-19","2026-12-20",MONDAY):
            store.append(daily(date),source(date))
        result=h.weekly_review(store,MONDAY)
        self.assertTrue(result["trusted_history"])
        self.assertEqual(len(result["restore_report"]),1)
        self.assertEqual(result["candidate_count"],0)
        self.assertFalse(result["automatic_move_allowed"])
        self.assertFalse(h.weekly_review(store,"2026-12-20")["weekly_evaluation"])
    def test_changed_occurrence_and_no_alternative(self):
        store=self.store()
        for date in ("2026-12-19","2026-12-20",MONDAY):
            group="HABER (1)" if date!="2026-12-19" else "HABER (2)"
            store.append(daily(date,group,p.DEAD),source(date))
        changed = h.weekly_review(store,MONDAY)
        self.assertEqual(changed["manual_decisions"],[])
        self.assertEqual(changed["evaluation_scope"]["excluded_records"],1)
        self.assertEqual(changed["evaluation_scope"]["url_history_only_records"],1)
        self.assertEqual(changed["evaluation_scope"]["url_only_three_day_dead_records"],1)
        self.assertFalse(changed["automatic_move_allowed"])
        store=self.store()
        for date in ("2026-12-19","2026-12-20",MONDAY):
            store.append(daily(date,"HABER (1)",p.DEAD),source(date))
        result=h.weekly_review(store,MONDAY)
        self.assertEqual(len(result["manual_decisions"]),1)
        self.assertEqual(result["candidate_count"],0)
    def test_legacy_signed_uncertain_receipt_remains_readable(self):
        doc = daily()
        item = next(iter(doc["observations"].values()))
        item["samples"] = [p.outcome(p.UNCERTAIN,"dns")]
        item["day_result"] = p.outcome(p.UNCERTAIN,"inconsistent")
        doc["status_counts"] = {p.UNCERTAIN:1}
        self.assertEqual(h.unseal(h.seal(doc,SOURCE,KEY),KEY)["report"],doc)
        item["day_result"] = p.outcome(p.UNCERTAIN,"timeout")
        with self.assertRaisesRegex(ValueError,"Observation result mismatch"):
            h.validate_report(doc)

    def test_weekly_url_comparison_ignores_record_label_changes(self):
        store = self.store()
        for date, group, state in (("2026-12-19", "HABER (1)", p.OK),
                                   ("2026-12-20", "HABER (1)", p.OK),
                                   (MONDAY, "HABER (2)", p.DEAD)):
            store.append(daily(date, group, state), source(date))
        result = h.weekly_review(store, MONDAY)
        self.assertEqual(result["url_comparison"], {
            "previous_date": "2026-12-20", "current_date": MONDAY, "shared_urls": 1,
            "unchanged_urls": 0, "changed_urls": 1, "new_urls": 0, "missing_urls": 0})
        self.assertEqual(result["candidate_count"], 0)
        self.assertEqual(result["manual_decisions"], [])

    def test_fourteen_days_only_complete_distinct_runs(self):
        store=self.store()
        now=datetime.date.fromisoformat(MONDAY)
        for i in range(14):
            date=(now-datetime.timedelta(days=i)).isoformat()
            store.append(daily(date),source(date))
        progress=h.durable_progress(store,MONDAY)
        self.assertEqual(progress["consecutive_complete_durable_days"],14)
        self.assertTrue(progress["fourteen_days_verified"])
        self.assertFalse(progress["automatic_move_allowed"])
        store=self.store()
        for date in ("2026-12-19","2026-12-20",MONDAY):
            store.append(daily(date),SOURCE) # same run cannot establish three days
        self.assertEqual(h.durable_progress(store,MONDAY)["consecutive_complete_durable_days"],1)
        with self.assertRaisesRegex(ValueError,"Replayed"):
            h.weekly_review(store,MONDAY)
        store=self.store()
        store.append(daily(MONDAY,complete=False),source(MONDAY))
        self.assertEqual(h.durable_progress(store,MONDAY)["consecutive_complete_durable_days"],0)

    def test_malformed_observation_and_extra_fields_rejected(self):
        doc=daily(); doc["urls"]=["https://example.com/secret"]
        with self.assertRaises(ValueError):
            h.seal(doc,SOURCE,KEY)
        doc=daily(status=p.DEAD)
        obs=next(iter(doc["observations"].values()))
        obs["samples"]=obs["samples"][:1]
        with self.assertRaises(ValueError):
            h.seal(doc,SOURCE,KEY)

class ArtifactChainTests(unittest.TestCase):
    def advance(self, day, previous=None, previous_day=None, **kwargs):
        return h.next_chain(daily(day, **kwargs), source(day), KEY,
                   previous_blob=previous,
                   previous_source=source(previous_day) if previous_day else None)

    def test_missing_previous_resets_day_and_can_recover(self):
        first = self.advance("2026-12-18")
        store = h.ArtifactHistory(first, KEY)
        self.assertTrue(store.payload["reset"])
        self.assertEqual(h.durable_progress(store, "2026-12-18")["consecutive_complete_durable_days"], 0)
        second = self.advance("2026-12-19", first, "2026-12-18")
        self.assertEqual(h.durable_progress(h.ArtifactHistory(second, KEY), "2026-12-19")["consecutive_complete_durable_days"], 1)
        missing = self.advance("2026-12-20")
        self.assertEqual(h.durable_progress(h.ArtifactHistory(missing, KEY), "2026-12-20")["consecutive_complete_durable_days"], 0)

    def test_corrupt_tampered_invalid_signature_and_wrong_run_reset(self):
        first = self.advance("2026-12-18")
        second = self.advance("2026-12-19", first, "2026-12-18")
        import json
        forged = json.loads(second)
        forged["payload"]["receipts"][0]["report"]["archive_complete"] = False
        wrong_key = h.seal_chain(h.open_chain(second, KEY), b"y"*32)
        for bad in (b"not json", second[:-1], h.canonical(forged), wrong_key):
            with self.subTest():
                reset = self.advance("2026-12-20", bad, "2026-12-19")
                self.assertTrue(h.open_chain(reset, KEY)["reset"])
                self.assertEqual(h.durable_progress(h.ArtifactHistory(reset, KEY), "2026-12-20")["consecutive_complete_durable_days"], 0)
        self.assertTrue(h.open_chain(self.advance("2026-12-20", second, "2026-12-18"), KEY)["reset"])

    def test_missing_key_and_duplicate_day_never_count(self):
        for key in (b"", b"short", None):
            with self.assertRaises(ValueError):
                h.next_chain(daily(), SOURCE, key)
        first = self.advance("2026-12-18")
        second = self.advance("2026-12-19", first, "2026-12-18")
        repeat = self.advance("2026-12-19", second, "2026-12-19")
        self.assertTrue(h.open_chain(repeat, KEY)["reset"])

    def test_fourteen_days_and_no_raw_names_or_credentials(self):
        start = datetime.date(2026, 12, 7)
        blob = None
        prev = None
        for i in range(15):
            day = (start+datetime.timedelta(days=i)).isoformat()
            blob = self.advance(day, blob, prev, group="HABER (1)", status=p.DEAD)
            prev = day
        store = h.ArtifactHistory(blob, KEY)
        self.assertEqual(h.durable_progress(store, prev)["consecutive_complete_durable_days"], 14)
        for raw in (b"https://", b"hidden/token", b"TV HD", KEY):
            self.assertNotIn(raw, blob)
        self.assertEqual(h.weekly_review(store, prev)["candidate_count"], 0)

    def test_favorites_uncertain_and_incomplete_day_do_not_qualify(self):
        start = "2026-12-18"
        first = self.advance(start)
        for category in ("FAVORİLER (1)", "FAVORİLER 1 (1)", "FAVORİLER 2 (1)"):
            blob, prev = first, start
            for day in ("2026-12-19", "2026-12-20", MONDAY):
                blob = self.advance(day, blob, prev, group=category, status=p.DEAD)
                prev = day
            result = h.weekly_review(h.ArtifactHistory(blob, KEY), MONDAY)
            self.assertEqual(result["candidate_count"], 0)
        blob = self.advance("2026-12-19", first, start, complete=False)
        self.assertEqual(h.durable_progress(h.ArtifactHistory(blob, KEY), "2026-12-19")["consecutive_complete_durable_days"], 0)
        for code in (401, 403, 429):
            self.assertEqual(p.classify_http(code)["status"], p.UNCERTAIN)
        for kind in ("ssl", "timeout", "dns"):
            self.assertEqual(p.classify_exception(kind)["status"], p.UNCERTAIN)

if __name__=="__main__":
    unittest.main()
