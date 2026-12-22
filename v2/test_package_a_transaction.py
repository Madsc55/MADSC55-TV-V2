import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from v2.secure_archive import encrypt
from v2.dedup_archive import SCHEMA
from v2.test_block3_turkic_admission import candidate
from package_a_transaction import materialize_transaction, prepare_transaction, authenticated_blocks
from playlist_parts_manager import checksum

class PackageATransactionTests(unittest.TestCase):
    def setUp(self):
        self.secret="fixture-only-secret-2026"
        self.archives={"deleted":encrypt(b'{"schema":1,"entries":{}}',self.secret),
                       "dedup":encrypt(json.dumps({"schema":SCHEMA,"entries":{}}).encode(),self.secret)}
        self.raw='#EXTM3U\n#EXTINF:-1 group-title="A (2)",One\nhttps://example.invalid/1\n#EXTINF:-1 group-title="A (2)",Two\nhttps://example.invalid/2\n#EXTINF:-1 group-title="YEDEKLER (1)",Backup\nhttps://example.invalid/3\n#EXTINF:-1 group-title="ANA ARŞİV (1)",Archive\nhttps://example.invalid/4\n'.encode()
    def owner(self, raw, spec, archives):
        urls = ["https://example.invalid/"+x for x in ("1","2","3","4","foreign","new")]
        with patch("package_a_transaction.mandatory_category_blocks",return_value=set()):
            return prepare_transaction(raw,spec,self.secret,archives,[candidate(u) for u in urls])
    def spec(self,raw,action,**kw):
        return dict(authority="OWNER_DIRECT_COMMAND",request="explicit fixture operation",expected_sha256=checksum(raw),action=action,**kw)
    def test_authenticated_exclusion_rejects_ambiguous_json_entries(self):
        from v2.clear_stream_policy import reject_encrypted_candidates
        from v2.block2_archive_proposal import exclusion_index
        from v2.block2_dedup_transaction import dead_exclusions
        # Authenticated encryption does not make duplicate JSON members
        # unambiguous. The last occurrence must not erase an exclusion.
        for name, schema, reader in (("deleted", 1, exclusion_index),
                                     ("dedup", SCHEMA, dead_exclusions)):
            protected = json.dumps(schema)
            for payload in (
                '{"schema":'+protected+',"entries":{"old":{}},"entries":{}}',
                '{"schema":'+protected+',"entries":{"old":{"url_sha256":"a","url_sha256":"b"}}}',
            ):
                with self.subTest(name=name, payload=payload):
                    blob = encrypt(payload.encode(), self.secret)
                    for all_records in (False, True):
                        with self.assertRaisesRegex(ValueError, "Duplicate"):
                            reader(blob, self.secret, all_records=all_records)
                    archives = dict(self.archives)
                    archives[name] = blob
                    with self.assertRaisesRegex(ValueError, "Duplicate"):
                        authenticated_blocks(archives["deleted"], archives["dedup"], self.secret)
                    if name == "deleted":
                        with self.assertRaisesRegex(ValueError, "Duplicate"):
                            reject_encrypted_candidates([], blob, self.secret)

    def test_locked_quarantine_aliases_preserve_all_original_hashes(self):
        from package_a_transaction import mandatory_category_blocks
        from v2.shared_url_identity import url_hashes
        hashes = [f"{i:064x}" for i in range(685)]
        raw = json.dumps({"retry_queue":[{"url_sha256":h} for h in hashes]}).encode()
        url = "https://EXAMPLE.invalid:443/locked?part=1#legacy"
        urls = [url] + [f"https://example.invalid/hold/{i}" for i in range(47)]
        quarantine = json.dumps({"entries":[{"url":u} for u in urls]})
        with patch("v2.full_autonomous_pipeline.HISTORICAL_MANIFEST_SHA256", checksum(raw)), \
             patch.object(Path, "read_text", return_value=quarantine):
            blocked = mandatory_category_blocks(raw)
        self.assertTrue(set(hashes) <= blocked)
        self.assertTrue({checksum(u.encode()) for u in urls} <= blocked)
        self.assertTrue(url_hashes("https://example.invalid/locked?part=1") <= blocked)
        self.assertFalse(url_hashes("https://example.invalid/locked?part=2") & blocked)

    def test_physical_admission_and_archive_exclusion(self):
        raw,_,_,archives=self.owner(self.raw,self.spec(self.raw,"delete",positions=[1],reason="OWNER_DELETED"),self.archives)
        blocked=candidate("https://example.invalid/1")
        self.assertIn(blocked["url_sha256"],authenticated_blocks(archives["deleted"],archives["dedup"],self.secret))
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"proposal"
            report=materialize_transaction(raw,self.spec(raw,"admit"),self.secret,archives,out,[blocked,candidate()],backup_raw=self.raw)
            result=(out/"MADSC55_TV_IBO_CALISANLAR_TEST.m3u8").read_bytes()
            self.assertNotIn(b"https://example.invalid/1\n",result)
            self.assertIn(b"https://example.invalid/new\n",result)
            self.assertEqual(report["records_after"],report["records_before"]+1)
            self.assertFalse(report["published"])
    def test_legacy_admit_independent_backup_required(self):
        spec=self.spec(self.raw,"admit")
        with self.assertRaisesRegex(ValueError,"YEDEKLER"):
            prepare_transaction(self.raw,spec,self.secret,self.archives,[candidate()])
        backup=b"#EXTM3U\n#EXTINF:-1,Existing\nhttps://EXAMPLE.invalid:443/new\n"
        result,_,_,_=prepare_transaction(self.raw,spec,self.secret,self.archives,[candidate()],backup_raw=backup)
        self.assertEqual(result,self.raw)

    def test_metadata_and_category_roundtrip(self):
        # Retired EPG edits must fail; an existing TVG-ID must survive ordinary edits and restore.
        original=self.raw.replace(b'group-title="A (2)",One',b'tvg-id="fixture.id" group-title="A (2)",One',1)
        with self.assertRaisesRegex(ValueError,"EPG/TVG-ID"):
            self.owner(original,self.spec(original,"edit",channels=["One"],changes={"tvg-id":"changed.id"}),self.archives)
        raw,_,_,a=self.owner(original,self.spec(original,"edit",channels=["One"],changes={"name":"New"}),self.archives)
        hidden,_,_,a=self.owner(raw,self.spec(raw,"hide_category",category="A"),a)
        restored,_,_,a=self.owner(hidden,self.spec(hidden,"restore_category",category="A"),a)
        self.assertEqual(restored, raw)
        self.assertIn(b'tvg-id="fixture.id"',restored)
        self.assertNotIn(b",New\n",hidden)
    def test_fail_closed(self):
        with self.assertRaises(ValueError):
            prepare_transaction(self.raw,self.spec(self.raw,"admit"),self.secret,{},[candidate()])
        with self.assertRaises(ValueError):
            prepare_transaction(self.raw,self.spec(b"stale","admit"),self.secret,self.archives,[candidate()])

    def test_owner_range_reorder_and_removal(self):
        from block2_owner_integration import parse_command
        from channel_command_engine import grouped,key,record_name
        raw=self.raw
        spec=parse_command('"A" kategorisinin 2. sırasındaki kanalı 1. sıraya taşı',checksum(raw))
        moved,_,_,archives=self.owner(raw,spec,self.archives)
        self.assertEqual([record_name(r) for r in grouped(moved)[1][key("A")]],["Two","One"])
        spec=parse_command('"A" kategorisinin 1. sırasından 1. sırasına kadar olan kanalları "ANA ARŞİV" kategorisinin başına taşı',checksum(moved))
        with self.assertRaises(ValueError):
            self.owner(moved,spec,archives)
        spec=parse_command('"YEDEKLER" kategorisinin 1. sırasındaki kanalı "ANA ARŞİV" kategorisine kaldır',checksum(moved))
        self.assertEqual(spec["action"],"archive")
        with self.assertRaises(ValueError):
            self.owner(moved,spec,archives) # protected destination
        with self.assertRaises(ValueError):
            parse_command("hepsini sil",checksum(moved))

    def test_owner_metadata_add_category_and_restore(self):
        from block2_owner_integration import parse_command
        from channel_command_engine import grouped,key
        raw=self.raw
        missing=parse_command('"New" kanalını "https://example.invalid/new" adresiyle yeni "NEW GROUP" kategorisine ekle',checksum(raw))
        with self.assertRaisesRegex(ValueError,"Original publisher logo evidence required"):
            self.owner(raw,missing,self.archives)
        for command in ('"A" kategorisinin 1. sırasındaki kanalın adını "Renamed" olarak değiştir',
                        '"New" kanalını "https://example.invalid/new" adresiyle ve "https://example.invalid/logo.png" logosuyla yeni "NEW GROUP" kategorisine ekle',
                        '"NEW GROUP" kategorisini gizle',
                        '"NEW GROUP" kategorisini geri yükle'):
            spec=parse_command(command,checksum(raw))
            with patch("v2.package4_owner_metadata.require_original_logo",return_value="https://example.invalid/logo.png") as original_logo:
                raw,_,_,archives=self.owner(raw,spec,locals().get("archives",self.archives))
                if spec["action"]=="add":
                    original_logo.assert_called_once()
                else:
                    original_logo.assert_not_called()
        self.assertIn(b",Renamed\n",raw)
        self.assertIn(key("NEW GROUP"),grouped(raw)[1])
        spec=parse_command('"New" kanalını "https://example.invalid/foreign" adresiyle "YABANCI ARŞİVİ" kategorisine ekle',checksum(raw))
        with self.assertRaises(ValueError):
            self.owner(raw,spec,archives)

    def test_explicit_turkish_category_order(self):
        from block2_owner_integration import parse_command
        from channel_command_engine import grouped, key
        from playlist_parts_manager import split_records
        raw = ('#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.invalid/1\n'
               '#EXTINF:-1 group-title="SPOR (1)",Two\nhttps://example.invalid/2\n'
               '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/3\n').encode()
        command = 'Kategorileri "SPOR", "HABER", "YABANCI ARŞİVİ" sırasına göre düzenle'
        spec = parse_command(command, checksum(raw))
        evidence = [candidate("https://example.invalid/1"), candidate("https://example.invalid/2")]
        with self.assertRaises(ValueError):
            prepare_transaction(raw, spec, self.secret, self.archives, evidence)
        with patch("package_a_transaction.mandatory_category_blocks", return_value=set()):
            result, parts, manifest, archives = prepare_transaction(raw, spec, self.secret, self.archives, evidence)
            self.assertEqual(list(grouped(result)[1]), [key("SPOR"), key("HABER"), key("YABANCI ARŞİVİ")])
            self.assertEqual(split_records(result)[1], [split_records(raw)[1][1], split_records(raw)[1][0], split_records(raw)[1][2]])
            self.assertEqual(archives, self.archives)
            self.assertEqual(bytes.fromhex(manifest["header_hex"]) + b"".join(
                parts[e["file"]] for e in manifest["entries"]), result)
            for invalid in ('Kategorileri "HABER", "HABER", "YABANCI ARŞİVİ" sırasına göre düzenle',
                            'Kategorileri "HABER", "SPOR" sırasına göre düzenle',
                            'Kategorileri "YABANCI ARŞİVİ", "SPOR", "HABER" sırasına göre düzenle'):
                with self.assertRaises(ValueError):
                    prepare_transaction(raw, parse_command(invalid, checksum(raw)), self.secret, self.archives, evidence)
            for bad in (dict(evidence[0], origin="US"), dict(evidence[0], encryption_status="ENCRYPTED"), dict(evidence[0], encryption_evidence_verified=False)):
                with self.assertRaises(ValueError):
                    prepare_transaction(raw, spec, self.secret, self.archives, [bad, evidence[1]])
            with self.assertRaises(ValueError):
                prepare_transaction(result, spec, self.secret, self.archives, evidence)
        with patch("package_a_transaction.mandatory_category_blocks", return_value={evidence[0]["url_sha256"]}):
            with self.assertRaises(ValueError):
                prepare_transaction(raw, spec, self.secret, self.archives, evidence)

    def test_owner_scope_and_exact_delete_without_legacy_archives(self):
        from block2_owner_integration import parse_command
        from block2_archive_proposal import exclusion_index
        from playlist_parts_manager import split_records
        raw=self.raw
        spec=parse_command('"A" kategorisinin 1. sırasındaki kanalı sil',checksum(raw))
        good=[candidate("https://example.invalid/"+x) for x in ("1","2","3","4")]
        with patch("package_a_transaction.mandatory_category_blocks",return_value=set()):
            with self.assertRaises(ValueError):
                prepare_transaction(raw,spec,self.secret,{},good[1:])
            for bad in (dict(good[0],origin="US"),dict(good[0],encryption_status="ENCRYPTED"),dict(good[0],encryption_evidence_verified=False)):
                with self.assertRaises(ValueError):
                    prepare_transaction(raw,spec,self.secret,{},[bad]+good[1:])
            result,parts,manifest,updated=prepare_transaction(raw,spec,self.secret,{},good)
            self.assertEqual(len(split_records(result)[1]),3)
            self.assertIn(good[0]["url_sha256"],exclusion_index(updated["deleted"],self.secret))
            self.assertEqual(split_records(result)[1][-1],split_records(raw)[1][-1])
        with patch("package_a_transaction.mandatory_category_blocks",return_value={good[0]["url_sha256"]}):
            with self.assertRaises(ValueError):
                prepare_transaction(raw,spec,self.secret,{},good)


    def test_archive_write_interruption_rolls_back_whole_private_bundle(self):
        from v2.secure_archive import atomic_write, decrypt
        spec=self.spec(self.raw,"delete",positions=[1],reason="OWNER_DELETED")
        urls=["https://example.invalid/"+x for x in ("1","2","3","4")]
        observations=[candidate(u) for u in urls]
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"proposal"
            def fail_archive(path,data):
                if path.name=="deleted.enc":
                    raise OSError("fixture disk interruption")
                atomic_write(path,data)
            with patch("package_a_transaction.mandatory_category_blocks",return_value=set()), \
                 patch("v2.production_payload_bundle.atomic_write",side_effect=fail_archive):
                with self.assertRaisesRegex(OSError,"fixture disk interruption"):
                    materialize_transaction(self.raw,spec,self.secret,self.archives,out,observations)
            self.assertFalse(out.exists())
            self.assertEqual(list(Path(tmp).iterdir()),[])
            with patch("package_a_transaction.mandatory_category_blocks",return_value=set()):
                report=materialize_transaction(self.raw,spec,self.secret,self.archives,out,observations)
            self.assertFalse(report["published"])
            self.assertNotEqual(decrypt((out/"deleted.enc").read_bytes(),self.secret),decrypt(self.archives["deleted"],self.secret))
            self.assertEqual(report["records_after"],report["records_before"]-1)
