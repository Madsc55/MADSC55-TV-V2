import io
import json
import hashlib
import unittest
from unittest.mock import Mock
from v2.setup22_live_acceptance import ITEMS, require_manual, pinned_object

class Setup22Tests(unittest.TestCase):
    def test_exact_scope(self):
        self.assertEqual(len(ITEMS),22)
        self.assertEqual(set(ITEMS),set(range(13,28))|{46,47,48,49,52,53,54})
    def test_manual_hold(self):
        env={"GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REF":"refs/heads/main",
             "GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2","GITHUB_ACTOR":"Madsc55",
             "GITHUB_TRIGGERING_ACTOR":"Madsc55"}
        plan=dict.fromkeys(("section2_enabled","channel_search_enabled","channel_transfer_enabled","scheduler_enabled"),False)
        state={"owner_system_first_plan_20261208":plan}
        require_manual(env,state)
        with self.assertRaises(ValueError):
            require_manual(dict(env,GITHUB_EVENT_NAME="schedule"),state)
        plan["channel_search_enabled"]=True
        with self.assertRaises(ValueError):
            require_manual(env,state)
    def test_read_only_pinned_object(self):
        data=b"fixture"
        client=Mock()
        client.get_object.return_value={"VersionId":"v1","ContentLength":len(data),"Body":io.BytesIO(data)}
        digest=hashlib.sha256(data).hexdigest()
        self.assertEqual(pinned_object(client,"bucket","key","v1",digest),data)
        client.put_object.assert_not_called()
        client.delete_object.assert_not_called()
        client.get_object.return_value={"VersionId":"wrong","ContentLength":len(data),"Body":io.BytesIO(data)}
        with self.assertRaises(ValueError):
            pinned_object(client,"bucket","key","v1",digest)

    def test_redirect_restricts_host_path_and_scheme(self):
        from v2.source_provider_setup import approved_redirect
        original="https://gitea.com/api/v1/version"
        self.assertEqual(approved_redirect(original,"https://gitea.cn/api/v1/version"),"https://gitea.cn/api/v1/version")
        for target in ("http://gitea.cn/api/v1/version","https://127.0.0.1/api/v1/version",
                       "https://gitea.cn/api/v1/repos/search","https://gitea.cn/api/v1/version?q=tv",
                       "https://user@gitea.cn/api/v1/version"):
            with self.subTest(target=target),self.assertRaises(ValueError):
                approved_redirect(original,target)

    def test_missing_configuration_and_redaction(self):
        from v2.setup22_live_acceptance import missing, diagnostic
        self.assertEqual(missing({"A":"secret","B":""},("A","B","C")),["B","C"])
        self.assertEqual(diagnostic(ValueError("secret")), "ValueError")

    def test_inventory_evidence_is_read_only(self):
        from v2.setup22_live_acceptance import inventory_evidence
        raw=b'#EXTM3U\n#EXTINF:-1 tvg-id="same" group-title="TEST (2)",One\nhttps://example.org/a.m3u8\n#EXTINF:-1 tvg-id="same" group-title="TEST (2)",Two\nhttps://example.org/b.m3u8\n'
        result=inventory_evidence(raw,{"playlist_sha256":hashlib.sha256(raw).hexdigest(),"parts":22})
        self.assertEqual(result["physical_records"],2)
        self.assertEqual(result["distinct_stream_id_collision_groups"],1)
        self.assertFalse(result["packages"]["1000"]["exact_target"])
        self.assertNotIn("example.org",str(result))


    def test_new_fixed_diagnostics_keep_historical_receipt_identities(self):
        from v2.setup22_live_acceptance import FIXED
        from v2.source_metadata_adapters import verify
        from v2.source_provider_setup import FIXTURES

        self.assertEqual(FIXTURES["gitlab-api"][0], "https://gitlab.com/api/v4/projects/gitlab-org%2Fgitlab")
        self.assertEqual(FIXTURES["bitbucket"][0], "https://api.bitbucket.org/2.0/repositories/tutorials/tutorials.bitbucket.org")
        cases = (
            (14, "gitlab-runner-diagnostic", "https://gitlab.com/api/v4/projects/250833",
             {"path_with_namespace": "gitlab-org/gitlab-runner", "visibility": "public", "archived": False, "id": 250833, "web_url":"https://gitlab.com/gitlab-org/gitlab-runner"}, "path_with_namespace"),
            (17, "bitbucket-python-diagnostic", "https://api.bitbucket.org/2.0/repositories/atlassian/atlassian-frontend-mirror",
             {"full_name": "atlassian/atlassian-frontend-mirror", "is_private": False, "type": "repository", "uuid": "{fixture}"}, "full_name"),
        )
        for item, provider, url, payload, identity_key in cases:
            with self.subTest(provider=provider):
                self.assertEqual(FIXED[item], (provider,))
                reader = Mock(return_value=("application/json", json.dumps(payload).encode()))
                self.assertEqual(verify(provider, read=reader)["status"], "METADATA_IDENTITY_OK")
                reader.assert_called_once_with(url)
                reader.return_value = ("application/json", json.dumps(dict(payload, **{identity_key: "unexpected/repo"})).encode())
                self.assertEqual(verify(provider, read=reader)["status"], "UNEXPECTED_METADATA")

    def test_public_gitlab_runner_limited_metadata(self):
        from v2.source_metadata_adapters import gitlab_runner_public
        doc={"id":250833,"path_with_namespace":"gitlab-org/gitlab-runner",
             "web_url":"https://gitlab.com/gitlab-org/gitlab-runner"}
        result=gitlab_runner_public(doc,"gitlab-org/gitlab-runner")
        self.assertFalse(result["visibility_field_verified"])
        self.assertFalse(result["archive_field_verified"])
        with self.assertRaises(ValueError):
            gitlab_runner_public(dict(doc,visibility="private"),"gitlab-org/gitlab-runner")

    def test_provider_http_rate_limit_is_not_acceptance(self):
        from v2.source_metadata_adapters import verify
        from urllib.error import HTTPError
        def read(url):
            raise HTTPError(url,403,"Forbidden",{"x-ratelimit-remaining":"0"},None)
        result=verify("sphinxroot-iptv",read)
        self.assertEqual(result["status"],"HTTP_403")
        self.assertEqual(result["diagnostic"],"RATE_LIMIT")

    def test_local_encrypted_requires_pinned_digest_and_regular_file(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from v2.setup22_live_acceptance import local_encrypted
        with TemporaryDirectory() as directory:
            root=Path(directory)
            name="DEDUP_ARCHIVE.enc"
            raw=b"encrypted fixture"
            digest=hashlib.sha256(raw).hexdigest()
            with self.assertRaises(FileNotFoundError):
                local_encrypted(root,name,digest)
            (root/name).write_bytes(raw)
            self.assertEqual(local_encrypted(root,name,digest),raw)
            with self.assertRaises(ValueError):
                local_encrypted(root,name,"0"*64)
            with self.assertRaises(ValueError):
                local_encrypted(root,name,"")
            (root/"v2").mkdir()
            (root/"v2"/name).symlink_to(root/name)
            with self.assertRaises(ValueError):
                local_encrypted(root,name,digest)

    def test_primary_secret_archive_strict_decode_and_restore(self):
        import base64
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from v2.setup22_live_acceptance import secret_archive_evidence
        kind="DEDUP_ARCHIVE"
        blob=b"encrypted fixture"
        env={kind+"_B64":base64.b64encode(blob).decode(),
             kind+"_SHA256":hashlib.sha256(blob).hexdigest(),
             "V2_ARCHIVE_PASSPHRASE":"fixture-key"}
        with TemporaryDirectory() as directory:
            tmp=Path(directory)
            with patch("v2.setup22_live_acceptance.restore_independent",
                       return_value={"isolated_restore_verified":True}) as restore:
                result=secret_archive_evidence(tmp,kind,env)
                restore.assert_called_once_with(kind,blob,tmp/(kind+".enc"),env[kind+"_SHA256"],"fixture-key")
                self.assertTrue(result["secret_archive_verified"])
                self.assertFalse(result["external_storage_verified"])
                for bad in ("", "invalid!"):
                    with self.assertRaises(ValueError):
                        secret_archive_evidence(tmp,kind,dict(env,DEDUP_ARCHIVE_B64=bad))

    def test_gitea_version_diagnostic_is_not_repository_acceptance(self):
        from v2.source_metadata_adapters import verify
        reader=Mock(return_value=("application/json",b'{"version":"1.24.0"}'))
        result=verify("gitea-version-diagnostic",reader)
        reader.assert_called_once_with("https://gitea.com/api/v1/version")
        self.assertEqual(result["status"],"METADATA_IDENTITY_OK")
        self.assertEqual(result["metadata"]["kind"],"forge_api_version")
        reader.return_value=("application/json",b'{"version":"invalid"}')
        self.assertEqual(verify("gitea-version-diagnostic",reader)["status"],"UNEXPECTED_METADATA")

    def test_setup_token_only_exact_github_metadata(self):
        from unittest.mock import patch
        from v2.source_provider_setup import setup_metadata_token,GITHUB_SETUP_PATHS
        with patch.dict("os.environ",{"V2_SETUP_GITHUB_METADATA_TOKEN":"fixture"}):
            self.assertEqual(len(GITHUB_SETUP_PATHS),5)
            for path in GITHUB_SETUP_PATHS:
                self.assertEqual(setup_metadata_token("api.github.com",path,0),"fixture")
                self.assertEqual(setup_metadata_token("api.github.com",path,1),"")
                self.assertEqual(setup_metadata_token("example.org",path,0),"")
            self.assertEqual(setup_metadata_token("api.github.com","/search/repositories",0),"")

    def test_isolated_crypto_is_not_archive_acceptance(self):
        from v2.setup22_live_acceptance import isolated_crypto_selftest
        result=isolated_crypto_selftest("synthetic-test-passphrase")
        self.assertTrue(result["aes_gcm_roundtrip_verified"])
        self.assertTrue(result["fernet_roundtrip_verified"])
        self.assertTrue(result["sha256_verified"])
        self.assertTrue(result["tamper_rejected"])
        self.assertFalse(result["real_archive_restore_verified"])
        self.assertFalse(result["external_storage_verified"])

    def test_service_head_rejects_unregistered_search(self):
        from v2.setup22_live_acceptance import service_head
        with self.assertRaises(ValueError):
            service_head("https://api.search.brave.com/res/v1/web/search?q=tv")

    def test_primary_forgejo_versions_are_distinct_fixed_hosts(self):
        from v2.setup22_live_acceptance import FIXED
        from v2.source_metadata_adapters import verify
        self.assertEqual(FIXED[16],("codeberg-forgejo-version","disroot-forgejo-version"))
        for provider,host in zip(FIXED[16],("codeberg.org","git.disroot.org")):
            reader=Mock(return_value=("application/json",b'{"version":"1.22.0"}'))
            result=verify(provider,read=reader)
            reader.assert_called_once_with("https://"+host+"/api/v1/version")
            self.assertEqual(result["status"],"METADATA_IDENTITY_OK")
            self.assertEqual(result["metadata"]["identifier"],host)
            self.assertEqual(result["metadata"]["kind"],"forge_api_version")

    def test_fixed_service_heads_are_metadata_only(self):
        from unittest.mock import patch
        from urllib.parse import urlsplit
        from v2.setup22_live_acceptance import FIXED_SERVICE_ROOTS,service_head
        for item,provider in ((20,"gitlab-pages"),(21,"dpaste"),(22,"statically"),(25,"trt"),(25,"aztv")):
            url=FIXED_SERVICE_ROOTS[item][provider]
            host=urlsplit(url).hostname
            conn=Mock()
            conn.getresponse.return_value.status=200
            with patch("v2.shared_url_safe_probe.vetted_target",return_value=("https",host,443,"192.0.2.1","/")),patch("v2.shared_url_safe_probe.PinnedHTTPS",return_value=conn):
                result=service_head(url)
                self.assertEqual(result["http_status"],200)
                self.assertFalse(result["api_verified"])
                self.assertEqual(conn.request.call_args.args,("HEAD","/"))
                conn.getresponse.return_value.read.assert_not_called()
                conn.close.assert_called_once()

    def test_metadata_retry_only_transport_failure(self):
        from unittest.mock import patch
        from v2.setup22_live_acceptance import verify_with_transport_retry
        with patch("v2.setup22_live_acceptance.verify",side_effect=[
            {"status":"READ_ERROR"},{"status":"METADATA_IDENTITY_OK"}]) as verify:
            self.assertEqual(verify_with_transport_retry("hugging-face-api")["attempts"],2)
            self.assertEqual(verify.call_count,2)
        with patch("v2.setup22_live_acceptance.verify",return_value={"status":"HTTP_403"}) as verify:
            self.assertEqual(verify_with_transport_retry("sphinxroot-iptv")["attempts"],1)
            verify.assert_called_once()

    def test_service_retry_bounded_and_no_http_denial_retry(self):
        from unittest.mock import patch
        from v2.setup22_live_acceptance import service_head
        url="https://dpaste.org/"
        with patch("v2.setup22_live_acceptance._service_head_once",side_effect=[
            TimeoutError(),{"status":"HTTPS_RESPONSE","http_status":200}]) as check:
            self.assertEqual(service_head(url)["attempts"],2)
            self.assertEqual(check.call_count,2)
        with patch("v2.setup22_live_acceptance._service_head_once",return_value={
            "status":"HTTPS_RESPONSE","http_status":403,"http_success":False}) as check:
            self.assertFalse(service_head(url)["http_success"])
            check.assert_called_once()


class CurrentRestoreScopeTests(unittest.TestCase):
    def test_setup_readback_reuses_current_inputs_and_never_uses_cancelled_s3(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from v2.setup22_live_acceptance import current_restore_rows
        receipts={"item46":{"isolated_restore":True,"external_storage_verified":False},
                  "item47":{"status":"MISSING_OR_UNVERIFIED_EVIDENCE"}}
        with TemporaryDirectory() as work, \
             patch("v2.package_c_isolated_acceptance.archive_restore_receipts",return_value=receipts) as current, \
             patch("v2.package_c_isolated_acceptance.restore_vault",return_value={"isolated_restore_verified":True,"external_storage_verified":False}), \
             patch("v2.setup22_live_acceptance.create_s3_client") as s3:
            rows=current_restore_rows(Path(work),Path(work),{"AWS_ACCESS_KEY_ID":"fixture"})
            current.assert_called_once()
            s3.assert_not_called()
        self.assertEqual(rows[46]["status"],"PARTIAL")
        self.assertEqual(rows[47]["status"],"BLOCKED")
        self.assertEqual(rows[48]["status"],"PARTIAL")
        self.assertEqual(rows[49]["status"],"CANCELLED")
        self.assertFalse(rows[49]["s3_access_performed"])
        self.assertFalse(rows[46]["external_storage_verified"])
