#!/usr/bin/env python3
"""Offline IBO packaging gate. Never publishes or discovers streams."""
import argparse
import hashlib
import json
import pathlib
import re
import urllib.parse

RECORD_DIRECTIVES = ("#EXTVLCOPT", "#KODIPROP", "#EXTHTTP", "#EXTGRP", "#EXT-X-")

def parse(text):
    text = text.lstrip("\ufeff")
    if not text.splitlines() or text.splitlines()[0].strip() != "#EXTM3U":
        raise ValueError("missing EXTM3U header")
    pending = None
    records = []
    for line_number, line in enumerate(text.splitlines()):
        raw_line = line
        line = line.strip()
        if line_number == 0 and line == "#EXTM3U":
            continue
        if line.startswith("#EXTM3U"):
            raise ValueError("unexpected M3U header inside playlist")
        if line.upper().startswith(RECORD_DIRECTIVES):
            raise ValueError("unsupported record directive; packaging would discard playlist metadata")
        if line.startswith("#EXTINF") and not line.startswith("#EXTINF:"):
            raise ValueError("malformed EXTINF directive")
        if line.startswith("#EXTINF:"):
            if pending is not None:
                raise ValueError("unpaired EXTINF")
            fields = re.fullmatch(r'#EXTINF:((?:[^",]|"[^"]*")*),(.*)', line)
            if fields is None:
                raise ValueError("missing channel name")
            duration_field = fields[1].strip()
            duration = duration_field.split(None, 1)[0] if duration_field else ""
            if re.fullmatch(r"-1|[0-9]+(?:\.[0-9]+)?", duration) is None:
                raise ValueError("invalid EXTINF duration")
            pending = (line, fields[2].strip())
            if not pending[1]:
                raise ValueError("empty channel name")
        elif line and not line.startswith("#"):
            if raw_line != line:
                raise ValueError("leading or trailing whitespace in stream URL")
            if pending is None:
                raise ValueError("URL without EXTINF")
            if "\\" in line or any(ord(char) <= 32 or ord(char) == 127 for char in line):
                raise ValueError("control or whitespace in stream URL")
            parts = urllib.parse.urlsplit(line)
            if (parts.scheme not in ("http", "https") or not parts.hostname
                    or parts.username is not None or parts.password is not None
                    or parts.fragment):
                raise ValueError("invalid stream URL")
            try:
                _ = parts.port
            except ValueError as exc:
                raise ValueError("invalid stream URL port") from exc
            records.append((pending[0], line))
            pending = None
    if pending:
        raise ValueError("trailing EXTINF without URL")
    return records

def validate(records):
    if not records:
        raise ValueError("empty playlist")
    if __package__:
        from v2.shared_url_identity import normalized_url
    else:
        from shared_url_identity import normalized_url
    exact = set()
    urls = set()
    for extinf, url in records:
        pair = (extinf, url)
        if pair in exact:
            raise ValueError("duplicate identical record")
        exact.add(pair)
        identity=normalized_url(url)
        if not identity or identity in urls:
            raise ValueError("duplicate or invalid normalized stream URL")
        urls.add(identity)
    return True

def package(text, target, evidence):
    if type(target) is not int or target not in (1000, 2000, 2500):
        raise ValueError("unsupported IBO package target")
    if not isinstance(evidence, dict):
        raise ValueError("invalid evidence mapping")
    records = parse(text)
    validate(records)
    if len(records) < target:
        raise ValueError(f"insufficient real records: {len(records)} < {target}")
    if len(evidence) < target:
        raise ValueError("insufficient evidence records")
    selected = records[:target]
    for extinf, url in selected:
        key = hashlib.sha256((extinf + "\n" + url).encode()).hexdigest()
        proof = evidence.get(key)
        if (not isinstance(proof, dict) or proof.get("status") != "AV_VERIFIED"
                or not isinstance(proof.get("video"), str) or not proof["video"].strip()
                or not isinstance(proof.get("audio"), str) or not proof["audio"].strip()):
            raise ValueError("missing real video/audio evidence for selected record")
    result = "#EXTM3U\n" + "".join(a + "\n" + b + "\n" for a,b in selected)
    return result, {
        "target": target, "records": len(selected), "sha256": hashlib.sha256(result.encode()).hexdigest(),
        "source_sha256": hashlib.sha256(text.encode()).hexdigest(), "status": "EVIDENCE_GATED",
        "device_playback_certified": False,
    }


def verify_package(text, target, evidence, output, manifest):
    """Check exact bytes and source binding, not IBO import or AV playback."""
    expected, expected_manifest = package(text, target, evidence)
    if not isinstance(manifest, dict) or manifest != expected_manifest:
        raise ValueError("package manifest does not match the selected source or target")
    if output != expected.encode("utf-8"):
        raise ValueError("package bytes or channel order differ from the manifest")
    return {**expected_manifest, "status": "OFFLINE_PACKAGE_EXACT_MATCH"}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--playlist",type=pathlib.Path,required=True)
    ap.add_argument("--evidence",type=pathlib.Path,required=True)
    ap.add_argument("--target",type=int,choices=[1000,2000,2500],required=True)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=pathlib.Path)
    mode.add_argument("--verify-output", type=pathlib.Path)
    ap.add_argument("--manifest", type=pathlib.Path, help="Saved JSON report from package creation")
    args=ap.parse_args()
    if bool(args.verify_output) != bool(args.manifest):
        ap.error("--verify-output and --manifest must be supplied together")
    if args.output and (args.output.resolve() == args.playlist.resolve() or args.output.exists()):
        raise SystemExit("refusing to overwrite existing playlist/output")
    text = args.playlist.read_bytes().decode("utf-8")
    evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
    if args.verify_output:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        report = verify_package(text, args.target, evidence, args.verify_output.read_bytes(), manifest)
    else:
        content, report = package(text, args.target, evidence)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as output:
            output.write(content.encode("utf-8"))
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":
    main()


def verify_bound_package(text,target,evidence,output,manifest,*,read_evidence):
    """Require independent AV evidence bytes for all selected records, without claiming device acceptance."""
    result=verify_package(text,target,evidence,output,manifest)
    for extinf,url in parse(text)[:target]:
        key=hashlib.sha256((extinf+"\n"+url).encode()).hexdigest()
        proof=evidence[key]
        for kind in ("video","audio"):
            ref=proof.get(kind+"_sha256")
            if not isinstance(ref,str) or not re.fullmatch(r"[a-f0-9]{64}",ref):
                raise ValueError("Missing bound AV evidence")
            data=read_evidence(ref)
            if not isinstance(data,bytes) or not 0<len(data)<=64*1024*1024 or hashlib.sha256(data).hexdigest()!=ref:
                raise ValueError("AV evidence digest mismatch")
    return dict(result,evidence_bytes_verified=True,device_playback_certified=False)
