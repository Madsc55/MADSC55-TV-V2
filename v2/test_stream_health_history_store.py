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
        self.assertEqual(h.weekly_review(store,MONDAY)["manual_decisions"],[])
        store=self.store()
        for date in ("2026-12-19","2026-12-20",MONDAY):
            store.append(daily(date,"HABER (1)",p.DEAD),source(date))
        result=h.weekly_review(store,MONDAY)
        self.assertEqual(len(result["manual_decisions"]),1)
        self.assertEqual(result["candidate_count"],0)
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
if __name__=="__main__":
    unittest.main()
