import tempfile
import unittest
from pathlib import Path
from turkic_auto_pipeline import archive_records, discovery_allowed, eligible_new_channel, require_owner

class PolicyTests(unittest.TestCase):
    def test_owner_archive_and_discovery(self):
        with self.assertRaises(ValueError):
            require_owner({"request":"move"})
        require_owner({"authority":"OWNER_DIRECT_COMMAND","request":"taşı"})
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"archive.enc"
            row={"name":"Test","url":"https://example.invalid/a","tvg-id":"x","tvg-logo":"","status":"broken"}
            blocked=archive_records(p,[row],b"x"*32)
            self.assertNotIn(row["url"].encode(),p.read_bytes())
            self.assertEqual(blocked,archive_records(p,[],b"x"*32))
            self.assertFalse(discovery_allowed(dict(row,origin="TR"),blocked))
            self.assertFalse(discovery_allowed({"url":"https://example.invalid/b","origin":"US"},blocked))
            c={"url":"https://example.invalid/c","language":"tr","rounds":[{"evidence":[{"full_sample":True,"video":True,"audio":True}]} for _ in range(3)]}
            from hashlib import sha256
            c.update(url_sha256=sha256(c["url"].encode()).hexdigest(),encryption_url_sha256=sha256(c["url"].encode()).hexdigest(),encryption_status="CLEAR",encryption_evidence_verified=True)
            self.assertTrue(eligible_new_channel(c,blocked,set()))
            self.assertFalse(eligible_new_channel(c,blocked,{c["url"]}))

if __name__=="__main__":
    unittest.main()
