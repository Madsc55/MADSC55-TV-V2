"""Read one authenticated GitHub inbox event and preview an OWNER command."""
import json
import os
import re
from collections import Counter
from pathlib import Path

from channel_command_engine import (bind_git_blob_revision, operate, validate_batch_commands,
                                    allowed_batch_command, protected_batch_category, BatchCommandError,
                                    RENAME_FIELDS, LOGO_FIELDS, URL_CHANGE_FIELDS)
from owner_command_proposal import PARTS_PATH, REPO, ROOT, PLAYLIST, make_proposal, preflight, validate_authorization
from playlist_parts_manager import checksum, inventory, split_records, verified_parts

if __package__:
    from .setup_checkpoint import setup_evidence
else:
    from setup_checkpoint import setup_evidence

ISSUE = 1428
PREFIX = "/owner-preview "



STATUS_LEDGER = "owner_plan_20261205"  # Retained for existing status consumers.
CURRENT_STATUS_LEDGER = "owner_system_first_plan_20261208"


ORDERED_OPERATIONS = {"copy", "move", "reorder"}


def reject_duplicate_fields(fields):
    result = {}
    for key, value in fields:
        if key in result:
            raise ValueError("Duplicate field in OWNER command")
        result[key] = value
    return result


# Keep existing preview helpers as aliases; the core engine is authoritative.
protected_category = protected_batch_category
allowed_ordered_command = allowed_batch_command


def ordered_request(request):
    """Canonical batch envelope; caller must already have passed OWNER inbox authorization."""
    if not isinstance(request, dict) or set(request) - {
        "commands", "expected_git_blob_sha", "expected_sha256", "request",
    }:
        raise BatchCommandError("Invalid ordered OWNER command")
    blob = request.get("expected_git_blob_sha")
    reason = request.get("request")
    if not isinstance(blob, str) or not re.fullmatch(r"[0-9a-f]{40}", blob):
        raise BatchCommandError("Ordered command requires the exact playlist blob")
    if not isinstance(reason, str) or not reason.startswith("OWNER_DIRECT_COMMAND:") or not reason.removeprefix("OWNER_DIRECT_COMMAND:").strip():
        raise BatchCommandError("Explicit OWNER authorization required")
    validate_batch_commands(request.get("commands"))
    return {**request, "action": "batch", "owner_override": True}


def preview_ordered(raw, request):
    """Use the exact production replay engine, with no staging or writing."""
    bound = bind_git_blob_revision(raw, ordered_request(request))
    result, _, report = operate(raw, bound)
    return {"status": "ORDERED_PREVIEW", "base_sha256": bound["expected_sha256"],
            "result_sha256": checksum(result), "steps": report["steps"],
            "playlist_written": False, "proposal_pushed": False}


def single_request(request):
    if isinstance(request, dict) and request.get("action") == "rename":
        public_fields = RENAME_FIELDS - {"owner_override"}
        if not (public_fields - {"expected_sha256"} <= set(request) <= public_fields):
            raise BatchCommandError("Rename requires exact occurrence and display-name evidence")
        if (not isinstance(request.get("expected_git_blob_sha"), str)
                or not re.fullmatch(r"[a-f0-9]{40}", request["expected_git_blob_sha"])
                or not isinstance(request.get("expected_record_sha256"), str)
                or not re.fullmatch(r"[a-f0-9]{64}", request["expected_record_sha256"])
                or not isinstance(request.get("request"), str)
                or not request["request"].startswith("OWNER_DIRECT_COMMAND:")
                or not request["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()):
            raise BatchCommandError("Rename requires exact OWNER, playlist and record evidence")
        return {**request, "owner_override": True}
    if isinstance(request, dict) and request.get("action") == "logo":
        public_fields = LOGO_FIELDS - {"owner_override"}
        if not (public_fields - {"expected_sha256"} <= set(request) <= public_fields):
            raise BatchCommandError("Logo requires exact occurrence and display-name evidence")
        if (not isinstance(request.get("expected_git_blob_sha"), str)
                or not re.fullmatch(r"[a-f0-9]{40}", request["expected_git_blob_sha"])
                or not isinstance(request.get("expected_record_sha256"), str)
                or not re.fullmatch(r"[a-f0-9]{64}", request["expected_record_sha256"])
                or not isinstance(request.get("request"), str)
                or not request["request"].startswith("OWNER_DIRECT_COMMAND:")
                or not request["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()):
            raise BatchCommandError("Logo requires exact OWNER, playlist and record evidence")
        return {**request, "owner_override": True}
    if isinstance(request, dict) and request.get("action") == "url":
        public_fields = URL_CHANGE_FIELDS - {"owner_override"}
        if not (public_fields - {"expected_sha256"} <= set(request) <= public_fields):
            raise BatchCommandError("URL change requires exact occurrence and display-name evidence")
        if (not isinstance(request.get("expected_git_blob_sha"), str)
                or not re.fullmatch(r"[a-f0-9]{40}", request["expected_git_blob_sha"])
                or not isinstance(request.get("expected_record_sha256"), str)
                or not re.fullmatch(r"[a-f0-9]{64}", request["expected_record_sha256"])
                or not isinstance(request.get("request"), str)
                or not request["request"].startswith("OWNER_DIRECT_COMMAND:")
                or not request["request"].removeprefix("OWNER_DIRECT_COMMAND:").strip()):
            raise BatchCommandError("URL change requires exact OWNER, playlist and record evidence")
        return {**request, "owner_override": True}
    if not isinstance(request, dict) or not set(request) <= {
        "action", "source", "target", "channels", "range", "position",
        "expected_git_blob_sha", "expected_sha256", "request",
    } or request.get("action") not in ORDERED_OPERATIONS:
        raise BatchCommandError("Unsupported OWNER command; only move, copy, reorder, single rename, logo and URL preflight are supported")
    validate_authorization(request)
    return request


def _text_step(raw, text):
    """Reuse the strict Turkish grammar; never trust a guessed selector."""
    from block2_owner_integration import parse_command, bind_exact_selectors, bind_category_swap
    from channel_command_engine import grouped,lookup_category,resolve_selectors,record_name, _validate_url_occurrence
    import hashlib
    try:
        spec=bind_exact_selectors(raw,bind_category_swap(raw,parse_command(text,checksum(raw))))
        _,buckets,labels=grouped(raw)
        action=spec["action"]
        if action in ORDERED_OPERATIONS:
            rows=resolve_selectors(buckets,spec)
            sources={g for g,_,_ in rows}
            if len(sources)!=1 or any(protected_category(labels[g]) for g in sources):
                raise ValueError("Protected or ambiguous source")
            step={k:spec[k] for k in ("action","target","range","position") if k in spec}
            step["source"]=labels[rows[0][0]]
            if "range" not in step:
                step["channels"]=[{"position":n} for _,n,_ in rows]
            if not allowed_ordered_command(step):
                raise ValueError("Protected or invalid transfer target")
            return step,None
        if action=="edit":
            rows=resolve_selectors(buckets,spec)
            group,position,record=rows[0]
            field,value=next(iter(spec["changes"].items()))
            if field not in {"name","tvg-logo","url"}:
                raise ValueError("Excluded metadata field")
            operation={"name":"rename","tvg-logo":"logo","url":"url"}[field]
            step={"action":operation,"source":labels[group],"position":position,
                    "expected_name":record_name(record),"expected_record_sha256":checksum(record),
                    {"rename":"new_name","logo":"new_logo","url":"new_url"}[operation]:value}
            if operation=="url":
                # Validate exact revision, uniqueness and syntax only. A preview
                # is never an authenticated publisher/archive/media receipt.
                branch=dict(step,expected_git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                            expected_sha256=checksum(raw),request="OWNER_DIRECT_COMMAND: exact URL preflight",owner_override=True)
                _validate_url_occurrence(raw,branch)
                return None,"url"
            if not allowed_ordered_command(step):
                raise ValueError("Invalid metadata occurrence")
            return step,None
        if action not in {"add","archive","delete","hide_category","restore_category","category_reorder"}:
            raise ValueError("Unsupported OWNER action")
        from v2.package_a_transaction import protected_group
        if any(isinstance(spec.get(k),str) and protected_group(spec[k])
               for k in ("source","target","category")):
            raise ValueError("Protected category")
        if action in {"archive","delete"}:
            rows=resolve_selectors(buckets,spec)
            if any(protected_group(labels[g]) for g,_,_ in rows):
                raise ValueError("Protected occurrence")
        if action=="add":
            from v2.owner_metadata_filter import valid_stream_url
            from v2.package4_owner_metadata import clean_new_name
            from v2.stage1_metadata_refresh import public_asset
            if (not valid_stream_url(spec.get("url")) or not public_asset(spec.get("tvg-logo"))
                    or not clean_new_name(spec["name"])):
                raise ValueError("New channel requires exact URL and logo")
            # A request to create a category is only an authenticated admission
            # plan; it never creates an empty category or writes a channel.
            if not spec.get("create_category"):
                lookup_category(spec["target"],buckets)
        if action=="hide_category":
            lookup_category(spec["category"],buckets)
        if action=="category_reorder":
            order=[lookup_category(name,buckets) for name in spec["order"]]
            if any(protected_group(labels[group]) and order[index]!=group
                   for index,group in enumerate(buckets)):
                raise ValueError("Protected category position")
        return None,action
    except (ValueError,TypeError,KeyError,IndexError,UnicodeError):
        raise BatchCommandError("Turkish OWNER command is invalid, ambiguous or protected") from None


def text_request(raw, request):
    """Bind Turkish single/batch input to exact bytes and existing replay/transaction routes."""
    import hashlib
    if not isinstance(request,dict) or not set(request)<={"command_text","command_texts","expected_git_blob_sha","expected_sha256"}:
        raise BatchCommandError("Invalid Turkish OWNER command envelope")
    if ("command_text" in request)==("command_texts" in request):
        raise BatchCommandError("Supply one Turkish command or a bounded ordered list")
    blob=request.get("expected_git_blob_sha")
    if not isinstance(blob,str) or not re.fullmatch(r"[a-f0-9]{40}",blob):
        raise BatchCommandError("Exact reviewed playlist blob required")
    try:
        base=bind_git_blob_revision(raw,request)
    except ValueError:
        raise BatchCommandError("Stale OWNER command revision") from None
    single="command_text" in request
    texts=[request["command_text"]] if single else request["command_texts"]
    if not isinstance(texts,list) or not (1 if single else 2)<=len(texts)<=(1 if single else 10) or any(
            not isinstance(text,str) or not text.strip() or len(text)>4000 for text in texts):
        raise BatchCommandError("Invalid number or length of Turkish commands")
    reason="OWNER_DIRECT_COMMAND: Turkish command digest "+checksum(json.dumps(texts,ensure_ascii=False,separators=(",",":")).encode())
    working=raw
    steps=[]
    for text in texts:
        step,guard=_text_step(working,text)
        if guard:
            if not single:
                raise BatchCommandError("Guarded transaction cannot be mixed into an ordered publication replay")
            return None,{"status":"AUTHENTICATED_TRANSACTION_REQUIRED","action":guard,
                         "base_sha256":checksum(raw),"confirmation_command_sha256":checksum(text.encode("utf-8")),
                         "playlist_written":False,"proposal_pushed":False}
        steps.append(step)
        exact={**step,"request":reason,"expected_sha256":checksum(working)}
        if single:
            exact["owner_override"]=True
        if step["action"] in {"rename","logo"}:
            exact.update(owner_override=True,expected_git_blob_sha=hashlib.sha1(
                b"blob "+str(len(working)).encode()+b"\0"+working).hexdigest())
        try:
            working,_,_=operate(working,exact)
        except (ValueError,TypeError,KeyError,IndexError,UnicodeError):
            raise BatchCommandError("Turkish OWNER command failed exact replay") from None
    if single:
        command=single_request({**steps[0],"request":reason,"expected_git_blob_sha":blob,"expected_sha256":base["expected_sha256"]})
        command["owner_override"]=True
    else:
        command=ordered_request({"commands":steps,"request":reason,"expected_git_blob_sha":blob,"expected_sha256":base["expected_sha256"]})
    return command,None


def owner_status(root):
    """Keep historical task counts separate from verified current file inventory."""
    current = (root / PLAYLIST.name).read_bytes()
    rebuilt, manifest = verified_parts(root / PARTS_PATH)
    if current != rebuilt:
        raise ValueError("Canonical playlist does not match the verified parts")
    _, records = split_records(current)
    state = json.loads((root / "v2/tasks/state.json").read_text(encoding="utf-8"))
    counts = Counter(row["status"] for row in state[STATUS_LEDGER]["tasks"])
    current_plan = state[CURRENT_STATUS_LEDGER]
    items = current_plan["items"]
    count = current_plan["work_item_count"]
    if (not isinstance(items, list) or type(count) is not int or count <= 0
            or len(items) != count
            or any(not isinstance(row, dict) or type(row.get("id")) is not int
                   or not isinstance(row.get("status"), str) or not row["status"].strip()
                   for row in items)
            or {row["id"] for row in items} != set(range(1, count + 1))):
        raise ValueError("Invalid current OWNER task ledger")
    evidence = {}
    if "setup_main_checkpoint" in state or count == 89:
        evidence["setup_checkpoint"] = setup_evidence(
            state, (root / "DEVAM_NOTU.md").read_text(encoding="utf-8"),
            (root / "v2/tasks/REMAINING_EXECUTION_ORDER.md").read_text(encoding="utf-8"),
            checksum(current))
        if (evidence["setup_checkpoint"]["playlist_matches_checkpoint"]
                and (len(records) != state["setup_main_checkpoint"]["records"]
                     or len(manifest["entries"]) != state["setup_main_checkpoint"]["parts"])):
            raise ValueError("Setup inventory differs from current playlist")
    official=state.get("owner_nine_step_plan_20261223")
    if official is not None:
        steps=official.get("steps") if isinstance(official,dict) else None
        if (not isinstance(steps,list) or len(steps)!=9
                or [row.get("number") for row in steps if isinstance(row,dict)]!=list(range(1,10))
                or official.get("official_order")!=list(range(1,10))
                or official.get("setup_steps")!=list(range(1,7))
                or any(not isinstance(row.get("status"),str) for row in steps)):
            raise ValueError("Invalid official nine-step OWNER plan")
        held=state.get("owner_scope_20261222",{}).get("channel_testing_on_hold") is True
        if held and (official.get("channel_tests_enabled") is not False
                     or official.get("channel_search_enabled") is not False
                     or official.get("live_steps_locked")!=[7,8,9]
                     or any(row["status"]!="locked_until_separate_owner_release" for row in steps[6:])):
            raise ValueError("Official plan violates setup-first hold")
        if "official_setup_review_20261223" in state:
            from v2.setup_checkpoint import official_setup_evidence
            evidence["official_setup_review"]=official_setup_evidence(
                state,(root/"DEVAM_NOTU.md").read_text(encoding="utf-8"),
                (root/"v2/tasks/REMAINING_EXECUTION_ORDER.md").read_text(encoding="utf-8"))
        evidence["official_plan"]={"task_ledger":"owner_nine_step_plan_20261223",
            "steps":[{"number":row["number"],"status":row["status"]} for row in steps],
            "setup_steps":official["setup_steps"],"live_steps_locked":official.get("live_steps_locked"),
            "channel_testing_held":held,"production_acceptance_inferred":False}
    return {
        **evidence,
        "status": "LEDGER_COUNTS",
        "task_ledger": STATUS_LEDGER,
        "tasks_by_status": dict(counts),
        "current_plan": {
            "task_ledger": CURRENT_STATUS_LEDGER,
            "recorded_items": count,
            "recorded_status_counts": dict(Counter(row["status"] for row in items)),
            "production_acceptance_inferred": False,
        },
        "playlist": {
            "sha256": checksum(current),
            "records": len(records),
            "parts": len(manifest["entries"]),
            "category_records": dict(inventory(records)),
            "device_verified": False,
        },
    }


def handle(event, *, propose=False):
    issue, comment = event["issue"], event["comment"]
    if (event.get("action") != "created" or event["repository"]["full_name"] != REPO
            or issue["number"] != ISSUE or "pull_request" in issue
            or event["sender"]["login"] != "Madsc55"
            or comment["user"]["login"] != "Madsc55"
            or comment["author_association"] != "OWNER"):
        raise ValueError("Unexpected OWNER inbox event")

    body = comment["body"]
    if propose:
        prefix = "/owner-propose "
        if len(body) > 8192 or not body.startswith(prefix):
            raise ValueError("Expected a bounded OWNER proposal")
        request = json.loads(body[len(prefix):], object_pairs_hook=reject_duplicate_fields)
        if isinstance(request,dict) and "owner_move" in request:
            from v2.owner_chat_move import parse_comment
            comment_id=comment.get("id")
            envelope=parse_comment(comment,comment_id)
            return make_proposal(ROOT, envelope["owner_move"],
                                 proposal_branch=f"owner/ibo-chat-{comment_id}", move_envelope=envelope)
        if isinstance(request,dict) and ("command_text" in request or "command_texts" in request):
            request,guard=text_request(PLAYLIST.read_bytes(),request)
            if guard:
                raise BatchCommandError("Authenticated transaction required; use read-only OWNER preview first")
        elif isinstance(request, dict) and "commands" in request:
            request = ordered_request(request)
        else:
            request = single_request(request)
            if request.get("action")=="move":
                from v2.setup_scope_guard import _unique
                from v2.owner_exact_quarantine_release import release_for
                ledger=ROOT/"v2/tasks/state.json"
                if ledger.is_file():
                    state=json.loads(ledger.read_bytes(),object_pairs_hook=_unique)
                    exact=dict(request,owner_override=True)
                    if release_for(state,exact) is not None:
                        request=exact
        comment_id = comment.get("id")
        if type(comment_id) is not int or comment_id < 1:
            raise ValueError("Invalid GitHub comment ID")
        return make_proposal(ROOT, request, proposal_branch=f"owner/ibo-chat-{comment_id}")
    if body.strip() == "/owner-status":
        return owner_status(ROOT)
    if len(body) > 8192 or not body.startswith(PREFIX):
        raise ValueError("Expected a bounded OWNER preview command")
    request = json.loads(body[len(PREFIX):], object_pairs_hook=reject_duplicate_fields)
    raw = PLAYLIST.read_bytes()
    if isinstance(request,dict) and ("command_text" in request or "command_texts" in request):
        request,guard=text_request(raw,request)
        if guard:
            return guard
        _,report,result_sha=preflight(raw,request)
        return {"status":"ORDERED_PREVIEW" if request["action"]=="batch" else "PREVIEW",
                "before_total":report["before_total"],"after_total":report["after_total"],
                "result_sha256":result_sha,"steps":report.get("steps",[]),
                "playlist_written":False,"proposal_pushed":False}
    if isinstance(request, dict) and "commands" in request:
        return preview_ordered(raw, request)
    _, report, result_sha = preflight(raw, single_request(request))
    return {"status": "PREVIEW", "before_total": report["before_total"],
            "after_total": report["after_total"], "result_sha256": result_sha}


if __name__ == "__main__":
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    try:
        result = handle(event, propose=os.environ.get("OWNER_CHAT_PROPOSE") == "1")
    except BatchCommandError as exc:
        print(json.dumps({"status": "REJECTED", "reason": str(exc)}))
        raise SystemExit(1) from None
    except Exception:
        # Do not disclose command text, selectors, raw URLs or subprocess output.
        print(json.dumps({"status": "REJECTED", "reason": "OWNER input or revision validation failed"}))
        raise SystemExit(1) from None
    print(json.dumps(result, indent=2))
