import unittest
import json
from unittest.mock import Mock,patch
from v2.block3_publish_transaction import publish,finish
from v2.playlist_parts_manager import checksum
from v2.dedup_archive import SCHEMA
from v2.secure_archive import encrypt

class PublicationTransactionTests(unittest.TestCase):
    def test_exact_head_and_two_gates(self):
        c=Mock()
        c.get_pr.return_value=dict(number=1,base="main",head_sha="abc",state="open",draft=False,mergeable=True)
        c.get_runs.return_value=[dict(name=n,head_sha="abc",status="completed",conclusion="success") for n in ("Offline CI","V2 Main Production Security Gate")]
        c.merge.return_value=dict(merged=True,sha="merged")
        self.assertEqual(finish(c,1,"abc")["status"],"MERGED")
        c.merge.assert_called_once_with(1,"abc")
        c.merge.reset_mock()
        c.get_runs.return_value[1]["conclusion"]="failure"
        self.assertEqual(finish(c,1,"abc")["status"],"WAITING_FOR_GATES")
        c.merge.assert_not_called()
    def test_no_change_never_opens_pr(self):
        c=Mock()
        secret = "local-regression-archives-only"
        deleted, dedup = (encrypt(json.dumps({"schema": schema, "entries": {}}).encode(), secret)
                          for schema in (1, SCHEMA))
        with patch("v2.block3_publish_transaction.prepare_publication",return_value={"added":0}):
            raw=b"#EXTM3U\n#EXTINF:-1,Main\nhttps://example.invalid/main\n"
            self.assertEqual(publish(raw, [], checksum(raw), None, c,
                                     deleted=deleted, dedup=dedup, secret=secret, backup_raw=b'#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/backup\n')["status"], "NO_CHANGE")
        c.open_proposal.assert_not_called()


    def test_malformed_main_stops_before_proposal(self):
        c=Mock()
        secret="local-regression-archives-only"
        deleted,dedup=(encrypt(json.dumps({"schema":schema,"entries":{}}).encode(),secret) for schema in (1,SCHEMA))
        with patch("v2.block3_publish_transaction.prepare_publication") as prepare:
            with self.assertRaises(ValueError):
                publish(b"x",[],checksum(b"x"),None,c,deleted=deleted,dedup=dedup,secret=secret,backup_raw=b"#EXTM3U\n#EXTINF:-1,Backup\nhttps://example.invalid/backup\n")
            prepare.assert_not_called()
        c.open_proposal.assert_not_called()

    def test_missing_archive_stops_before_proposal_or_connector(self):
        c = Mock()
        with patch("v2.block3_publish_transaction.prepare_publication") as prepare:
            with self.assertRaises(ValueError):
                publish(b"x", [{}], checksum(b"x"), None, c, deleted=None,
                        dedup=b"not an archive", secret="test-key")
        prepare.assert_not_called()
        c.open_proposal.assert_not_called()
