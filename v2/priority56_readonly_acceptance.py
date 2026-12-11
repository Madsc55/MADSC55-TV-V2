"""Read-only acceptance helpers for isolated archives and IBO evidence."""
from pathlib import Path
from tempfile import TemporaryDirectory
from v2.package5_archive_ibo import restore_archive_pair, verify_archive, favorite_plan
from v2.package_d_ibo_acceptance import inventory, digest
from v2.ibo_device_acceptance import validate_category_report

def isolated_pair_receipt(sources, copies, expected, secret):
    with TemporaryDirectory(prefix="priority56-") as directory:
        target = Path(directory) / "restored"
        result = restore_archive_pair(sources, copies, expected, target, secret)
        for kind, receipt in result["archives"].items():
            restored = target / (kind + ".enc")
            checked = verify_archive(kind, restored.read_bytes(), expected[kind], secret)
            if any(checked[k] != receipt[k] for k in checked) or restored.stat().st_mode & 0o777 != 0o600:
                raise ValueError("Isolated archive parity or permissions mismatch")
        return {"pair_verified": result["pair_verified"], "private_readback_verified": True,
                "external_storage_verified": False, "real_archive_modified": False}

def ibo_receipt(raw, *, category_report=None, favorite_rows=None):
    result = inventory(raw)
    if category_report is not None:
        checked = validate_category_report(category_report, raw)
        result["category_report_status"] = checked["status"]
    if favorite_rows is not None:
        from v2.playlist_parts_manager import split_records
        from v2.ibo_import_visibility_audit import record_fields
        from v2.channel_command_engine import record_url
        from v2.shared_url_identity import normalized_url
        expected = []
        for record in split_records(raw)[1]:
            attrs, _, findings = record_fields(record)
            ids = attrs.get(b"tvg-id", [])
            if findings or len(ids) != 1:
                raise ValueError("Ambiguous favorite inventory")
            expected.append((normalized_url(record_url(record)), ids[0].decode()))
        actual = [(normalized_url(row.get("url")), row.get("tvg_id")) for row in favorite_rows]
        if any(not url for url, _ in expected + actual) or len({url for url, _ in expected}) != len(expected) or sorted(expected) != sorted(actual):
            raise ValueError("Favorite inventory mismatch")
        plan = favorite_plan(favorite_rows)
        result["favorite_plan_change_count"] = len(plan["changes"])
    result["favorites_device_verified"] = False
    result["epg_tested"] = False
    result["production_accepted"] = False
    return result
