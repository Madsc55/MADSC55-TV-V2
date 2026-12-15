import unittest

from v2.paket3_stream_triage import classify, triage, rank_reviewed_alternatives
from v2.playlist_parts_manager import checksum

def sample(status, video=False, audio=False):
    return dict(status=status, video=video, audio=audio)

def row(group, name):
    return f'#EXTINF:-1 group-title="{group}",{name}\nhttps://example.invalid/{name}\n'.encode()

class StreamTriageTests(unittest.TestCase):
    def test_priority_classes(self):
        av = sample("VIDEO_AND_AUDIO_DECODED", True, True)
        fail = sample("CONNECTION_REFUSED")
        self.assertEqual(classify("INTERMITTENT", [av, fail]), "REVERIFY_AV")
        self.assertEqual(classify("NOT_WORKING_IN_SAMPLES", [sample("VIDEO_ONLY_DECODED", True)]*2), "REVERIFY_AV")
        self.assertEqual(classify("GEO_BLOCKED_KEEP", [sample("HTTP_403"), fail]), "ACCESS_PROTECTED")
        for code in ("CONNECTION_REFUSED", "HTTP_503", "DNS_ERROR"):
            self.assertEqual(classify("TRANSPORT_OR_POLICY_UNVERIFIED", [sample(code)]*2), "RETRY_TRANSPORT")
        self.assertEqual(classify("WORKING_SAMPLE", [av, av]), "WORKING_KEEP")

    def test_revision_and_quarantine(self):
        a = row("HABER", "One")
        q = row("⚠️ ÇALIŞMAYANLAR (1)", "Two")
        raw = b"#EXTM3U\n" + a + q
        report = dict(playlist_sha256=checksum(raw), playlist_modified=False,
                      selected_records=1, results=[dict(attempts=[sample("HTTP_403")]*2,
                      records=[dict(position=1, record_sha256=checksum(a),
                      original_category="HABER", status="GEO_BLOCKED_KEEP")])])
        result = triage(raw, report, checksum(raw))
        self.assertEqual(result["counts"], {"ACCESS_PROTECTED":1, "QUARANTINE_RESTORE_REVIEW":1})
        self.assertFalse(result["automatic_restore_allowed"])
        with self.assertRaises(ValueError):
            triage(raw, report, "0"*64)

    def test_rank_keeps_backups_and_rejects_unverified_identity(self):
        def candidate(key, height, verified=True):
            attempts = []
            for n in ("a", "b"):
                a = sample("VIDEO_AND_AUDIO_DECODED", True, True)
                a["media_observation"] = {"sample":{"sample_sha256":n*64,
                    "measurements":{"height":height,"width":height*16//9,"fps":25,"bitrate":1000}}}
                attempts.append(a)
            return dict(record_sha256=key*64, channel_identity="reviewed",
                        publisher_identity_verified=verified, status="WORKING_SAMPLE", attempts=attempts)
        feeds = [candidate("1",720), candidate("2",1080), candidate("3",2160,False)]
        result = rank_reviewed_alternatives(feeds, "reviewed")
        self.assertEqual(result["preferred_record_sha256"], "2"*64)
        self.assertEqual(result["ranked_working"], ["2"*64,"1"*64])
        self.assertEqual(len(result["retained_record_sha256"]), 3)
        self.assertEqual(result, rank_reviewed_alternatives(list(reversed(feeds)), "reviewed"))
        self.assertFalse(result["automatic_removal_allowed"])

if __name__ == "__main__":
    unittest.main()
