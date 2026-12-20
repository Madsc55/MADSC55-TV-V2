import unittest
from v2.block3_turkic_admission import allowed,admit,quality_order
from v2.playlist_parts_manager import checksum

def candidate(url="https://example.invalid/new"):
    return dict(url=url,url_sha256=checksum(url.encode()),provider="official_tv",encryption_status="CLEAR",encryption_evidence_verified=True,encryption_url_sha256=checksum(url.encode()),origin="TR",origin_review_verified=True,identity_evidence_verified=True,name="New",classification="AV_60S_VERIFIED",rounds=[dict(started=i*200,finished=i*200+60,healthy_60s=True,evidence=[dict(full_sample=True,video=True,audio=True)]) for i in range(3)])

class TurkicAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n#EXTINF:-1 group-title="YEDEKLER (1)",Two\nhttps://example.invalid/b\n'
    def test_append_and_exclusion(self):
        row=candidate()
        result,_,m,report=admit(self.raw,[row,row],set(),checksum(self.raw))
        self.assertEqual(report,dict(added=1,deleted=0))
        self.assertEqual(m["total_records"],3)
        self.assertTrue(result.endswith(b"https://example.invalid/new\n"))
        self.assertEqual(admit(self.raw,[row],{row["url_sha256"]},checksum(self.raw))[0],self.raw)
    def test_independent_backup_alias_blocks_final_admission(self):
        backup=b"#EXTM3U\n#EXTINF:-1,Backup\nhttps://example.invalid/new\n"
        rows=[candidate("https://EXAMPLE.invalid:443/new"),candidate("https://example.invalid/new?program=2")]
        result,_,_,report=admit(self.raw,rows,set(),checksum(self.raw),backup_raw=backup)
        self.assertEqual(report["added"],1)
        self.assertIn(b"new?program=2",result)
    def test_scope_and_av(self):
        row=candidate()
        self.assertFalse(allowed(dict(row,origin="US"),set()))
        self.assertFalse(allowed(dict(row,origin_review_verified=False),set()))
        self.assertEqual(admit(self.raw,[dict(row,rounds=row["rounds"][:2])],set(),checksum(self.raw))[0],self.raw)
        with self.assertRaises(ValueError): admit(self.raw,[row],None,checksum(self.raw))
    def test_exclusion_metadata_and_url_syntax_are_checked_on_both_paths(self):
        from v2.turkic_auto_pipeline import discovery_allowed
        for changes in (
            {"name": "TRT Radyo"}, {"media_type": "audio"}, {"categories": 7},
            {"drm_protected": True}, {"name": "Şifreli TV"},
            {"language": "en", "speech_review_verified": True},
            {"url": "https://example.invalid:99999/live"},
            {"url": r"https://example.invalid\@other.invalid/live"},
            {"url": "https://example.invalid/live stream"},
        ):
            with self.subTest(changes=changes):
                row = dict(candidate(), **changes)
                self.assertFalse(allowed(row, set()))
                self.assertFalse(discovery_allowed(row, set()))
                self.assertEqual(admit(self.raw, [row], set(), checksum(self.raw))[0], self.raw)
        row = dict(candidate(), encryption_status=[])
        self.assertEqual(admit(self.raw, [row], set(), checksum(self.raw))[0], self.raw)
        self.assertTrue(allowed(candidate("https://example.invalid:8443/live"), set()))
        self.assertTrue(allowed(dict(candidate(), origin="DE", language="tr",
                                     speech_review_verified=True), set()))

    def test_conflicting_url_claims_cannot_borrow_verified_evidence(self):
        row = candidate()
        alias = candidate("https://EXAMPLE.invalid:443/new")
        other = candidate("https://example.invalid/independent")
        for conflict in (dict(alias, name="Different TV"), dict(alias, drm=True),
                         dict(alias, origin="US"), dict(alias, program_number=7),
                         dict(alias, tvg_id="other")):
            original = dict(row, tvg_id="primary")
            for claims in ([original, conflict, other], [conflict, original, other]):
                result, _, _, report = admit(self.raw, claims, set(), checksum(self.raw))
                self.assertEqual(report["added"], 1)
                self.assertNotIn(b"/new", result)
                self.assertIn(b"/independent", result)
        self.assertEqual(admit(self.raw,[row,alias],set(),checksum(self.raw))[3]["added"],1)

    def test_quality_mixed_rejected(self):
        with self.assertRaises(ValueError): quality_order([candidate()],set())
