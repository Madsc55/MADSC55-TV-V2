import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from v2.owner_physical_pr import build_proposal, verify_payloads, verify_live, git_blob, PLAYLIST, PARTS, AUTH, REPO, LEDGERS, proposed_tree, publish
from v2.playlist_parts_manager import checksum
from v2.test_block3_turkic_admission import candidate

class OwnerPhysicalPRTests(unittest.TestCase):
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
              patch("v2.owner_physical_pr.build_proposal", return_value=payloads)):
            with self.assertRaisesRegex(ValueError, "Created tree differs"):
                publish(client, "fixture", checksum(raw), b"locked", [], "", Path("unused"))
        self.assertEqual([call.args[:2] for call in client.repo.call_args_list],
                         [("POST", "git/trees")])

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
