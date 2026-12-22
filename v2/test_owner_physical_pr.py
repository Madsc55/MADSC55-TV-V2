import json
import tempfile
import unittest
from v2.test_owner_package5_isolated_acceptance import Package5IsolatedAcceptance
from pathlib import Path
from unittest.mock import Mock, patch
from v2.owner_physical_pr import build_proposal, verify_payloads, verify_live, git_blob, PLAYLIST, PARTS, AUTH, REPO, LEDGERS, proposed_tree, publish, preflight_proposal
from v2.playlist_parts_manager import checksum
from v2.test_block3_turkic_admission import candidate

class OwnerPhysicalPRTests(unittest.TestCase):
    def test_move_refuses_exact_copies_before_writing_and_counts_all_categories(self):
        from v2.block2_owner_integration import parse_command
        from v2.owner_exact_move import exact_move_plan

        def row(group, name="One", selector=1):
            return (f'#EXTINF:-1 group-title="{group}",{name}\n'
                    f'#EXTVLCOPT:program={selector}\nhttps://example.invalid/shared\n').encode()
        raw = (b"#EXTM3U\n" + row("ÇOCUK (2)") + row("ÇOCUK (2)", name="Other")
               + row("YEDEKLER (1)", selector=2) + row("TÜRK ARŞİVİ (1)")
               + row("ULUSAL-HEPSİ (1)"))
        command = '"ÇOCUK" kategorisinin 1. sırasındaki kanalı "TÜRK ARŞİVİ" kategorisinin sonuna taşı'
        spec = parse_command(command, checksum(raw))
        result = exact_move_plan(raw, spec)
        self.assertEqual(result["exact_occurrences_by_category"],
                         {"ÇOCUK": 1, "TÜRK ARŞİVİ": 1, "ULUSAL-HEPSİ": 1})
        self.assertEqual(result["existing_target_copies"], 1)
        self.assertEqual(result["extra_records_requiring_separate_exact_removal"], 2)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "proposal"
            with self.assertRaisesRegex(ValueError, "would leave 2 extra copies"):
                build_proposal(raw, command, checksum(raw), b"locked", [], {}, "", out)
            self.assertFalse(out.exists())

    def test_move_plan_rejects_stale_snapshot_and_preserves_playback_variants(self):
        from v2.owner_exact_move import exact_move_plan, require_unique_move
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="A (2)",Channel\n'
               b'#EXTVLCOPT:program=1\nhttps://example.invalid/shared\n'
               b'#EXTINF:-1 group-title="A (2)",Channel HD\n'
               b'#EXTVLCOPT:program=1\nhttps://example.invalid/shared\n'
               b'#EXTINF:-1 group-title="B (1)",Channel\n'
               b'#EXTVLCOPT:program=2\nhttps://example.invalid/shared\n')
        spec = {"action": "move", "source": "A", "target": "B",
                "channels": [{"position": 1}], "expected_sha256": checksum(raw)}
        self.assertEqual(require_unique_move(raw, spec)["exact_occurrences_by_category"], {"A": 1})
        with self.assertRaisesRegex(ValueError, "Unbound"):
            exact_move_plan(raw, dict(spec, expected_sha256="0" * 64))

    def test_physical_command_and_live_readback_contract(self):
        raw=('#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.invalid/1\n'
             '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/2\n').encode()
        # Explicit fixture metadata edit; no real foreign channel is probed.
        evidence=[candidate("https://example.invalid/1")]
        command='"HABER" kategorisinin 1. sırasındaki kanalın adını "New" olarak değiştir'
        with tempfile.TemporaryDirectory() as tmp, patch("v2.owner_physical_pr.mandatory_category_blocks",return_value=set()), patch("v2.package_a_transaction.mandatory_category_blocks",return_value=set()):
            out=Path(tmp)/"proposal"
            files=build_proposal(raw,command,checksum(raw),b"fixture",evidence,{},"",out)
            self.assertIn(b",New\n",files[PLAYLIST])
            self.assertEqual(raw.splitlines()[-2:],files[PLAYLIST].splitlines()[-2:])
            self.assertEqual((out/PLAYLIST).read_bytes(),files[PLAYLIST])
            result=verify_payloads(files,checksum(raw))
            c=Mock()
            c.repo.return_value={"head":{"sha":"head","repo":{"full_name":REPO}},"base":{"ref":"main","sha":"base"},"user":{"login":"Madsc55"}}
            c.commit.side_effect=lambda sha: {"tree":{"sha":sha+"tree"},"parents":[{"sha":"base"}] if sha=="head" else []}
            # Include an archive and an obsolete part in the expected tree transition.
            archive = LEDGERS["categories"]
            files[archive] = b"encrypted-fixture"
            blobs = {git_blob(v): v for v in files.values()}
            blobs[git_blob(raw)] = raw
            base_tree = {PLAYLIST: (git_blob(raw), "100644"),
                         PARTS + "0099.m3u": (git_blob(b"obsolete"), "100644")}
            live_tree = proposed_tree(base_tree, files)
            c.tree.side_effect = lambda sha: base_tree if sha == "basetree" else live_tree
            c.blob.side_effect = blobs.__getitem__
            self.assertEqual(verify_live(c, 1, "head", "base", checksum(raw), files)["result_sha256"], result)

            for path, entry in (
                (archive, None),
                (archive, (git_blob(b"different"), "100644")),
                (AUTH, (git_blob(b"changed receipt"), "100644")),
                (PLAYLIST, (git_blob(files[PLAYLIST]), "120000")),
                (PARTS + "0099.m3u", base_tree[PARTS + "0099.m3u"]),
            ):
                with self.subTest(path=path, entry=entry):
                    live_tree = proposed_tree(base_tree, files)
                    if entry is None:
                        live_tree.pop(path)
                    else:
                        live_tree[path] = entry
                    with self.assertRaisesRegex(ValueError, "Live tree differs"):
                        verify_live(c, 1, "head", "base", checksum(raw), files)

            c.repo.return_value["head"]["sha"] = "wrong"
            with self.assertRaisesRegex(ValueError, "Live PR identity mismatch"):
                verify_live(c, 1, "head", "base", checksum(raw), files)
            broken=dict(files)
            part=next(p for p in files if p.endswith(".m3u"))
            broken[part]+=b"corrupt"
            with self.assertRaises(ValueError):
                verify_payloads(broken,checksum(raw))
            broken = dict(files)
            manifest_path = PARTS + "manifest.json"
            mislabeled = json.loads(broken[manifest_path])
            mislabeled["entries"][0]["group"] = "UNRELATED"
            broken[manifest_path] = json.dumps(mislabeled).encode()
            with self.assertRaisesRegex(ValueError, "Physical part category mismatch"):
                verify_payloads(broken, checksum(raw))

    def test_move_receipt_lists_only_selected_occurrence_not_counter_updates(self):
        raw = ('#EXTM3U\n#EXTINF:-1 group-title="HABER (2)",One\nhttps://example.invalid/1\n'
               '#EXTINF:-1 group-title="HABER (2)",Two\nhttps://example.invalid/2\n'
               '#EXTINF:-1 group-title="YEDEKLER (1)",Other\nhttps://example.invalid/3\n').encode()
        evidence = [candidate(f"https://example.invalid/{i}") for i in range(1, 4)]
        command = '"One" kanalını "YEDEKLER" kategorisinin başına taşı'
        with (tempfile.TemporaryDirectory() as tmp,
              patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()),
              patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set())):
            files = build_proposal(raw, command, checksum(raw), b"fixture", evidence, {}, "",
                                   Path(tmp) / "proposal")
            manifest = json.loads(files[AUTH])
            self.assertEqual(manifest["channels"], ["One"])
            self.assertEqual(manifest["operation"], "move")
            self.assertIn(b'group-title="HABER (1)",Two', files[PLAYLIST])
            self.assertIn(b'group-title="YEDEKLER (2)",Other', files[PLAYLIST])
            self.assertEqual(verify_payloads(files, checksum(raw)), manifest["result_sha256"])


    def test_ordinal_move_leaves_the_other_record_with_the_same_url(self):
        from v2.playlist_parts_manager import split_records

        raw = ('#EXTM3U\n#EXTINF:-1 group-title="HABER (2)",Birinci\nhttps://example.invalid/shared\n'
               '#EXTINF:-1 group-title="HABER (2)",İkinci\nhttps://example.invalid/shared\n'
               '#EXTINF:-1 group-title="YEDEKLER (1)",Yedek\nhttps://example.invalid/backup\n'
               '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/foreign\n').encode()
        evidence = [candidate(f"https://example.invalid/{suffix}") for suffix in ("shared", "backup")]
        command = '"HABER" kategorisinin 2. sırasındaki kanalı "YEDEKLER" kategorisinin başına taşı'
        with (tempfile.TemporaryDirectory() as tmp,
              patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()),
              patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set())):
            files = build_proposal(raw, command, checksum(raw), b"locked", evidence, {}, "",
                                   Path(tmp) / "proposal")
            receipt = json.loads(files[AUTH])
            self.assertEqual((receipt["operation"], receipt["channels"]), ("move", ["İkinci"]))
            before = split_records(raw)[1]
            after = split_records(files[PLAYLIST])[1]
            self.assertEqual(after[0], before[0].replace(b"HABER (2)", b"HABER (1)"))
            self.assertEqual(after[1], before[1].replace(b"HABER (2)", b"YEDEKLER (2)"))
            self.assertEqual(after[2], before[2].replace(b"YEDEKLER (1)", b"YEDEKLER (2)"))
            self.assertEqual(after[3], before[3])
            self.assertEqual(verify_payloads(files, checksum(raw)), receipt["result_sha256"])

    def test_category_swap_materializes_with_protected_records_untouched(self):
        from v2.playlist_parts_manager import split_records

        raw = ('#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",Haber\nhttps://example.invalid/news\n'
               '#EXTINF:-1 group-title="SPOR (2)",Spor 1\nhttps://example.invalid/sport1\n'
               '#EXTINF:-1 group-title="SPOR (2)",Spor 2\nhttps://example.invalid/sport2\n'
               '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/foreign\n').encode()
        evidence = [candidate(f"https://example.invalid/{suffix}") for suffix in ("news", "sport1", "sport2")]
        command = '"HABER" ve "SPOR" kategorilerinin yerini değiştir'
        with (tempfile.TemporaryDirectory() as tmp,
              patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()),
              patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set())):
            files = build_proposal(raw, command, checksum(raw), b"locked", evidence, {}, "",
                                   Path(tmp) / "proposal")
            header, old = split_records(raw)
            self.assertEqual(files[PLAYLIST], header + b"".join([old[1], old[2], old[0], old[3]]))
            receipt = json.loads(files[AUTH])
            self.assertEqual((receipt["operation"], receipt["request"]), ("reorder", command))
            self.assertEqual(receipt["channels"], ["SPOR", "HABER", "YABANCI ARŞİVİ"])
            self.assertEqual(verify_payloads(files, checksum(raw)), receipt["result_sha256"])
            for index, (text, rows) in enumerate((
                ('"HABER" ve "YABANCI ARŞİVİ" kategorilerinin yerini değiştir', evidence),
                (command, evidence[:-1]),
            )):
                with self.subTest(text=text, evidence=len(rows)):
                    out = Path(tmp) / f"rejected-{index}"
                    with self.assertRaisesRegex(ValueError, "protected or unverified"):
                        build_proposal(raw, text, checksum(raw), b"locked", rows, {}, "", out)
                    self.assertFalse(out.exists())

    def test_category_swap_rejects_unterminated_record_before_output(self):
        raw = ('#EXTM3U\r\n#EXTINF:-1 group-title="HABER (1)",Haber\r\nhttps://example.invalid/news\r\n'
               '#EXTINF:-1 group-title="SPOR (1)",Spor\r\nhttps://example.invalid/sport').encode()
        evidence = [candidate(f"https://example.invalid/{suffix}") for suffix in ("news", "sport")]
        command = '"HABER" ve "SPOR" kategorilerinin yerini değiştir'
        with (tempfile.TemporaryDirectory() as tmp,
              patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()),
              patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set())):
            out = Path(tmp) / "rejected"
            with self.assertRaisesRegex(ValueError, "merge or split playlist records"):
                build_proposal(raw, command, checksum(raw), b"locked", evidence, {}, "", out)
            self.assertFalse(out.exists())

    def test_add_after_unterminated_record_is_rejected_before_output(self):
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",Haber\nhttps://example.invalid/news\n'
               b'#EXTINF:-1 group-title="YEDEKLER (1)",Backup\nhttps://example.invalid/backup')
        evidence = [candidate(f"https://example.invalid/{suffix}") for suffix in ("backup", "new")]
        command = ('"New" kanalını "https://example.invalid/new" adresiyle ve '
                   '"https://images.example.invalid/new.png" logosuyla "YEDEKLER" kategorisine ekle')
        with (tempfile.TemporaryDirectory() as tmp,
              patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()),
              patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set()),
              patch("v2.package4_owner_metadata.require_original_logo", return_value="https://images.example.invalid/new.png") as original_logo):
            out = Path(tmp) / "rejected"
            with self.assertRaisesRegex(ValueError, "merge or split playlist records"):
                build_proposal(raw, command, checksum(raw), b"locked", evidence, {}, "", out)
            self.assertFalse(out.exists())
            original_logo.assert_called_once_with("https://example.invalid/new","https://images.example.invalid/new.png",evidence)

    def test_add_requires_logo_and_binds_exact_channel_in_both_categories(self):
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.invalid/1\n'
               b'#EXTINF:-1 group-title="YEDEKLER (1)",Existing\nhttps://example.invalid/2\n')
        address = "https://example.invalid/new"
        logo = "https://images.example.invalid/new.png"
        evidence = [candidate(url) for url in (address, "https://example.invalid/2")]
        header = f'"New" kanalını "{address}" adresiyle '
        with (tempfile.TemporaryDirectory() as tmp,
              patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()),
              patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set()),
              patch("v2.package4_owner_metadata.require_original_logo", return_value="https://images.example.invalid/new.png") as original_logo):
            for i, target in enumerate(('"YEDEKLER"', 'yeni "TÜRK TEST"')):
                with self.subTest(target=target):
                    command = header + f've "{logo}" logosuyla {target} kategorisine ekle'
                    out = Path(tmp) / str(i)
                    files = build_proposal(raw, command, checksum(raw), b"locked", evidence, {}, "", out)
                    playlist = (out / PLAYLIST).read_bytes()
                    self.assertIn(f'tvg-logo="{logo}",NEW\n{address}\n'.encode(), playlist)
                    self.assertIn(raw.splitlines()[1], playlist)
                    receipt = json.loads(files[AUTH])
                    self.assertEqual((receipt["operation"], receipt["channels"]), ("add", ["NEW"]))
                    self.assertEqual(verify_payloads(files, checksum(raw)), checksum(playlist))
            self.assertEqual(original_logo.call_count,2)
            original_logo.assert_called_with(address,logo,evidence)
            original_logo.side_effect=ValueError("Original publisher logo evidence required")
            rejected=Path(tmp)/"unverified"
            with self.assertRaisesRegex(ValueError,"Original publisher logo evidence required"):
                build_proposal(raw,header+f've "{logo}" logosuyla "YEDEKLER" kategorisine ekle',checksum(raw),b"locked",evidence,{},"",rejected)
            self.assertFalse(rejected.exists())
            bad = Path(tmp) / "missing"
            for logo_clause in ("", 've "http://images.example.invalid/logo" logosuyla '):
                command = header + logo_clause + '"YEDEKLER" kategorisine ekle'
                with self.assertRaisesRegex(ValueError, "HTTPS logo"):
                    build_proposal(raw, command, checksum(raw), b"locked", evidence, {}, "", bad)
                self.assertFalse(bad.exists())

    def test_delete_receipt_and_encrypted_archive_bind_only_the_selected_occurrence(self):
        import base64
        from v2.playlist_parts_manager import split_records
        from v2.secure_archive import decrypt
        raw = ('#EXTM3U\n#EXTINF:-1 group-title="HABER (2)",One\nhttps://example.invalid/1\n'
               '#EXTINF:-1 group-title="HABER (2)",Two\nhttps://example.invalid/2\n'
               '#EXTINF:-1 group-title="YABANCI ARŞİVİ",Foreign\nhttps://example.invalid/9\n').encode()
        evidence = [candidate(f"https://example.invalid/{i}") for i in (1, 2)]
        command = '"HABER" kategorisinin 1. sırasındaki kanalı sil'
        secret = "fixture-only-secret-2026"
        with (tempfile.TemporaryDirectory() as tmp,
              patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()),
              patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set())):
            files = build_proposal(raw, command, checksum(raw), b"locked", evidence, {}, secret,
                                   Path(tmp) / "deletion")
            receipt = json.loads(files[AUTH])
            self.assertEqual((receipt["operation"], receipt["channels"]), ("remove", ["One"]))
            self.assertEqual(verify_payloads(files, checksum(raw)), receipt["result_sha256"])
            records = split_records(files[PLAYLIST])[1]
            self.assertIn(b'group-title="HABER (1)",Two', records[0])
            self.assertEqual(records[1], split_records(raw)[1][-1])
            archive = json.loads(decrypt(files[LEDGERS["deleted"]], secret))
            [(archive_key, entry)] = archive["entries"].items()
            self.assertEqual(archive_key, checksum(raw) + ":1")
            original = split_records(raw)[1][0]
            self.assertEqual(base64.b64decode(entry["record_b64"]), original)
            self.assertEqual(entry["record_sha256"], checksum(original))

    def test_verified_url_edit_cannot_reuse_another_record_address(self):
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.invalid/1\n'
               b'#EXTINF:-1 group-title="YEDEKLER (1)",Two\nhttps://example.invalid/2\n')
        rows = [candidate(f"https://example.invalid/{i}") for i in (1, 2)]
        command = '"HABER" kategorisinin 1. sırasındaki kanalın URL adresini "https://example.invalid/2" olarak değiştir'
        with (tempfile.TemporaryDirectory() as tmp,
              patch("v2.owner_physical_pr.mandatory_category_blocks", return_value=set()),
              patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set())):
            out = Path(tmp) / "proposal"
            with self.assertRaisesRegex(ValueError, "belongs to another record"):
                build_proposal(raw, command, checksum(raw), b"locked", rows, {}, "", out)
            self.assertFalse(out.exists())

    def test_distinct_healthy_url_is_not_same_channel_identity_proof(self):
        raw=(b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.invalid/1\n'
             b'#EXTINF:-1 group-title="YEDEKLER (1)",Two\nhttps://example.invalid/2\n')
        rows=[candidate("https://example.invalid/1"),candidate("https://example.invalid/new")]
        text='"HABER" kategorisinin 1. sırasındaki kanalın URL adresini "https://example.invalid/new" olarak değiştir'
        with tempfile.TemporaryDirectory() as tmp, patch("v2.package_a_transaction.mandatory_category_blocks",return_value=set()):
            out=Path(tmp)/"proposal"
            with self.assertRaisesRegex(ValueError,"signed same-channel"):
                build_proposal(raw,text,checksum(raw),b"fixture",rows,{},"",out)
            self.assertFalse(out.exists())

    def test_exact_owner_admission_reads_sealed_decisions_and_backup(self):
        from v2.owner_physical_pr import verify_new_owner_address
        from v2.package8_repository_inputs import NAMES,DIRECTORY
        from v2.secure_archive import encrypt
        from v2.dedup_archive import SCHEMA
        from v2.shared_url_identity import url_hashes
        secret="fixture-admission-key-2026"
        removed="https://example.invalid/retired"
        decision=next(iter(url_hashes(removed)))
        docs=[{"schema":1,"entries":{}},{"schema":SCHEMA,"entries":{}},
              {"schema":"MADSC55-COMMON-DECISIONS-1","decisions":{decision:"REJECT"}}]
        sealed={name:encrypt(json.dumps(doc).encode(),secret) for name,doc in zip(NAMES,docs)}
        files={str(DIRECTORY/(name+".enc")):data for name,data in sealed.items()}
        files[str(DIRECTORY/"manifest.json")]=json.dumps({"schema":1,"sha256":{n:checksum(b) for n,b in sealed.items()}}).encode()
        files["YEDEKLER_PLAYLISTESI.m3u8"]=(b'#EXTM3U\n#EXTINF:-1 group-title="YEDEKLER",Backup\nhttps://example.invalid/backup\n')
        inventory={name:(git_blob(data),"100644") for name,data in files.items()}
        client=Mock();client.blob.side_effect={git_blob(data):data for data in files.values()}.__getitem__
        self.assertEqual(verify_new_owner_address(client,inventory,"https://example.invalid/new",secret),
                         {"sealed_exclusions_verified":True,"backup_inventory_verified":True})
        for address in (removed,"https://EXAMPLE.INVALID:443/backup"):
            with self.assertRaisesRegex(ValueError,"duplicate backup|previously rejected"):
                verify_new_owner_address(client,inventory,address,secret)
        for missing in ("YEDEKLER_PLAYLISTESI.m3u8",str(DIRECTORY/(NAMES[2]+".enc"))):
            incomplete=dict(inventory);del incomplete[missing]
            with self.assertRaises(ValueError):
                verify_new_owner_address(client,incomplete,"https://example.invalid/new",secret)

    def test_physical_owner_command_does_not_change_epg_identity(self):
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)" tvg-id="old",One\nhttps://example.invalid/1\n'
               b'#EXTINF:-1 group-title="YEDEKLER (1)",Two\nhttps://example.invalid/2\n')
        command = '"HABER" kategorisinin 1. sırasındaki kanalın EPG kimliğini "new" olarak değiştir'
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "proposal"
            with self.assertRaisesRegex(ValueError, "EPG/TVG-ID"):
                build_proposal(raw, command, checksum(raw), b"locked", [], {}, "", out)
            self.assertFalse(out.exists())

    def test_setup_first_release_is_required_before_any_publication(self):
        raw=b"fixture base playlist"
        state={"owner_scope_20261222":{"setup_only":True,"channel_testing_on_hold":True},
               "owner_nine_step_plan_20261223":{"physical_channel_writes_enabled":False}}
        data=json.dumps(state).encode()
        client=Mock();client.blob.return_value=data
        paths={"v2/tasks/state.json":(git_blob(data),"100644")}
        with patch("v2.owner_physical_pr.load_base",return_value=("base","tree",paths,raw)), \
             patch("v2.owner_physical_pr.build_proposal") as build:
            with self.assertRaisesRegex(ValueError,"setup-first hold"):
                publish(client,"fixture",checksum(raw),b"locked",[],"",Path("unused"))
            build.assert_not_called()
            client.put_blob.assert_not_called()
            client.repo.assert_not_called()

    def test_publish_rejects_unexpected_tree_before_creating_branch_or_pr(self):
        raw = b"fixture base playlist"
        payloads = {PLAYLIST: b"fixture proposed playlist"}
        base_tree = {PLAYLIST: (git_blob(raw), "100644")}
        client = Mock()
        client.head.return_value = "base"
        client.put_blob.side_effect = git_blob
        client.repo.return_value = {"sha": "created-tree"}
        client.tree.return_value = {
            **proposed_tree(base_tree, payloads),
            "unexpected": (git_blob(b"unexpected"), "100644"),
        }
        with (patch("v2.owner_physical_pr.load_base", return_value=("base", "tree", base_tree, raw)),
              patch("v2.owner_physical_pr.build_proposal", return_value=payloads),
              patch("v2.owner_physical_pr.require_exact_owner_release"),
              patch("v2.owner_physical_pr.preflight_proposal")):
            with self.assertRaisesRegex(ValueError, "Created tree differs"):
                publish(client, "fixture", checksum(raw), b"locked", [], "", Path("unused"))
        self.assertEqual([call.args[:2] for call in client.repo.call_args_list],
                         [("POST", "git/trees")])

    def test_check_only_and_rejected_preflight_never_write_to_github(self):
        raw = b"fixture base playlist"
        payloads = {PLAYLIST: b"fixture proposed playlist"}
        client = Mock()
        for only, failure in ((True, False), (False, True)):
            with (self.subTest(check_only=only),
                  patch("v2.owner_physical_pr.load_base", return_value=("base", "tree", {}, raw)),
                  patch("v2.owner_physical_pr.build_proposal", return_value=payloads),
                  patch("v2.owner_physical_pr.require_exact_owner_release"),
                  patch("v2.owner_physical_pr.preflight_proposal",
                        side_effect=ValueError("unchanged gate rejected") if failure else None) as preflight):
                if failure:
                    with self.assertRaisesRegex(ValueError, "unchanged gate rejected"):
                        publish(client, "fixture", checksum(raw), b"locked", [], "", Path("unused"))
                else:
                    report = publish(client, "fixture", checksum(raw), b"locked", [], "",
                                     Path("unused"), check_only=True)
                    self.assertEqual(report["status"], "LOCAL_PREFLIGHT_PASS")
                    self.assertFalse(report["published"])
                preflight.assert_called_once_with("base", checksum(raw), payloads)
                client.repo.assert_not_called()
                client.put_blob.assert_not_called()

    def test_gate_executes_from_the_pinned_base_without_modifying_checkout(self):
        import subprocess
        from v2.channel_command_engine import parts_for

        raw = b'#EXTM3U\n#EXTINF:-1 group-title="A",One\nhttps://example.invalid/1\n'
        good = raw.replace(b'group-title="A"', b'group-title="B"')
        bad = good.replace(b",One", b",Different")

        def package(result):
            parts, manifest = parts_for(result, checksum(raw))
            return {PLAYLIST: result, AUTH: json.dumps(dict(base_sha256=checksum(raw),
                                                            result_sha256=checksum(result))).encode(),
                    PARTS + "manifest.json": json.dumps(manifest).encode(),
                    **{PARTS + name: data for name, data in parts.items()}}

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q", tmp], check=True)
            (root / PLAYLIST).write_bytes(raw)
            (root / "v2").mkdir()
            (root / "v2/main_actions_security_gate.py").write_text(
                'import json, pathlib, subprocess\n'
                f'p = pathlib.Path({PLAYLIST!r})\n'
                'base = subprocess.check_output(["git", "show", "origin/main:" + str(p)])\n'
                'good = p.read_bytes() == base.replace(b\'group-title="A"\', b\'group-title="B"\')\n'
                'print(json.dumps({"status":"MAIN_WORKFLOW_FILE_LOCK_PASS" if good else "FAIL", '
                '"errors":{} if good else {"PLAYLIST":["fixture"]}}))\n'
                'raise SystemExit(0 if good else 1)\n')
            def git(*args):
                return subprocess.check_output(["git", "-C", tmp, *args])
            git("add", ".")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "base")
            sha = git("rev-parse", "HEAD").decode().strip()
            (root / "v2/main_actions_security_gate.py").write_text("raise RuntimeError('dirty checkout')\n")
            preflight_proposal(sha, checksum(raw), package(good), repo_root=root)
            with self.assertRaisesRegex(ValueError, "rejected the local proposal"):
                preflight_proposal(sha, checksum(raw), package(bad), repo_root=root)
            self.assertEqual((root / PLAYLIST).read_bytes(), raw)
            self.assertTrue((root / "v2/main_actions_security_gate.py").read_text().startswith("raise RuntimeError"))

    def test_missing_inventory_and_foreign_rejected_before_output(self):
        raw=('#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.invalid/1\n'
             '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/2\n').encode()
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"proposal"
            command='"HABER" kategorisinin 1. sırasındaki kanalın adını "New" olarak değiştir'
            with self.assertRaises(ValueError):
                build_proposal(raw,command,checksum(raw),None,[],{},"",out)
            self.assertFalse(out.exists())
            with patch("v2.package_a_transaction.mandatory_category_blocks",return_value=set()):
                with self.assertRaises(ValueError):
                    build_proposal(raw,'"YABANCI ARŞİVİ" kategorisinin 1. sırasındaki kanalın adını "New" olarak değiştir',checksum(raw),b"fixture",[candidate("https://example.invalid/2")],{},"",out)
            self.assertFalse(out.exists())




    def test_owner_proposal_interruption_preserves_no_partial_output(self):
        from v2.secure_archive import atomic_write
        raw=('#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.invalid/1\n'
             '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/2\n').encode()
        evidence=[candidate("https://example.invalid/1")]
        command='"HABER" kategorisinin 1. sırasındaki kanalın adını "New" olarak değiştir'
        with tempfile.TemporaryDirectory() as tmp, patch("v2.owner_physical_pr.mandatory_category_blocks",return_value=set()), patch("v2.package_a_transaction.mandatory_category_blocks",return_value=set()):
            out=Path(tmp)/"proposal"
            calls=[]
            def interrupt(path,data):
                calls.append(path)
                if len(calls)==2:
                    raise OSError("fixture disk interruption")
                atomic_write(path,data)
            with patch("v2.production_payload_bundle.atomic_write",side_effect=interrupt):
                with self.assertRaisesRegex(OSError,"fixture disk interruption"):
                    build_proposal(raw,command,checksum(raw),b"fixture",evidence,{},"",out)
            self.assertEqual(list(Path(tmp).iterdir()),[])
            files=build_proposal(raw,command,checksum(raw),b"fixture",evidence,{},"",out)
            self.assertEqual((out/PLAYLIST).read_bytes(),files[PLAYLIST])

class CurrentSnapshotOwnerHoldTests(unittest.TestCase):
    """Actual checkout is read-only; no real channel evidence is fabricated."""
    def test_current_snapshot_rejects_unverified_owner_operations(self):
        import subprocess
        from v2.playlist_parts_manager import ROOT, split_records
        from v2.channel_command_engine import grouped, record_url
        from v2.package_a_transaction import mandatory_category_blocks, protected_group
        from v2.full_autonomous_pipeline import HISTORICAL_MANIFEST_SHA256
        from v2.shared_url_identity import url_hashes
        from v2.package4_owner_metadata import prepare_bound_chat_command
        raw=(ROOT/PLAYLIST).read_bytes()
        digest=checksum(raw)
        paths=subprocess.check_output(["git","ls-files","-z","--","*.json"],cwd=ROOT).decode().split("\0")
        locked=next((data for p in paths if p and (data:=(ROOT/p).read_bytes()) and checksum(data)==HISTORICAL_MANIFEST_SHA256),None)
        # The private pinned inventory is not necessarily present in offline CI.
        # Its absence must reject commands, never substitute an empty blocklist.
        if locked is None:
            with self.assertRaisesRegex(ValueError,"Missing or invalid pinned 685 exclusion inventory"):
                mandatory_category_blocks(locked)
            blocked=None
        else:
            blocked=mandatory_category_blocks(locked)
        _,buckets,labels=grouped(raw)
        active=next(g for g in buckets if len(buckets[g])>=2 and not protected_group(labels[g]))
        foreign=next(g for g in buckets if "YABANCI" in labels[g].upper())
        a=labels[active]
        f=labels[foreign]
        commands=[
            f'"{a}" kategorisinin 1. sırasındaki kanalı "{f}" kategorisinin sonuna taşı',
            f'"{a}" kategorisinin 1. sırasındaki kanalı sil',
            '"Fixture" kanalını "https://example.invalid/item38-new" adresiyle ve "https://example.invalid/logo.png" logosuyla yeni "ITEM38 FIXTURE" kategorisine ekle',
            f'"{a}" kategorisinin 1. sırasındaki kanalın adını "Fixture" olarak değiştir',
            f'"{a}" kategorisinin 1. sırasındaki kanalın URL adresini "https://example.invalid/item38-new" olarak değiştir',
            f'"{a}" kategorisinin 1. sırasındaki kanalın logosunu "https://example.invalid/logo.png" olarak değiştir',
            f'"{a}" kategorisinin 2. sırasındaki kanalı 1. sıraya taşı',
            f'"{a}" kategorisinin 1. sırasından 2. sırasına kadar olan kanalları "{f}" kategorisinin sonuna taşı',
            f'"{a}" kategorisini gizle',
            f'"{f}" kategorisini geri yükle',
            f'"{f}" kategorisinin 1. sırasındaki kanalın adını "Fixture" olarak değiştir',
            'hepsini sil',
        ]
        client=Mock()
        with tempfile.TemporaryDirectory() as tmp, patch("socket.socket.connect",side_effect=AssertionError("Network forbidden")), patch("socket.getaddrinfo",side_effect=AssertionError("Network forbidden")):
            for i,command in enumerate(commands):
                with self.subTest(operation=i):
                    output=Path(tmp)/str(i)
                    with self.assertRaises(ValueError):
                        build_proposal(raw,command,digest,locked,[],{},"",output)
                    self.assertFalse(output.exists())
            with self.assertRaises(ValueError):
                prepare_bound_chat_command(client,commands[3],digest,locked,[],"",Path(tmp)/"unauthorized",submit=True)
            self.assertEqual(client.mock_calls,[])
        # Verify byte conservation for all original occurrences, including protected records.
        after=(ROOT/PLAYLIST).read_bytes()
        self.assertEqual(after,raw)
        if blocked is not None:
            self.assertEqual([r for r in split_records(after)[1] if url_hashes(record_url(r)) & blocked],
                             [r for r in split_records(raw)[1] if url_hashes(record_url(r)) & blocked])



class OwnerCLIReadbackTests(unittest.TestCase):
    def test_check_only_reads_operator_files_and_materializes_a_local_proposal(self):
        import contextlib
        import io
        import os
        import sys
        from v2 import owner_physical_pr as cli

        raw = ('#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",One\nhttps://example.invalid/1\n'
               '#EXTINF:-1 group-title="YABANCI ARŞİVİ (1)",Foreign\nhttps://example.invalid/2\n').encode()
        digest = checksum(raw)
        client = Mock(spec=["head", "commit", "tree", "blob", "repo", "put_blob"])
        client.head.return_value = "1" * 40
        client.commit.return_value = {"tree": {"sha": "2" * 40}}
        client.tree.return_value = {PLAYLIST: (git_blob(raw), "100644")}
        client.blob.side_effect = lambda key: {git_blob(raw): raw}[key]
        client.repo.side_effect = AssertionError("Remote writes are outside check-only")
        client.put_blob.side_effect = AssertionError("Remote writes are outside check-only")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            command, locked, observation = (root / n for n in ("command.txt", "locked.bin", "verified.json"))
            command.write_text('"HABER" kategorisinin 1. sırasındaki kanalın adını "New" olarak değiştir\n',
                               encoding="utf-8")
            locked.write_bytes(b"fixture")
            observation.write_text(json.dumps([candidate("https://example.invalid/1")]), encoding="utf-8")
            output = root / "proposal"
            args = ["owner_physical_pr", "--command-file", str(command), "--expected-sha256", digest,
                    "--locked", str(locked), "--verified-scope", str(observation),
                    "--output", str(output), "--check-only"]
            # The existing pinned-base gate test separately exercises the gate subprocess.
            # Here the real CLI, input readers, build, and payload verifier are under test.
            def verify_local_payloads(base, expected, payloads):
                self.assertEqual((base, expected), ("1" * 40, digest))
                verify_payloads(payloads, digest)
                self.assertEqual(payloads[PLAYLIST], (output / PLAYLIST).read_bytes())

            with (patch.object(sys, "argv", args),
                  patch.dict(os.environ, {"V2_ARCHIVE_PASSPHRASE": "fixture-local-only"}),
                  patch.object(cli, "GitHubOwner", return_value=client),
                  patch.object(cli, "preflight_proposal", side_effect=verify_local_payloads) as gate,
                  patch.object(cli, "mandatory_category_blocks", return_value=set()),
                  patch("v2.package_a_transaction.mandatory_category_blocks", return_value=set()),
                  patch("socket.socket.connect", side_effect=AssertionError("Fixture forbids network")),
                  contextlib.redirect_stdout(io.StringIO()) as stdout):
                index = args.index("--expected-sha256") + 1
                args[index] = "0" * 64
                with self.assertRaisesRegex(ValueError, "Stale explicit owner command"):
                    cli.main()
                gate.assert_not_called()
                self.assertFalse(output.exists())
                self.assertEqual(stdout.getvalue(), "")
                args[index] = digest
                cli.main()
                gate.assert_called_once()
            proposed = (output / PLAYLIST).read_bytes()
            self.assertEqual(proposed, raw.replace(b",One\n", b",New\n"))
            self.assertEqual(json.loads(stdout.getvalue()), {
                "status": "LOCAL_PREFLIGHT_PASS", "base_sha256": digest,
                "result_sha256": checksum(proposed), "published": False,
            })
            client.repo.assert_not_called()
            client.put_blob.assert_not_called()


class MeasuredQuarantineProtectionTests(unittest.TestCase):
    """Regression: the pinned production inventory uses a count-suffixed title."""

    def proposal(self, label="⚠️ ÇALIŞMAYANLAR (139)", quarantine_count=139, changed_group=None):
        def row(group, name="Original"):
            return (f'#EXTINF:-1 group-title="{group}",{name}\n'
                    'https://example.invalid/stream\n').encode()

        active = [row("HABER (2401)")] * (18412 - 15872 - quarantine_count)
        foreign = [row("YABANCI ARŞİV (15872)")] * 15872
        quarantine = [row(label)] * quarantine_count
        records = active + quarantine + foreign
        edited = list(records)
        for i in range(441):
            edited[i] = records[i].replace(b",Original\n", b",Updated\n")
        if changed_group:
            # Keep the delta count exactly 441 so rejection must be due to
            # protected-record mutation, not a changed-record total mismatch.
            edited[440] = records[440]
            index = len(active) if changed_group == "quarantine" else len(active) + len(quarantine)
            edited[index] = records[index].replace(b",Original\n", b",Updated\n")
        receipt = {"operation": "owner_commands", "owner_override": True,
                   "command": {"commands": [{"action": "update_channel_meta",
                                             "metadata": {"name": "Updated"}}] * 441}}
        return (b"#EXTM3U\n" + b"".join(records),
                {PLAYLIST: b"#EXTM3U\n" + b"".join(edited),
                 AUTH: json.dumps(receipt).encode()})

    def test_count_suffixed_quarantine_accepts_unchanged_records(self):
        from v2.owner_physical_pr import verify_measured_delta
        verify_measured_delta(*self.proposal())

    def test_bare_quarantine_label_remains_protected(self):
        from v2.owner_physical_pr import verify_measured_delta
        verify_measured_delta(*self.proposal(label="⚠️ ÇALIŞMAYANLAR"))
        with self.assertRaisesRegex(ValueError, "Protected measured record changed"):
            verify_measured_delta(*self.proposal(label="⚠️ ÇALIŞMAYANLAR", changed_group="quarantine"))

    def test_count_suffixed_quarantine_mutation_is_rejected(self):
        from v2.owner_physical_pr import verify_measured_delta
        with self.assertRaisesRegex(ValueError, "Protected measured record changed"):
            verify_measured_delta(*self.proposal(changed_group="quarantine"))

    def test_foreign_mutation_still_rejected(self):
        from v2.owner_physical_pr import verify_measured_delta
        with self.assertRaisesRegex(ValueError, "Protected measured record changed"):
            verify_measured_delta(*self.proposal(changed_group="foreign"))

    def test_actual_count_not_label_controls_inventory(self):
        from v2.owner_physical_pr import verify_measured_delta
        with self.assertRaisesRegex(ValueError, "Measured artifact OWNER scope mismatch"):
            verify_measured_delta(*self.proposal(quarantine_count=138))

    def test_similar_category_cannot_satisfy_quarantine_inventory(self):
        from v2.owner_physical_pr import verify_measured_delta
        with self.assertRaisesRegex(ValueError, "Measured artifact OWNER scope mismatch"):
            verify_measured_delta(*self.proposal(label="⚠️ ÇALIŞMAYANLAR YEDEK (139)"))
