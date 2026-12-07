#!/usr/bin/env python3
"""Synthetic offline regression only; not production channel acceptance."""
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from ibo_package_acceptance import parse,validate,package,verify_package

def fixture(n):
    rows=[(f'#EXTINF:-1 tvg-id="id{i}",Channel {i}',f'https://example.org/{i}.m3u8') for i in range(n)]
    text="#EXTM3U\n"+"".join(a+"\n"+b+"\n" for a,b in rows)
    proofs={hashlib.sha256((a+"\n"+b).encode()).hexdigest():{"status":"AV_VERIFIED","video":"h264","audio":"aac"} for a,b in rows}
    return text,proofs

class PackageTests(unittest.TestCase):
    def test_both_targets(self):
        text,proof=fixture(2000)
        for target in (1000,2000):
            out,report=package(text,target,proof)
            self.assertEqual(len(parse(out)),target)
            self.assertEqual(report["records"],target)
    def test_readback_binds_order_bytes_and_exact_original_revision(self):
        text, proof = fixture(2001)
        for target in (1000, 2000):
            with self.subTest(target=target):
                out, manifest = package(text, target, proof)
                matched = verify_package(text, target, proof, out.encode(), manifest)
                self.assertEqual(matched["status"], "OFFLINE_PACKAGE_EXACT_MATCH")
                self.assertFalse(matched["device_playback_certified"])
                header, a, b, c, d, *rest = out.splitlines(keepends=True)
                swapped = "".join([header, c, d, a, b, *rest]).encode()
                with self.assertRaisesRegex(ValueError, "channel order"):
                    verify_package(text, target, proof, swapped, manifest)
                with self.assertRaisesRegex(ValueError, "selected source"):
                    verify_package(text.replace("Channel 2000", "Other title"), target, proof,
                                   out.encode(), manifest)

    def test_record_directives_are_rejected_instead_of_silently_removed(self):
        for directive in ("#EXTVLCOPT:program=42", "#KODIPROP:inputstream=fixture",
                          "#EXTHTTP:{}", "#EXTGRP:Other", "#EXT-X-MEDIA-SEQUENCE:0"):
            with self.subTest(directive=directive), self.assertRaisesRegex(ValueError, "discard"):
                parse("#EXTM3U\n#EXTINF:-1,Name\n" + directive + "\nhttps://example.org/live\n")

    def test_cli_build_and_readback_both_targets_without_touching_inputs(self):
        text, proof = fixture(2000)
        tool = pathlib.Path(__file__).with_name("ibo_package_acceptance.py")
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            playlist = root / "input.m3u"
            evidence = root / "proof.json"
            original = ("\ufeff" + text.replace("\n", "\r\n")).encode("utf-8")
            playlist.write_bytes(original)
            evidence.write_text(json.dumps(proof), encoding="utf-8")
            for target in (1000, 2000):
                args = [sys.executable, str(tool), "--playlist", str(playlist), "--evidence", str(evidence),
                        "--target", str(target)]
                output = root / f"package-{target}.m3u"
                manifest = root / f"package-{target}.json"
                built = subprocess.run(args + ["--output", str(output)], capture_output=True, check=True)
                manifest.write_bytes(built.stdout)
                self.assertEqual(json.loads(built.stdout)["source_sha256"], hashlib.sha256(original).hexdigest())
                old_output = output.read_bytes()
                verified = subprocess.run(args + ["--verify-output", str(output), "--manifest", str(manifest)],
                                          capture_output=True, check=True)
                self.assertEqual(json.loads(verified.stdout)["status"], "OFFLINE_PACKAGE_EXACT_MATCH")
                self.assertEqual(playlist.read_bytes(), original)
                self.assertEqual(output.read_bytes(), old_output)

    def test_rejects_invalid_targets_at_api_boundary(self):
        text, proof = fixture(2000)
        for target in (0, -1, 1, 999, 1001, 2001, True, "1000"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                package(text, target, proof)

    def test_rejects_invalid_evidence_mapping(self):
        text, _ = fixture(1000)
        for evidence in (None, [], "AV_VERIFIED"):
            with self.subTest(evidence=evidence), self.assertRaises(ValueError):
                package(text, 1000, evidence)

    def test_shortage(self):
        text,proof=fixture(2)
        with self.assertRaises(ValueError):
            package(text,1000,proof)
    def test_missing_av(self):
        text,proof=fixture(1000)
        proof.pop(next(iter(proof)))
        with self.assertRaises(ValueError):
            package(text,1000,proof)
    def test_rejects_boolean_or_blank_av_descriptors(self):
        text, proofs = fixture(1000)
        first_key = next(iter(proofs))
        for field, invalid in (("video", True), ("audio", False), ("video", "  "), ("audio", None)):
            altered = dict(proofs)
            altered[first_key] = dict(proofs[first_key], **{field: invalid})
            with self.subTest(field=field, invalid=invalid), self.assertRaises(ValueError):
                package(text, 1000, altered)

    def test_malformed(self):
        for text in ("#EXTM3U\n#EXTINF:-1,Name\n", "#EXTM3U\nhttps://x.org/a", "#EXTM3U\n#EXTINF:-1,Name\nfile:///tmp/x"):
            with self.assertRaises(ValueError):
                parse(text)
    def test_rejects_invalid_extinf_durations(self):
        for duration in ("abc", "NaN", "inf", "--1", "-2", "1.2.3"):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                parse(f"#EXTM3U\n#EXTINF:{duration},Name\nhttps://example.org/live.m3u8\n")
        valid = parse("#EXTM3U\n#EXTINF:12.5 tvg-id=\"id\",Name\nhttps://example.org/live.m3u8\n")
        self.assertEqual(len(valid), 1)

    def test_extinf_duration_boundaries(self):
        for duration in ("-1", "0", "1", "12.5"):
            with self.subTest(valid_duration=duration):
                text = f"#EXTM3U\n#EXTINF:{duration},Name\nhttps://example.org/live.m3u8\n"
                self.assertEqual(len(parse(text)), 1)
        for duration in ("+1", "-0.5", "1e3", ".5", "1.", "  "):
            with self.subTest(invalid_duration=duration), self.assertRaises(ValueError):
                parse(f"#EXTM3U\n#EXTINF:{duration},Name\nhttps://example.org/live.m3u8\n")

    def test_rejects_malformed_extinf_directives(self):
        for directive in ("#EXTINF-1,Name", "#EXTINF ,Name", "#EXTINF"):
            with self.subTest(directive=directive), self.assertRaises(ValueError):
                parse("#EXTM3U\n" + directive + "\nhttps://example.org/live.m3u8\n")

    def test_rejects_spoofed_m3u_header(self):
        for text in ("#EXTM3U-FAKE\n#EXTINF:-1,Name\nhttps://example.org/live",
                     "#EXTM3U garbage\n#EXTINF:-1,Name\nhttps://example.org/live"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse(text)

    def test_accepts_utf8_bom_only_at_start(self):
        playlist = "\ufeff#EXTM3U\n#EXTINF:-1,Name\nhttps://example.org/live.m3u8\n"
        self.assertEqual(len(parse(playlist)), 1)
        with self.assertRaises(ValueError):
            parse("#EXTM3U\n\ufeff#EXTM3U\n")

    def test_rejects_nested_m3u_headers(self):
        for body in ("#EXTM3U\n", "#EXTINF:-1,Name\n#EXTM3U\nhttps://example.org/live\n"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                parse("#EXTM3U\n" + body)

    def test_rejects_url_edge_whitespace(self):
        for url in (" https://example.org/live.m3u8", "https://example.org/live.m3u8 "):
            with self.subTest(url=url), self.assertRaises(ValueError):
                parse("#EXTM3U\n#EXTINF:-1,Name\n" + url + "\n")

    def test_rejects_embedded_url_whitespace_and_controls(self):
        for url in ("https://example.org/a b.m3u8", "https://example.org/a\tb.m3u8", "https://example.org/a\rb.m3u8"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                parse("#EXTM3U\n#EXTINF:-1,Name\n" + url + "\n")

    def test_rejects_malformed_stream_ports(self):
        for url in ("https://example.org:bad/live.m3u8", "https://example.org:99999/live.m3u8"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                parse("#EXTM3U\n#EXTINF:-1,Name\n" + url + "\n")

    def test_rejects_credentials_in_stream_url(self):
        for url in ("https://user:password@example.org/live.m3u8",
                    "https://user@example.org/live.m3u8"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                parse("#EXTM3U\n#EXTINF:-1,Name\n" + url + "\n")

    def test_rejects_fragment_in_stream_url(self):
        with self.assertRaises(ValueError):
            parse("#EXTM3U\n#EXTINF:-1,Name\nhttps://example.org/live.m3u8#other\n")

    def test_backslash_in_stream_url_is_rejected(self):
        for url in ("https://example.org\\live.m3u8", "https://example.org/live\\segment.m3u8"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                parse("#EXTM3U\n#EXTINF:-1,Name\n" + url + "\n")

    def test_same_url_under_different_names_is_not_two_channels(self):
        records = [
            ('#EXTINF:-1 tvg-id="one",First', 'https://example.org/shared.m3u8'),
            ('#EXTINF:-1 tvg-id="two",Second', 'https://example.org/shared.m3u8'),
        ]
        with self.assertRaises(ValueError):
            validate(records)

    def test_cli_refuses_existing_output_without_overwrite(self):
        text, proof = fixture(1000)
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            playlist, evidence, output = (root / name for name in ("input.m3u", "proof.json", "existing.m3u"))
            playlist.write_text(text, encoding="utf-8")
            evidence.write_text(json.dumps(proof), encoding="utf-8")
            output.write_text("DO_NOT_OVERWRITE", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(pathlib.Path(__file__).with_name("ibo_package_acceptance.py")),
                 "--playlist", str(playlist), "--evidence", str(evidence),
                 "--target", "1000", "--output", str(output)],
                capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "DO_NOT_OVERWRITE")

    def test_duplicate(self):
        text,_=fixture(1)
        with self.assertRaises(ValueError):
            validate(parse(text+text.splitlines()[1]+"\n"+text.splitlines()[2]+"\n"))
if __name__=="__main__":
    unittest.main()
