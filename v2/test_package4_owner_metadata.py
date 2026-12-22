import unittest
from unittest.mock import patch
from v2.package4_owner_metadata import clean_new_name, reviewed_logo, prepare_chat_command
from v2.block2_owner_integration import parse_command
from v2.package2_evidence import digest_url

class PackageFourTests(unittest.TestCase):
    def test_new_name(self):
        self.assertEqual(clean_new_name("  istanbul   ışık  "), "İSTANBUL IŞIK")
        for value in ("", "a,b", "a\u200bb", "a\nb"):
            with self.assertRaises(ValueError):
                clean_new_name(value)

    def test_category_removal_is_lossless_hide(self):
        spec = parse_command('"HABER" kategorisini kaldır', "a" * 64)
        self.assertEqual(spec["action"], "hide_category")

    def test_reviewed_logo(self):
        candidate = {"country":"TR", "channel_id":"fixture.tr", "url":"https://example.invalid/live"}
        logo = "https://example.invalid/logo.png"
        evidence = {"url_sha256":digest_url(candidate["url"]), "identity_evidence_verified":True,
                    "observed_channel_id":"fixture.tr", "logo":{"official_origin_verified":True,
                    "content_verified":True,"channel_id":"fixture.tr","url":logo,
                    "official_source_url":"https://example.invalid/", "content_sha256":"a"*64}}
        self.assertEqual(reviewed_logo(candidate,evidence),logo)
        with self.assertRaises(ValueError):
            reviewed_logo(dict(candidate,country="US"),evidence)
        with self.assertRaises(ValueError):
            reviewed_logo(candidate,dict(evidence,url_sha256="b"*64))

    def test_chat_defaults_to_preflight(self):
        with patch("v2.owner_physical_pr.publish") as publish:
            prepare_chat_command(None,"fixture","a"*64,b"",[],"","fixture")
            self.assertTrue(publish.call_args.kwargs["check_only"])

    def test_publisher_logo_bytes_and_foreign_no_fetch(self):
        import struct
        import zlib
        from v2.package4_owner_metadata import prepare_reviewed_new_channel
        from v2.playlist_parts_manager import checksum
        def chunk(kind, payload):
            return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))
        data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB",4,4,8,2,0,0,0))
                + chunk(b"IDAT", zlib.compress(bytes(13 * 4))) + chunk(b"IEND", b""))
        row = {"country":"TR", "channel_id":"fixture.tr", "name":"istanbul tv",
               "url":"https://example.invalid/live"}
        logo = "https://example.invalid/logo.png"
        evidence = {"url_sha256":digest_url(row["url"]), "identity_evidence_verified":True,
                    "observed_channel_id":"fixture.tr", "logo":{"official_origin_verified":True,
                    "content_verified":True,"channel_id":"fixture.tr","url":logo,
                    "official_source_url":"https://example.invalid/", "content_sha256":checksum(data)}}
        result = prepare_reviewed_new_channel(row, [evidence], read_asset=lambda *a: data)
        self.assertEqual((result["name"],result["logo"]),("İSTANBUL TV",logo))
        with self.assertRaises(ValueError):
            prepare_reviewed_new_channel(row,[evidence],read_asset=lambda *a: b"bad")
        with self.assertRaises(ValueError):
            prepare_reviewed_new_channel(dict(row,country="US"),[evidence],
                                         read_asset=lambda *a: self.fail("foreign fetch"))

    def test_exact_owner_grammar_coverage(self):
        cases = [
            ('"A" kanalını "https://example.invalid/live" adresiyle ve "https://example.invalid/logo.png" logosuyla yeni "B" kategorisine ekle',"add"),
            ('"A" kategorisinin 1. sırasındaki kanalı sil',"delete"),
            ('"A" kategorisinin 1. sırasındaki kanalı "B" kategorisinin sonuna taşı',"move"),
            ('"A" kategorisinin 1. sırasından 2. sırasına kadar olan kanalları "B" kategorisinin başına kopyala',"copy"),
            ('"A" kategorisinin 1. sırasındaki kanalın logosunu "https://example.invalid/logo.png" olarak değiştir',"edit"),
            ('"A" kategorisinin 1. sırasındaki kanalı 2. sıraya taşı',"reorder"),
            ('"A" ve "B" kategorilerinin yerini değiştir',"category_reorder"),
            ('"A" kategorisini gizle',"hide_category"),
            ('"A" kategorisini geri yükle',"restore_category"),
        ]
        for command, action in cases:
            with self.subTest(action=action):
                self.assertEqual(parse_command(command,"a"*64)["action"],action)

    def test_exact_selector_revision_and_bounds(self):
        from v2.block2_owner_integration import bind_exact_selectors
        from v2.playlist_parts_manager import checksum
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n#EXTINF:-1 group-title="B (1)",Two\nhttps://example.invalid/b\n'
        good=parse_command('"A" kategorisinin 1. sırasındaki kanalı "B" kategorisinin sonuna taşı',checksum(raw))
        self.assertEqual(bind_exact_selectors(raw,good),good)
        with self.assertRaises(ValueError):
            bind_exact_selectors(raw,dict(good,expected_sha256="a"*64))
        bad=parse_command('"A" kategorisinin 1. sırasındaki kanalı 2. sıraya taşı',checksum(raw))
        with self.assertRaises(ValueError):
            bind_exact_selectors(raw,bad)

    def test_category_delta_exact_roundtrip(self):
        from v2.block2_category_archive import transform
        from v2.package_a_transaction import verify_category_delta
        from v2.playlist_parts_manager import checksum
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A (1)",One\nhttps://example.invalid/a\n#EXTINF:-1 group-title="B (1)",Two\nhttps://example.invalid/b\n#EXTINF:-1 group-title="C (1)",Three\nhttps://example.invalid/c\n'
        secret="offline-category-roundtrip-fixture"
        hide=parse_command('"B" kategorisini gizle',checksum(raw))
        result,_,_,archive=transform(raw,hide,secret)
        verify_category_delta(raw,result,hide,secret,None,archive)
        restore=parse_command('"B" kategorisini geri yükle',checksum(result))
        restored,_,_,after=transform(result,restore,secret,archive)
        verify_category_delta(result,restored,restore,secret,archive,after)
        self.assertEqual(restored,raw)
        with self.assertRaises(ValueError):
            verify_category_delta(result,restored.replace(b"Three",b"Wrong"),restore,secret,archive,after)

    def test_bound_chat_requires_confirmation_before_submit(self):
        from v2.package4_owner_metadata import prepare_bound_chat_command
        command='"A" kategorisini gizle'
        with patch("v2.package4_owner_metadata.prepare_chat_command") as call:
            with self.assertRaises(ValueError):
                prepare_bound_chat_command(None,command,"a"*64,b"",[],"","fixture",submit=True)
            call.assert_not_called()
            prepare_bound_chat_command(None,command,"a"*64,b"",[],"","fixture")
            self.assertFalse(call.call_args.kwargs["submit"])

    def test_original_logo_required_before_fetch(self):
        from v2.package4_owner_metadata import require_original_logo
        from unittest.mock import Mock
        address="https://example.invalid/live"
        logo="https://example.invalid/logo.png"
        read=Mock()
        row=dict(url=address,url_sha256=digest_url(address),origin="TR",channel_id="fixture.tr",identity_evidence_verified=True)
        with self.assertRaises(ValueError):
            require_original_logo(address,logo,[row],read_asset=read)
        read.assert_not_called()
        evidence=dict(url_sha256=digest_url(address),identity_evidence_verified=True,observed_channel_id="fixture.tr",
                      logo=dict(official_origin_verified=True,content_verified=True,channel_id="fixture.tr",url=logo,official_source_url="https://example.invalid/",content_sha256="a"*64))
        row["publisher_logo_evidence"]=evidence
        with self.assertRaises(ValueError):
            require_original_logo(address,"https://example.invalid/wrong.png",[row],read_asset=read)
        read.assert_not_called()
        with patch("v2.package4_owner_metadata.discover_reviewed_logo",return_value=logo) as verify:
            self.assertEqual(require_original_logo(address,logo,[row],read_asset=read),logo)
            verify.assert_called_once()


    def test_invalid_new_name_rejected_before_logo_fetch(self):
        from v2.package4_owner_metadata import prepare_reviewed_new_channel
        from unittest.mock import Mock
        read=Mock()
        with self.assertRaises(ValueError):
            prepare_reviewed_new_channel({"name":"bad\nname"}, [], read_asset=read)
        read.assert_not_called()

    def test_owner_range_limits_before_transform(self):
        for first,last in ((0,1),(3,2),(1,2501)):
            command=f'"A" kategorisinin {first}. sırasından {last}. sırasına kadar olan kanalları "B" kategorisinin sonuna taşı'
            with self.subTest(first=first,last=last),self.assertRaises(ValueError):
                parse_command(command,"a"*64)
        command='"A" kategorisinin 1. sırasından 2500. sırasına kadar olan kanalları "B" kategorisinin sonuna taşı'
        self.assertEqual(parse_command(command,"a"*64)["range"],{"start":1,"end":2500})

class ExistingRepairScopeTests(unittest.TestCase):
    def test_exact_existing_turkish_repair_scope_and_holds(self):
        import json
        from v2.package4_owner_metadata import prepare_existing_turkish_repair
        from v2.package7_manual_discovery import require_owner_context
        from v2.playlist_parts_manager import checksum, split_records
        from v2.secure_archive import encrypt
        from v2.dedup_archive import SCHEMA
        from v2.test_block3_turkic_admission import candidate
        raw=('#EXTM3U\n#EXTINF:-1 tvg-country="TR" group-title="HABER (1)",Fixture TV\nhttps://example.invalid/tr\n'
             '#EXTINF:-1 tvg-country="TR" group-title="YABANCI ARŞİVİ (1)",Foreign Fixture\nhttps://example.invalid/foreign\n').encode()
        records=split_records(raw)[1]
        plan=dict(existing_turkish_repair_enabled=True,repair_publication_enabled=False,
                  channel_search_enabled=False,channel_transfer_enabled=False,section2_enabled=False,scheduler_enabled=False)
        state={"owner_system_first_plan_20261208":plan}
        env=dict(GITHUB_REPOSITORY="Madsc55/MADSC55-TV-V2",GITHUB_ACTOR="Madsc55",
                 GITHUB_TRIGGERING_ACTOR="Madsc55",GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_REF="refs/heads/main")
        request=dict(playlist_sha256=checksum(raw),position=1,record_sha256=checksum(records[0]),operations=["video","audio","name","logo"])
        evidence=dict(candidate("https://example.invalid/tr"),record_sha256=checksum(records[0]),rounds=[])
        secret="offline-repair-fixture"
        deleted,dedup=[encrypt(json.dumps(dict(schema=s,entries={})).encode(),secret) for s in (1,SCHEMA)]
        def prepare(req=request,proof=evidence,body=raw):
            return prepare_existing_turkish_repair(body,state,env,req,proof,deleted=deleted,dedup=dedup,secret=secret,locked_inventory=b"fixture")
        with patch("v2.package_a_transaction.mandatory_category_blocks",return_value=set()), patch("socket.socket.connect",side_effect=AssertionError("network forbidden")), patch("socket.getaddrinfo",side_effect=AssertionError("network forbidden")):
            result=prepare()
            self.assertEqual(result["status"],"REPAIR_INTENT_PREPARED")
            self.assertFalse(result["publication_authorized"])
            self.assertFalse(result["playlist_modified"])
            self.assertFalse(result["live_repair_started"])
            with self.assertRaises(ValueError):
                require_owner_context(env,state)
            foreign=dict(request,position=2,record_sha256=checksum(records[1]))
            foreign_proof=dict(candidate("https://example.invalid/foreign"),record_sha256=checksum(records[1]))
            for req,proof in ((foreign,foreign_proof),(dict(request,position=3),evidence),
                              (dict(request,operations=["add"]),evidence),
                              (dict(request,operations=["url"]),evidence),
                              (request,dict(evidence,origin="US")),
                              (request,dict(evidence,drm=True)),
                              (request,dict(evidence,record_sha256="0"*64))):
                with self.assertRaises(ValueError):
                    prepare(req,proof)
            for flag in ("channel_search_enabled","channel_transfer_enabled","section2_enabled","scheduler_enabled","repair_publication_enabled"):
                plan[flag]=True
                with self.assertRaises(ValueError):
                    prepare()
                plan[flag]=False
            shared=raw.replace(b"https://example.invalid/foreign",b"https://example.invalid/tr")
            with self.assertRaisesRegex(ValueError,"Shared URL or MPTS"):
                prepare(dict(request,playlist_sha256=checksum(shared)),body=shared)
            plan["existing_turkish_repair_enabled"]=False
            with self.assertRaises(ValueError):
                prepare()


    def test_real_playlist_publisher_logo_registry(self):
        """Read actual Turkish records; registry match is not a fresh live proof."""
        from collections import defaultdict, Counter
        from urllib.parse import urlsplit
        from v2.owner_physical_pr import PLAYLIST
        from v2.playlist_parts_manager import ROOT, checksum, split_records, category
        from v2.channel_command_engine import record_url, record_name
        from v2.approved_logo_fill import approved_entries, REGISTRY
        from v2.package_a_transaction import protected_group
        from v2.owner_metadata_filter import excluded_record
        from v2.stage1_metadata_refresh import attr, public_asset
        from v2.mpts_program_evidence import record_program
        playlist=ROOT/PLAYLIST
        raw=playlist.read_bytes()
        registry_raw=(ROOT/REGISTRY).read_bytes()
        registry=approved_entries(registry_raw)
        by_url=defaultdict(list)
        for entry in registry.values():
            if entry["country"]=="TR" and entry["evidence"]=="PUBLISHER_CONFIRMED_RECORD_AND_LOGO":
                by_url[entry["url_sha256"]].append(entry)
        counts=Counter()
        with patch("socket.socket.connect",side_effect=AssertionError("network forbidden")), patch("socket.getaddrinfo",side_effect=AssertionError("network forbidden")):
            for record in split_records(raw)[1]:
                if protected_group(category(record)) or excluded_record(record) or record_program(record) is not None:
                    continue
                address=record_url(record)
                entries=[e for e in by_url.get(checksum(address.encode()),[]) if e["name"]==record_name(record)]
                if not entries:
                    continue
                logo=attr(record.splitlines()[0].decode("utf-8"),"tvg-logo")
                pairs={(e["logo_url"],e["logo_sha256"]) for e in entries}
                if len(pairs)!=1:
                    counts["conflicting_registry"]+=1
                    continue
                expected,asset_hash=next(iter(pairs))
                self.assertTrue(public_asset(expected))
                for entry in entries:
                    self.assertEqual(urlsplit(expected).hostname,urlsplit(entry["publisher_page"]).hostname)
                if logo==expected:
                    counts["exact_publisher_registry_match"]+=1
                elif not logo:
                    counts["missing_logo"]+=1
                else:
                    counts["different_logo_unverified"]+=1
            self.assertGreater(sum(counts.values()),0,"No actual Turkish publisher registry matches")
            self.assertGreater(counts["exact_publisher_registry_match"],0,"No actual playlist logo matches")
        self.assertEqual(playlist.read_bytes(),raw)
        self.assertEqual((ROOT/REGISTRY).read_bytes(),registry_raw)
        print("Item44 offline publisher registry comparison:",dict(counts),
              "fresh publisher asset verification: not performed")

if __name__ == "__main__":
    unittest.main()


class OwnerPublicationHoldTests(unittest.TestCase):
    def test_submission_holds_and_explicit_release(self):
        from v2.package4_owner_metadata import require_owner_publication_release
        state={"owner_scope_20261222":{"setup_only":False,"channel_testing_on_hold":False},
               "owner_nine_step_plan_20261223":{"physical_channel_writes_enabled":True}}
        require_owner_publication_release(state)
        for bad in ({},dict(state,owner_scope_20261222={"setup_only":True,"channel_testing_on_hold":False}),
                    dict(state,owner_nine_step_plan_20261223={"physical_channel_writes_enabled":False})):
            with self.assertRaisesRegex(ValueError,"setup-first hold"):
                require_owner_publication_release(bad)
