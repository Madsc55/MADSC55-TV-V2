import unittest
from unittest.mock import Mock
from v2.sourcehut_head_setup import ENDPOINT, MIME, advertised_head, check_sourcehut_head
from v2.source_setup_contracts import setup_item

def pkt(body):
    return ("%04x"%(len(body)+4)).encode()+body

class SourceHutHeadTests(unittest.TestCase):
    def test_exact_fixed_advertisement_and_no_other_request(self):
        revision=b"a"*40
        data=pkt(b"# service=git-upload-pack\n")+b"0000"+pkt(revision+b" HEAD\0symref=HEAD:refs/heads/main\n")+pkt(revision+b" refs/heads/main\n")+b"0000"
        read=Mock(return_value=(MIME,data))
        row=check_sourcehut_head(read)
        self.assertEqual(row["revision"],revision.decode())
        self.assertEqual(row["status"],"GIT_HEAD_ADVERTISED")
        self.assertFalse(row["full_provider_acceptance"])
        read.assert_called_once()
        self.assertEqual(read.call_args.args[0],ENDPOINT)
        for bad in (data[:-1],data[:-4],data[:-4]+pkt(revision+b" HEAD\n")+b"0000",
                    pkt(b"# service=git-upload-pack\n")+b"0000"+pkt(b"0"*40+b" HEAD\n")+b"0000"):
            with self.assertRaises(ValueError):
                advertised_head(bad)

    def test_setup_uses_git_advertisement_not_project_html(self):
        from v2.source_setup_metadata_search import FIXTURES
        calls=[]
        def reader(url,**kwargs):
            calls.append(url)
            if url==ENDPOINT:
                return "text/html",b"<title>~sircmpwn/scdoc</title>"
            return "application/json",b'{}'
        result=setup_item(17,reader=reader)
        self.assertEqual(calls,[FIXTURES["bitbucket-project"][1],FIXTURES["sourceforge"][1],ENDPOINT])
        self.assertEqual(result["results"][-1]["status"],"UNEXPECTED_RESPONSE")
        self.assertFalse(result["full_provider_acceptance"])
