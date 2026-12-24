"""Authenticate only the new OWNER manual day, not the old unsigned days."""
import os
from pathlib import Path

from v2.step7_existing_health import SHA, DAY3_DATE, DAY3_CONFIRM, existing_release
from v2.stream_health_history_store import strict_json, seal, unseal, private_report
from v2.stream_health_job import write_bytes
from v2.playlist_parts_manager import ROOT


def validated_receipt(raw, env, state):
    existing_release(state, env, confirmation=DAY3_CONFIRM)
    obj = strict_json(raw)
    if not isinstance(obj, dict) or set(obj) != {"source", "report"}:
        raise ValueError("Unexpected day3 receipt")
    source, report = obj["source"], obj["report"]
    if (source != dict(repository=env["GITHUB_REPOSITORY"], ref=env["GITHUB_REF"],
                       event="workflow_dispatch", head_sha=env["GITHUB_SHA"],
                       run_id=int(env["GITHUB_RUN_ID"]), run_attempt=1)
            or private_report(report) != report or report["date"] != DAY3_DATE
            or report["playlist_sha256"] != SHA or report["scope_records"] != 1589
            or report["unique_urls"] != 1226 or report["archive_complete"] is not True):
        raise ValueError("Day3 identity or scope mismatch")
    return report, source


def main():
    import sys
    temp = Path(os.environ["RUNNER_TEMP"]).resolve()
    state = strict_json((ROOT/"v2/tasks/state.json").read_bytes())
    raw = (temp/"step7-day3-unsigned"/"daily.json").read_bytes()
    report, source = validated_receipt(raw, os.environ, state)
    key = os.environ.get("STREAM_HEALTH_HISTORY_KEY", "").encode()
    if sys.argv[1:] == ["seal"]:
        signed = seal(report, source, key)
        write_bytes(temp/"step7-day3-signed"/"daily-signed.json", signed, ROOT, temp)
    elif sys.argv[1:] == ["verify"]:
        signed = (temp/"step7-day3-readback"/"daily-signed.json").read_bytes()
        if unseal(signed, key) != dict(version=1, report=report, source=source):
            raise ValueError("Day3 signed readback mismatch")
        print("DAY3_SINGLE_SIGNED_RECEIPT_VERIFIED; prior unsigned days not authenticated")
    else:
        raise ValueError("Expected seal or verify")


if __name__ == "__main__":
    main()
