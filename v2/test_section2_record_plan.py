import unittest
from v2.section2_record_plan import require_enabled, record_key, resolution, backup_id, plan

class Section2RecordTests(unittest.TestCase):
    def test_locked(self):
        for state, complete, order in [({}, True, "START_SECTION_2"),
            ({"permanent_memory_constitution":{"section2_enabled":True}},False,"START_SECTION_2"),
            ({"permanent_memory_constitution":{"section2_enabled":True}},True,"")]:
            with self.assertRaises(PermissionError):
                require_enabled(state,complete,order)
    def test_shared_url_independent(self):
        rows=[dict(position=i,record_sha256=record_key(i,b"same url")[1],
                   scope_verified=True,channel_id="A" if i<3 else "B",
                   observed_channel_id="A" if i<3 else "B",identity_evidence_verified=True,
                   healthy_rounds=3,decoded_video=True,decoded_audio=True,
                   width=1920,height=1080,video_bitrate=1000000,startup_seconds=i)
              for i in (1,2,3)]
        rows[1].update(red_eligible=True,healthy_rounds=0)
        self.assertEqual([x["action"] for x in plan(rows)],
                         ["PROPOSE_PRIMARY","REVIEW_ARCHIVE_SINGLE_RECORD","PROPOSE_PRIMARY"])
    def test_quality_and_ids(self):
        self.assertEqual(resolution(3840,2160),"4K UHD")
        self.assertIsNone(resolution(640,360))
        self.assertEqual(resolution(720,480),"480P SD")
        self.assertIsNone(resolution(480,720))
        occupied=set()
        self.assertNotEqual(backup_id(b"same",1,occupied),backup_id(b"same",2,occupied))
        self.assertEqual(len(occupied),2)
    def test_scope_and_uncertainty(self):
        row=dict(position=1,record_sha256="a"*64,scope_verified=False,red_eligible=True,healthy_rounds=0)
        self.assertEqual(plan([row]),[])
        row.update(scope_verified=True,red_eligible=False,decoded_video=True,decoded_audio=False)
        self.assertEqual(plan([row])[0]["action"],"MARK_VIDEO_ONLY")

if __name__=="__main__":
    unittest.main()
