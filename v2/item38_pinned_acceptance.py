"""Pinned real exclusion check and isolated synthetic OWNER transformation matrix.
No live evidence is asserted; no publishing, channel I/O or repository writes.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from v2.owner_physical_pr import build_proposal, verify_payloads, PLAYLIST, LEDGERS
from v2.playlist_parts_manager import ROOT, checksum, split_records
from v2.package_a_transaction import mandatory_category_blocks
from v2.full_autonomous_pipeline import HISTORICAL_MANIFEST_SHA256
from v2.channel_command_engine import record_url
from v2.shared_url_identity import url_hashes
from v2.test_block3_turkic_admission import candidate


def real_snapshot_check(original, locked):
    """Exercise real-record command binding and fail-closed admission, offline.

    Existing playlist metadata is not independent AV evidence. Never fabricate
    observations or bypass the OWNER gate to make a positive test pass.
    """
    from collections import Counter
    from v2.channel_command_engine import grouped, record_url, record_name
    from v2.block2_owner_integration import parse_command, bind_exact_selectors
    from v2.package_a_transaction import protected_group
    from v2.approved_logo_fill import approved_entries
    from v2.mpts_program_evidence import record_program
    registry=approved_entries((ROOT/"v2/approved_logo_sources.json").read_bytes())
    approved={r["url_sha256"] for r in registry.values() if r["country"]=="TR"}
    blocked=mandatory_category_blocks(locked)
    _,buckets,labels=grouped(original)
    counts=Counter(record_url(r) for r in split_records(original)[1])
    tested=0
    with TemporaryDirectory() as tmp, patch("socket.socket.connect",side_effect=AssertionError("network forbidden")), patch("socket.getaddrinfo",side_effect=AssertionError("network forbidden")):
        for group,records in buckets.items():
            label=labels[group]
            if protected_group(label) or '"' in label:
                continue
            for pos,record in enumerate(records,1):
                url=record_url(record)
                if checksum(url.encode()) not in approved or counts[url]!=1 or url_hashes(url)&blocked or record_program(record) is not None:
                    continue
                from v2.playlist_parts_manager import logical
                command=f'"{logical(label)}" kategorisinin {pos}. sırasındaki kanalın adını "{record_name(record)}" olarak değiştir'
                spec=bind_exact_selectors(original,parse_command(command,checksum(original)))
                assert spec["expected_sha256"]==checksum(original)
                try:
                    build_proposal(original,command,checksum(original),locked,[],{},"isolated-only",Path(tmp)/str(tested))
                except ValueError as exc:
                    assert "Protected or unverified owner channel" in str(exc),str(exc)
                else:
                    raise AssertionError("Missing real AV evidence accepted")
                tested+=1
                if tested>=3:
                    break
            if tested>=3:
                break
        assert tested>0,"No eligible real Turkish registry record"
    assert (ROOT/PLAYLIST).read_bytes()==original
    print(json.dumps({"real_record_gate_checks":tested,"positive_live_acceptance":False,"published":False}))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--locked",type=Path,required=True)
    locked=parser.parse_args().locked.read_bytes()
    assert checksum(locked)==HISTORICAL_MANIFEST_SHA256
    queue=json.loads(locked)["retry_queue"]
    assert len(queue)==len({r["url_sha256"] for r in queue})==685
    blocked=mandatory_category_blocks(locked)
    original=(ROOT/PLAYLIST).read_bytes()
    real_snapshot_check(original, locked)
    protected=[r for r in split_records(original)[1] if url_hashes(record_url(r)) & blocked]
    # Preserve the actual snapshot as an immutable prefix. Append isolated test
    # categories only; use synthetic observations exclusively for fixture URLs.
    def row(group,name,i):
        return f'#EXTINF:-1 group-title="{group}",{name}\nhttps://example.invalid/item38/{i}\n'.encode()
    raw=original+(b"" if original.endswith(b"\n") else b"\n")
    raw+=row("ITEM38 A (3)","ONE",1)+row("ITEM38 A (3)","TWO",2)+row("ITEM38 A (3)","FOUR",6)+row("ITEM38 B (1)","THREE",3)
    evidence=[candidate(f"https://example.invalid/item38/{i}") for i in range(1,7)]
    logo="https://example.invalid/item38/logo.png"
    secret="item38-fixture-only"
    commands=[
      '"ITEM38 A" kategorisinin 1. sırasındaki kanalın adını "RENAMED" olarak değiştir',
      '"ITEM38 A" kategorisinin 1. sırasındaki kanalın URL adresini "https://example.invalid/item38/4" olarak değiştir',
      f'"ITEM38 A" kategorisinin 1. sırasındaki kanalın logosunu "{logo}" olarak değiştir',
      '"ITEM38 A" kategorisinin 2. sırasındaki kanalı 1. sıraya taşı',
      '"ITEM38 A" kategorisinin 1. sırasındaki kanalı "ITEM38 B" kategorisinin sonuna taşı',
      '"ITEM38 A" kategorisinin 1. sırasındaki kanalı sil',
      f'"NEW" kanalını "https://example.invalid/item38/5" adresiyle ve "{logo}" logosuyla yeni "ITEM38 C" kategorisine ekle',
      '"ITEM38 B" kategorisinin 1. sırasından 2. sırasına kadar olan kanalları "ITEM38 A" kategorisinin sonuna taşı',
      '"ITEM38 B" kategorisini gizle',
    ]
    # Each operation uses an independent copy. Hide/restore share only a temporary encrypted fixture.
    commands[7]='"ITEM38 A" kategorisinin 1. sırasından 2. sırasına kadar olan kanalları "ITEM38 B" kategorisinin sonuna taşı'
    with TemporaryDirectory() as tmp, patch("socket.socket.connect",side_effect=AssertionError("network forbidden")), patch("socket.getaddrinfo",side_effect=AssertionError("network forbidden")), patch("v2.package4_owner_metadata.require_original_logo",return_value=logo):
        for i,command in enumerate(commands):
            print(f"OWNER fixture operation {i+1}",flush=True)
            if i==1:
                # The old generic edit did not prove the replacement was the
                # same channel. It must now reject even synthetic healthy URLs.
                target=Path(tmp)/str(i)
                try:
                    build_proposal(raw,command,checksum(raw),locked,evidence,{},secret,target)
                except ValueError as exc:
                    assert "exact signed same-channel OWNER repair" in str(exc),str(exc)
                else:
                    raise AssertionError("Unsigned URL replacement accepted")
                assert not target.exists()
                # Exercise the actual replacement route on an independently
                # signed synthetic occurrence, including archive/backup guards.
                from unittest import TestResult
                from v2.test_repair_solution_b import RepairBatchTests
                receipt=TestResult()
                RepairBatchTests("test_owner_url_isolated_signed_command_and_backup_guard").run(receipt)
                assert receipt.testsRun==1 and receipt.wasSuccessful(),repr(receipt.errors+receipt.failures)
                continue
            files=build_proposal(raw,command,checksum(raw),locked,evidence,{},secret,Path(tmp)/str(i))
            assert files and files[PLAYLIST]!=raw
            verify_payloads(files,checksum(raw))
            assert split_records(files[PLAYLIST])[1][:len(split_records(original)[1])]==split_records(original)[1]
            if i==8:
                hidden=files[PLAYLIST]
                restored=build_proposal(hidden,'"ITEM38 B" kategorisini geri yükle',checksum(hidden),locked,evidence,{"categories":files[LEDGERS["categories"]]},secret,Path(tmp)/"restore")
                assert restored[PLAYLIST]==raw
        assert (ROOT/PLAYLIST).read_bytes()==original
    print(json.dumps({"locked_identities":685,"protected_occurrences":len(protected),"fixture_transformations":10,"unsigned_url_rejected":True,"signed_url_fixture_verified":True,"real_channel_evidence":False,"published":False}))
if __name__=="__main__":
    main()
