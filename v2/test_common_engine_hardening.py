import unittest
import http.client
from urllib.error import HTTPError,URLError
from v2.package3_common_engine import failure,unique_checkpoint_keys

class CommonEngineHardeningTests(unittest.TestCase):
    def test_partial_response_retries(self):
        for exc in (http.client.IncompleteRead(b"partial"),URLError(http.client.IncompleteRead(b"partial"))):
            self.assertEqual(failure(exc,100),("INCOMPLETE_RESPONSE",0,True))

    def test_transport_status(self):
        for code,retry in ((403,False),(404,False),(503,True)):
            self.assertEqual(failure(HTTPError("https://example.org",code,"failed",{},None),100),("HTTP_"+str(code),0,retry))
        reason,until,retry=failure(HTTPError("https://example.org",429,"limited",{"Retry-After":"60"},None),100)
        self.assertEqual((reason,until,retry),("RATE_LIMITED",160,False))

    def test_duplicate_checkpoint_keys_rejected(self):
        with self.assertRaises(ValueError):
            unique_checkpoint_keys([("rows",{}),("rows",{})])
        self.assertEqual(unique_checkpoint_keys([("rows",{})]),{"rows":{}})
