import unittest
from unittest.mock import Mock,patch
from v2.package_c_isolated_acceptance import logo_receipt,attempt,main,restore_decisions,restore_vault
class PackageCIsolatedTests(unittest.TestCase):
    def test_transient_logo_read_retries_once_but_other_failures_do_not(self):
        entry = {"logo_url": "https://example.invalid/logo.png", "logo_sha256": "a" * 64}
        reader = Mock(side_effect=[TimeoutError(), ConnectionResetError()])
        self.assertEqual(logo_receipt(entry, reader), {
            "status": "UNVERIFIED_IMAGE", "failure_stage": "TRANSIENT_TRANSPORT", "attempts": 2,
        })
        self.assertEqual(reader.call_count, 2)
        reader = Mock(side_effect=ValueError("private response"))
        self.assertEqual(logo_receipt(entry, reader), {
            "status": "UNVERIFIED_IMAGE", "failure_stage": "ASSET_READ", "attempts": 1,
        })
        reader.assert_called_once()

    def test_bad_image_never_accepted(self):
        self.assertEqual(logo_receipt({"logo_url":"https://example.invalid/logo.png","logo_sha256":"a"*64},Mock(return_value=b"not an image"))["status"],"UNVERIFIED_IMAGE")
    def test_pinned_palette_png_can_be_read_without_widening_publication_validation(self):
        from hashlib import sha256
        from io import BytesIO
        from PIL import Image
        from v2.package4_owner_metadata import verify_logo_image

        output = BytesIO()
        Image.new("P", (2, 2)).save(output, format="PNG")
        data = output.getvalue()
        with self.assertRaisesRegex(ValueError, "Unsupported PNG encoding"):
            verify_logo_image(data)
        digest = sha256(data).hexdigest()
        entry = {"logo_url": "https://example.invalid/logo.png", "logo_sha256": digest}
        self.assertEqual(logo_receipt(entry, Mock(return_value=data)), {
            "status": "CURRENT_IMAGE_DIGEST_MATCH", "observed_sha256": digest,
        })
        entry["logo_sha256"] = "0" * 64
        self.assertEqual(logo_receipt(entry, Mock(return_value=data))["status"], "UNVERIFIED_IMAGE")

    def test_pinned_svg_yields_structure_evidence_only(self):
        from hashlib import sha256

        svg = b'<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0 L1 1"/></svg>'
        def receipt(data, digest):
            entry = {"logo_url": "https://example.invalid/logo.svg", "logo_sha256": digest}
            return logo_receipt(entry, Mock(return_value=data))
        digest = sha256(svg).hexdigest()
        self.assertEqual(receipt(svg, digest), {
            "status": "PINNED_SVG_STRUCTURE_MATCH",
            "observed_sha256": digest,
            "rendering_verified": False,
        })
        declared = b'<!DOCTYPE svg>' + svg
        self.assertEqual(receipt(declared, sha256(declared).hexdigest())["status"], "UNVERIFIED_IMAGE")
        self.assertEqual(receipt(svg, "0" * 64)["status"], "UNVERIFIED_IMAGE")

    def test_error_redaction(self):
        def fail():
            raise ValueError("private secret")
        self.assertEqual(attempt(fail),{"status":"MISSING_OR_UNVERIFIED_EVIDENCE"})
    def test_pr_cannot_read_private_inputs(self):
        with patch.dict("os.environ",{"GITHUB_EVENT_NAME":"pull_request","GITHUB_REF":"refs/heads/main"},clear=True):
            with self.assertRaises(SystemExit):
                main()
    def test_missing_restore_inputs_fail_closed(self):
        from pathlib import Path
        with self.assertRaises(ValueError):
            restore_decisions({},Path("/unused"))
        with self.assertRaises(ValueError):
            restore_vault({},Path("/unused"))

    def test_publisher_link_is_not_independent_identity(self):
        from v2.package_c_isolated_acceptance import publisher_logo_link_receipt
        entry={"publisher_page":"https://example.org/about","logo_url":"https://example.org/logo.png"}
        def reader(url,**kwargs):
            self.assertEqual(url,entry["publisher_page"])
            kwargs["observation"]["host"]="example.org"
            return "text/html",b'<img src="/logo.png">'
        result=publisher_logo_link_receipt(entry,reader)
        self.assertTrue(result["publisher_logo_link_observed"])
        self.assertFalse(result["independent_channel_identity_verified"])


class DecisionRestoreEvidenceTests(unittest.TestCase):
    def test_equal_record_count_does_not_certify_changed_decisions(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        env = {"V2_ARCHIVE_PASSPHRASE": "fixture-only"}
        expected = {"a" * 64: "REJECT"}
        for restored in ({"b" * 64: "REJECT"}, {"a" * 64: "ACCEPT"}, expected):
            with self.subTest(identical=restored == expected):
                with TemporaryDirectory() as directory:
                    with (
                        patch("v2.package_c_isolated_acceptance.verified_decision_blob",
                              return_value=(b"fixture", expected)),
                        patch("v2.package_c_isolated_acceptance.load_decisions", return_value=restored),
                    ):
                        if restored != expected:
                            with self.assertRaisesRegex(ValueError, "Decision contents mismatch"):
                                restore_decisions(env, Path(directory))
                        else:
                            result = restore_decisions(env, Path(directory))
                            self.assertTrue(result["isolated_restore_verified"])
                            self.assertFalse(result["external_storage_verified"])
                            self.assertFalse(result["runtime_integration_accepted"])


