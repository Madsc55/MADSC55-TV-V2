import io
import json
import hashlib
import unittest
from unittest.mock import Mock
from v2.safe_dash_review import plan_mpd, review_dash, decode_track
from v2.private_source_clients import load_s3_archives, provider_search, create_s3_client, backup_s3_archive
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA

ROOT="https://example.invalid/a/manifest.mpd"
MPD=b'<MPD><Period><AdaptationSet mimeType="video/mp4"><Representation><SegmentList><Initialization sourceURL="v-init.mp4"/><SegmentURL media="v.m4s"/></SegmentList></Representation></AdaptationSet><AdaptationSet mimeType="audio/mp4"><Representation><SegmentList><Initialization sourceURL="a-init.mp4"/><SegmentURL media="a.m4s"/></SegmentList></Representation></AdaptationSet></Period></MPD>'

class FinalClientTests(unittest.TestCase):
    def test_dash_rejects_protection_and_cross_origin_before_media(self):
        for changed in (MPD.replace(b"<Period>",b"<Period><ContentProtection/>"),
                        MPD.replace(b"v.m4s",b"https://other.invalid/v.m4s"),
                        MPD.replace(b"v.m4s",b"file:///tmp/v.m4s"),
                        b'<!DOCTYPE MPD [<!ENTITY x "x">]>'+MPD):
            read=Mock(return_value=changed)
            with self.assertRaises(ValueError):
                review_dash(ROOT,set(),read=read)
            read.assert_called_once_with(ROOT,256000)
        with self.assertRaises(ValueError):
            plan_mpd(MPD,ROOT,None)

    def test_dash_local_decoder_and_fragment_contract(self):
        def box(tag):
            return b"\x00\x00\x00\x08"+tag
        def read(url,limit):
            if url==ROOT:
                return MPD
            if url.endswith("init.mp4"):
                return box(b"ftyp")+box(b"moov")
            return box(b"moof")+box(b"mdat")
        def run(cmd,**kwargs):
            self.assertEqual(cmd[cmd.index("-protocol_whitelist")+1],"pipe")
            self.assertEqual(cmd[cmd.index("-i")+1],"pipe:0")
            self.assertFalse(any("https://" in s for s in cmd))
            tag="showinfo" if "-vf" in cmd else "ashowinfo"
            return Mock(returncode=0,stderr="\n".join(f"Parsed_{tag} pts_time:{i/4}" for i in range(241)).encode())
        report=review_dash(ROOT,set(),read=read,runner=run)
        self.assertTrue(report["tracks"]["video"]["full_sample"])
        self.assertTrue(report["tracks"]["audio"]["full_sample"])
        self.assertFalse(report["av_sync_verified"])
        self.assertFalse(report["production_accepted"])

    def test_missing_configuration_stops_before_io(self):
        factory=Mock(side_effect=AssertionError("network"))
        with self.assertRaises(ValueError):
            load_s3_archives({},factory=factory)
        factory.assert_not_called()
        read=Mock(side_effect=AssertionError("network"))
        with self.assertRaises(ValueError):
            provider_search("github","TR M3U8",{},read=read)
        read.assert_not_called()

    def test_versioned_s3_pair_and_tamper(self):
        secret="private-offline-fixture-passphrase"
        env=dict(AWS_REGION="eu-west-1",AWS_ACCESS_KEY_ID="fixture",AWS_SECRET_ACCESS_KEY="fixture",
                 V2_ARCHIVE_S3_BUCKET="private-fixture",V2_ARCHIVE_S3_PREFIX="archive",
                 V2_ARCHIVE_PASSPHRASE=secret)
        blobs=[]
        for kind,schema in (("DELETED_BROKEN_ARCHIVE",1),("DEDUP_ARCHIVE",SCHEMA)):
            blob=encrypt(json.dumps({"schema":schema,"entries":{}}).encode(),secret)
            blobs.append(blob)
            env[kind+"_SHA256"]=hashlib.sha256(blob).hexdigest()
            env[kind+"_S3_VERSION_ID"]="v1"
        client=Mock()
        client.get_bucket_versioning.return_value={"Status":"Enabled"}
        def response(**kw):
            blob=blobs[0 if "DELETED_BROKEN_ARCHIVE" in kw["Key"] else 1]
            return {"VersionId":"v1","ContentLength":len(blob),"Body":io.BytesIO(blob)}
        client.get_object.side_effect=response
        factory=Mock(return_value=client)
        self.assertEqual(load_s3_archives(env,factory=factory),tuple(blobs))
        client.put_object.return_value={"VersionId":"v2"}
        receipt=backup_s3_archive(env,"DEDUP_ARCHIVE",blobs[1],factory=factory)
        self.assertEqual(receipt["version_id"],"v2")
        client.get_object.side_effect=None
        client.get_object.return_value={"VersionId":"wrong","ContentLength":1,"Body":io.BytesIO(b"x")}
        with self.assertRaises(ValueError):
            load_s3_archives(env,factory=factory)

    def test_provider_scopes_and_response(self):
        read=Mock(return_value=b'{"incomplete_results":false,"items":[{"private":false,"archived":false,"disabled":false},{"private":true}]}')
        self.assertEqual(len(provider_search("github","TR M3U8",{"GITHUB_READ_API_TOKEN":"fixture"},read=read)),1)
        url,headers=read.call_args.args
        self.assertTrue(url.startswith("https://api.github.com/search/repositories?"))
        self.assertEqual(headers["Authorization"],"Bearer fixture")
        with self.assertRaises(ValueError):
            provider_search("github","iptv",{},read=read)

if __name__=="__main__":
    unittest.main()
