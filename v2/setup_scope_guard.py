"""One fail-closed repository setup hold for legacy CLI entry points.

Offline library functions remain testable with synthetic input. Real CLI
operations require separate explicit OWNER release recorded in the ledger.
"""
import json
from pathlib import Path
import os
import stat

ROOT=Path(__file__).resolve().parents[1]

def _unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("Duplicate setup ledger field")
        result[key]=value
    return result

def require_setup_release(operation, *, root=ROOT):
    if operation not in {"media","discovery","physical"}:
        raise ValueError("Unknown OWNER operation")
    path=Path(root)/"v2/tasks/state.json"
    if any(p.is_symlink() for p in (path,*path.parents)):
        raise ValueError("Unsafe OWNER ledger")
    flags=os.O_RDONLY | getattr(os,"O_NOFOLLOW",0) | getattr(os,"O_NONBLOCK",0)
    with os.fdopen(os.open(path,flags),"rb") as stream:
        info=os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size>8*1024*1024:
            raise ValueError("Invalid OWNER ledger input")
        raw=stream.read(8*1024*1024+1)
    if len(raw)>8*1024*1024:
        raise ValueError("OWNER ledger too large")
    state=json.loads(raw,object_pairs_hook=_unique)
    scope=state["owner_scope_20261222"]
    plan=state["owner_nine_step_plan_20261223"]
    if scope.get("setup_only") is not False or scope.get("release_requires_new_owner_order") is not False:
        raise ValueError("OWNER setup hold: explicit separate release required")
    if operation in {"media","discovery"} and (scope.get("channel_testing_on_hold") is not False
            or plan.get("channel_tests_enabled") is not True):
        raise ValueError("OWNER setup hold: live media disabled")
    if operation=="discovery" and (scope.get("channel_discovery_on_hold") is not False
            or plan.get("channel_search_enabled") is not True):
        raise ValueError("OWNER setup hold: channel discovery disabled")
    if operation=="physical" and plan.get("physical_channel_writes_enabled") is not True:
        raise ValueError("OWNER setup hold: physical writes disabled")
