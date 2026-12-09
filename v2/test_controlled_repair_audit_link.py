import json
import unittest
from v2.controlled_repair_audit_link import load_audits,validate_operations
from v2.playlist_parts_manager import checksum

class AuditLinkTests(unittest.TestCase):
    def test_pinned_input(self):
        record=b'#EXTINF:-1 group-title="HABER",TEST TV\nhttps://example.invalid/a\n'
        raw=b"#EXTM3U\n"+record
        row=dict(position=1,record_sha256=checksum(record),sample_status="WORKING_SAMPLE",checks={"logo":"MISSING_LOGO_REVIEW"})
        base=dict(playlist_sha256=checksum(raw),records=[row],same_category_exact_duplicates=[],working_backup_matches=[])
        base.update(dict.fromkeys(("playlist_modified","archives_modified","publication_authorized","discovery_enabled","scheduler_enabled"),False))
        prior=json.dumps(base).encode()
        current=json.dumps(dict(base,prior_run_id=48378711733)).encode()
        audit=load_audits(raw,prior,current,digests=(checksum(prior),checksum(current)))
        validate_operations({"operations":[dict(position=1,record_sha256=checksum(record),operation="logo")]},audit)
        with self.assertRaises(ValueError):
            validate_operations({"operations":[dict(position=1,record_sha256=checksum(record),operation="replace",backup_position=2)]},audit)
        with self.assertRaises(ValueError):
            load_audits(raw,prior,current+b" ",digests=(checksum(prior),checksum(current)))
        with self.assertRaises(ValueError):
            load_audits(raw+b" ",prior,current,digests=(checksum(prior),checksum(current)))
