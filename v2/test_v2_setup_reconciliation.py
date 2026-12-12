"""Offline V2 fixtures and read-only canonical revision checks."""
import base64
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from v2.playlist_parts_manager import PLAYLIST,PARTS,verified_parts,checksum
from v2.v2_setup_reconciliation import collision_plan,connector_contract_inventory,isolated_pair_receipt
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.ibo_package_acceptance import package,verify_package
from v2.test_ibo_package_acceptance import fixture

class V2SetupTests(unittest.TestCase):
    def test_canonical_collision_plan_read_only(self):
        raw=PLAYLIST.read_bytes()
        reconstructed,manifest=verified_parts(PARTS)
        self.assertEqual(raw,reconstructed)
        self.assertEqual(len(manifest["entries"]),22)
        from v2.ibo_import_visibility_audit import audit,record_fields
        from v2.playlist_parts_manager import split_records
        from v2.channel_command_engine import key,record_url
        from collections import defaultdict
        records=split_records(raw)[1]
        indexed=defaultdict(list)
        existing=set()
        for pos,record in enumerate(records,1):
            attrs,_,_=record_fields(record)
            for value in attrs.get(b"tvg-id",[]):
                existing.add(value.decode().strip().casefold())
            ids=attrs.get(b"tvg-id",[])
            categories=attrs.get(b"group-title",[])
            if len(ids)==len(categories)==1 and ids[0].strip():
                indexed[ids[0].decode().strip().casefold()].append((pos,key(categories[0].decode()),record_url(record)))
        cross_category={checksum(ident.encode()):rows
                        for ident,rows in indexed.items() if len({group for _,group,_ in rows})>1}
        expected={digest:{pos for pos,_,_ in rows} for digest,rows in cross_category.items()}
        distinct_stream_groups={digest for digest,rows in cross_category.items()
                                if len({url for _,_,url in rows})>1}
        count=len(records)
        groups=len(expected)
        self.assertEqual(manifest["total_records"],count)
        plan=collision_plan(raw,checksum(raw),expected_count=count,expected_groups=groups)
        self.assertEqual(plan["records"],count)
        self.assertEqual(plan["groups"],groups)
        self.assertTrue(plan["group_count_matches"])
        self.assertEqual(len(plan["collisions"]),groups)
        review=audit(raw)["cross_category_tvg_id_review"]
        self.assertEqual(review["groups"],groups)
        self.assertEqual(review["groups_distinct_stream_urls"],len(distinct_stream_groups))
        self.assertEqual(review["groups_same_stream_url"],len(expected.keys()-distinct_stream_groups))
        self.assertEqual({g["group_id_sha256"]:{r["position"] for r in g["occurrences"]}
                          for g in plan["collisions"]},expected)
        for group in plan["collisions"]:
            self.assertFalse(group["publication_authorized"])
            for row in group["occurrences"]:
                self.assertEqual(row["record_sha256"],checksum(records[row["position"]-1]))
                self.assertNotIn(row["proposed_tvg_id"].casefold(),existing)
                self.assertTrue(row["requires_owner_and_identity_review"])
        self.assertEqual(plan,collision_plan(raw,checksum(raw),expected_count=count,expected_groups=groups))
        ids=[r["proposed_tvg_id"] for g in plan["collisions"] for r in g["occurrences"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertFalse(plan["publication_authorized"])
        self.assertEqual(PLAYLIST.read_bytes(),raw)

    def test_collision_fixture_is_stable_and_bound(self):
        raw=b'#EXTM3U\n#EXTINF:-1 tvg-id="a" group-title="HABER",A\nhttps://example.invalid/a\n#EXTINF:-1 tvg-id="A" group-title="YEDEKLER",A\nhttps://example.invalid/b\n'
        first=collision_plan(raw,checksum(raw),expected_count=2,expected_groups=1)
        self.assertTrue(first["group_count_matches"])
        self.assertEqual(first,collision_plan(raw,checksum(raw),expected_count=2,expected_groups=1))
        with self.assertRaises(ValueError):
            collision_plan(raw,"0"*64,expected_count=2)

    def test_packages_exact_readback_and_tamper(self):
        text,evidence=fixture(2500)
        for size in (1000,2000,2500):
            with self.subTest(size=size):
                output,manifest=package(text,size,evidence)
                self.assertEqual(manifest["records"],size)
                self.assertEqual(verify_package(text,size,evidence,output.encode(),manifest)["status"],"OFFLINE_PACKAGE_EXACT_MATCH")
                with self.assertRaises(ValueError):
                    verify_package(text,size,evidence,output.encode()+b"tamper",manifest)

    def test_all_registered_source_boundaries_without_network(self):
        with patch("socket.create_connection",side_effect=AssertionError("network forbidden")):
            result=connector_contract_inventory()
        self.assertEqual({r["item"] for r in result.values()},set(range(13,28)))
        self.assertTrue(all(r["rejected_unapproved_origin"] and not r["live_verified"] for r in result.values()))

    def test_nonempty_archive_pair_lossless_isolated_restore(self):
        secret="offline-v2-fixture-passphrase"
        record=b'#EXTINF:-1 group-title="YEDEKLER",Fixture\nhttps://example.invalid/a\n'
        entry=dict(record_b64=base64.b64encode(record).decode(),record_sha256=checksum(record),
                   url_sha256=checksum(b"https://example.invalid/a"),reason="OWNER_DELETED")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            sources,copies,expected={},{},{}
            for kind,schema in (("DELETED_BROKEN_ARCHIVE",1),("DEDUP_ARCHIVE",SCHEMA)):
                blob=encrypt(json.dumps(dict(schema=schema,entries={"fixture":entry})).encode(),secret)
                sources[kind]=root/(kind+".source")
                copies[kind]=root/(kind+".copy")
                sources[kind].write_bytes(blob)
                copies[kind].write_bytes(blob)
                expected[kind]=checksum(blob)
            receipt=isolated_pair_receipt(sources,copies,expected,root/"isolated",secret)
            self.assertTrue(receipt["plaintext_exact"])
            self.assertTrue(receipt["source_bytes_unchanged"])
            self.assertFalse(receipt["external_storage_verified"])


    def test_exact_provider_inventory_and_offline_contracts(self):
        from v2.package2_connectors import registry,allowed_source,inspect_configured,read_catalogue
        from v2.package2_provider_routing import capability_plan,search_metadata,paginated_metadata,reviewed_snippet
        from v2.test_package2_provider_routing import ENV,STATE
        from unittest.mock import Mock
        from urllib.error import HTTPError
        expected={13:["github","gist"],14:["gitlab","gitlab-snippets"],15:["codeberg"],16:["gitea","forgejo","codefloe","notabug","disroot"],17:["bitbucket","sourceforge","sourcehut"],18:["hugging-face","gitflic","gitverse","framagit","gitgud","launchpad","pagure"],19:["gitee","internet-archive"],20:["github-pages","gitlab-pages","codeberg-pages","cloudflare-pages"],21:["pastebin","rentry","dpaste"],22:["github-raw","githubusercontent","jsdelivr","statically"],23:["brave-search","searxng","google-custom-search"],24:["youtube"],25:["official-broadcasters"],26:["other-authorized-tv-directories","onureroz-catalogue"],27:["iptv-org","free-tv","legal-iptv","sphinxroot-iptv"]}
        rows=registry()
        plan=capability_plan()
        self.assertEqual(set(rows),{name for names in expected.values() for name in names})
        self.assertEqual(set(rows),set(plan))
        held={"owner_system_first_plan_20261208":dict(STATE["owner_system_first_plan_20261208"],section2_enabled=False)}
        payload=b"#EXTM3U\n#EXTINF:-1,Fixture\nhttps://example.invalid/a\n"
        for item,names in expected.items():
            for provider in names:
                with self.subTest(provider=provider):
                    row=rows[provider]
                    self.assertEqual(row["item"],item)
                    self.assertEqual(plan[provider]["item"],item)
                    self.assertFalse(plan[provider]["live_verified"])
                    read=Mock()
                    for route in (search_metadata,paginated_metadata):
                        with self.assertRaises(ValueError):
                            route(provider,"TR M3U8",ENV,held,cooldowns={},read=read)
                    with self.assertRaises(ValueError):
                        reviewed_snippet(provider,"123",ENV,held,read=read)
                    read.assert_not_called()
                    if row["mode"]=="retired" or not row["target"]:
                        self.assertFalse(allowed_source(provider,"https://example.invalid/a"))
                        self.assertEqual(inspect_configured(provider,"https://example.invalid/a",reader=read,cooldowns={})["requests"],0)
                        read.assert_not_called()
                        continue
                    target=row["target"].replace("*.", "fixture.",1)
                    url="https://"+target.rstrip("/")+"/fixture.m3u"
                    self.assertTrue(allowed_source(provider,url))
                    for invalid in ("http://"+target,"https://evil.invalid/"+target,"https://user@"+target):
                        self.assertFalse(allowed_source(provider,invalid))
                    read=Mock(return_value=payload)
                    _,records=read_catalogue(provider,url,cooldowns={},reader=read)
                    self.assertEqual(len(records),1)
                    read.assert_called_once()
                    read=Mock(side_effect=TimeoutError())
                    self.assertEqual(inspect_configured(provider,url,reader=read,cooldowns={})["status"],"INCOMPLETE")
                    read=Mock(return_value=b"")
                    self.assertEqual(inspect_configured(provider,url,reader=read,cooldowns={})["status"],"INCOMPLETE")
                    read=Mock(side_effect=HTTPError(url,429,"rate",{"Retry-After":"120"},None))
                    cooldown={}
                    self.assertEqual(inspect_configured(provider,url,reader=read,cooldowns=cooldown,clock=lambda:100)["status"],"RATE_LIMITED")
                    self.assertEqual(inspect_configured(provider,url,reader=read,cooldowns=cooldown,clock=lambda:101)["status"],"COOLDOWN_ACTIVE")
                    read.assert_called_once()


class OwnerDedup23ReceiptTests(unittest.TestCase):
    def test_exact_dedup_receipt_and_parts(self):
        import hashlib, json
        from pathlib import Path
        from v2.playlist_parts_manager import verified_parts, split_records
        root = Path(__file__).resolve().parents[1]
        folder = root / "archive/snapshots/dedup_20261212_23"
        receipt = json.loads((folder / "receipt.json").read_text())
        raw = (root / "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
        backup = (folder / "duplicates.m3u").read_bytes()
        digest = lambda data: hashlib.sha256(data).hexdigest()
        self.assertEqual(digest(backup), receipt["backup_sha256"])
        self.assertEqual(len(split_records(backup)[1]), 23)
        self.assertEqual([digest(r) for r in split_records(backup)[1]], [r["record_sha256"] for r in receipt["records"]])
        self.assertEqual(receipt["before"] - receipt["removed"], 18157)
        if digest(raw) == receipt["result_sha256"]:
            rebuilt, manifest = verified_parts(root / "v2/playlists/parts")
            self.assertEqual(rebuilt, raw)
            self.assertEqual(len(split_records(raw)[1]), 18157)
            self.assertEqual(manifest["total_records"], 18157)
            self.assertEqual(len(manifest["entries"]), 22)
            current = {digest(r) for r in split_records(raw)[1]}
            self.assertTrue(all(r["record_sha256"] in current for r in receipt["records"]))
