"""Prepare the exact OWNER restore proposal locally; never push or publish."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAY = "MADSC55_TV_IBO_CALISANLAR_TEST.m3u8"
PARTS = ROOT / "v2/playlists/parts"
def digest(data):
    return hashlib.sha256(data).hexdigest()

def split(data):
    offsets = [m.start() for m in re.finditer(rb"(?m)^#EXTINF:", data)]
    if not offsets:
        raise ValueError("No records")
    return data[:offsets[0]], [data[a:b] for a,b in zip(offsets, offsets[1:]+[len(data)])]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def group(record):
    return re.search(rb'group-title="([^"]+)"', record.splitlines()[0]).group(1)

def logical(record):
    return re.sub(rb" \([0-9]+\)$", b"", group(record))

def recount(record, count):
    return re.sub(rb'(group-title="[^"\r\n]*?) \([0-9]+\)"',
                  lambda m: m.group(1)+b" ("+str(count).encode()+b')"',
                  record, count=1)

def historic(ref):
    return subprocess.check_output(["git","show",ref+":"+PLAY],cwd=ROOT)

def main():
    request = json.loads((ROOT/"v2/owner_restore_257_request.json").read_text())
    require(request["source_pr"] == 1321 and request["status"] == "authorized_pending_execution", "Wrong request")
    receipt = json.loads((ROOT/"archive/snapshots/cleanup_20261212/receipt.json").read_text())
    raw = (ROOT/PLAY).read_bytes()
    require(digest(raw)==request["base_playlist_sha256"],"Stale base")
    old = historic("556c537f9b9d49ee70e7039bd9ee55ab8ee9fcab")
    cleaned = historic("ed503572a1c346d91ab3c4872ee351ee21872190")
    require(digest(old)==receipt["baseline_sha256"]==request["original_baseline_sha256"],"Baseline mismatch")
    require(digest(cleaned)==receipt["result_sha256"],"Cleanup mismatch")
    h, original=split(old)
    hc, after=split(cleaned)
    hb, current=split(raw)
    _, archived=split((ROOT/"archive/snapshots/cleanup_20261212/deleted_and_replaced.m3u").read_bytes())
    positions=request["original_positions"]
    repairs={int(k):v for k,v in request["repair_positions"].items()}
    require(positions==receipt["original_positions"] and len(set(positions))==257 and len(repairs)==2 and repairs=={int(k):v for k,v in receipt["repairs"].items()},"Receipt mismatch")
    require(archived==[original[p-1] for p in positions],"Archive mismatch")
    require(h==hc==hb and len(current)==18157 and len(after)==18180,"Inventory mismatch")
    # Replay the independently approved dedup against the cleanup revision.
    dedup=json.loads((ROOT/"archive/snapshots/dedup_20261212_23/receipt.json").read_text())
    drop={r["remove_position"] for r in dedup["records"]}
    require(len(drop)==23,"Dedup mismatch")
    for r in dedup["records"]:
        p,q=r["keep_position"],r["remove_position"]
        require(p not in drop and after[p-1]==after[q-1] and digest(after[q-1])==r["record_sha256"],"Dedup witness mismatch")
    affected={logical(original[p-1]) for p in positions}
    kept=[]; restored=[]; j=0
    selected=set(positions)
    for p,record in enumerate(original,1):
        if p in selected and p not in repairs:
            restored.append(record)
            continue
        actual=after[j]; j+=1
        if p not in repairs:
            require(actual==record,"Unexpected cleanup edit")
        else:
            require(actual.splitlines()[0]==record.splitlines()[0],"Repair metadata mismatch")
        if j in drop:
            require(p not in repairs,"Repair removed by dedup")
            continue
        kept.append(actual)
        restored.append(record if p in repairs else actual)
    require(j==len(after) and len(kept)==len(current) and len(restored)==18412,"Replay count mismatch")
    def counts(rows):
        from collections import Counter
        return Counter(logical(r) for r in rows)
    def normalize(rows):
        c=counts(rows)
        return [recount(r,c[logical(r)]) if logical(r) in affected else r for r in rows]
    require(normalize(kept)==current,"Current playlist differs beyond approved changes")
    result=normalize(restored)
    output=hb+b"".join(result)
    require([r for r in current if logical(r) not in affected]==[r for r in result if logical(r) not in affected],"Protected records changed")
    manifest=json.loads((PARTS/"manifest.json").read_text())
    require(len(manifest["entries"])==22 and manifest["total_records"]==18157,"Parts mismatch")
    require(hb+b"".join((PARTS/e["file"]).read_bytes() for e in manifest["entries"])==raw,"Parts differ")
    pending={}
    for e in manifest["entries"]:
        path=PARTS/e["file"]
        data=path.read_bytes()
        require(digest(data)==e["sha256"],"Part digest mismatch")
        _, rows=split(data)
        key=logical(rows[0])
        if key in affected:
            rows=[r for r in result if logical(r)==key]
            data=b"".join(rows)
            e.update(group=group(rows[0]).decode(),records=len(rows),sha256=digest(data))
            pending[path]=data
    require(hb+b"".join(pending.get(PARTS/e["file"],(PARTS/e["file"]).read_bytes()) for e in manifest["entries"])==output,"Rebuild mismatch")
    manifest.update(total_records=len(result),source_sha256=digest(output))
    spec={"operation":"restore","request":request["request"],"base_sha256":digest(raw),"result_sha256":digest(output),"channels":[r.splitlines()[0].rsplit(b",",1)[-1].decode() for r in archived]}
    pending[ROOT/PLAY]=output
    pending[PARTS/"manifest.json"]=(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode()
    pending[ROOT/"v2/ibo_authorized_change.json"]=(json.dumps(spec,ensure_ascii=False,indent=2)+"\n").encode()
    for path,data in pending.items():
        path.write_bytes(data)
    print("Prepared local proposal: 255 restored, 2 reverted, 18412 records; required checks and publication pending.")


def quarantine_from_audit(raw, request, report):
    """Expand only the explicitly approved, revision-bound historical report."""
    from collections import Counter
    from v2.channel_command_engine import key
    from v2.active_target_tv_audit import IN_SCOPE, TURK_ARCHIVE, owner_record_sample_status
    from v2.shared_url_identity import normalized_url
    require(request == dict(action="quarantine_from_audit", run_id="49124334185",
        target_group="⚠️ ÇALIŞMAYANLAR", include_yedekler=True, owner_approved=True),
        "Unapproved audit trigger")
    require(report.get("playlist_sha256") == digest(raw) ==
        "9a545080cc0df3d6ad05292c741915d1ac58d7e9b742dd9d2faf61d77ae14f95",
        "Stale audit snapshot")
    require(report.get("selected_records") == 2538 and report.get("playlist_modified") is False,
        "Unexpected audit inventory")
    _, rows = split(raw)
    commands, seen, counts = [], set(), Counter()
    for batch in report["results"]:
        for item in batch["records"]:
            p = item["position"]
            require(type(p) is int and 1 <= p <= len(rows) and p not in seen,
                    "Invalid audit position")
            seen.add(p)
            r = rows[p-1]
            require(digest(r) == item["record_sha256"], "Audit record mismatch")
            status = item["status"]
            if status not in {"DEAD_ENDPOINT_SAMPLE", "NOT_WORKING_IN_SAMPLES"}:
                continue
            require(key(group(r).decode()) in IN_SCOPE | {TURK_ARCHIVE},
                    "Protected category")
            require(item["original_category"] == group(r).decode(), "Original category mismatch")
            lines = [x.strip() for x in r.splitlines()[1:] if x.strip() and not x.startswith(b"#")]
            require(len(lines) == 1, "Ambiguous URL")
            url = lines[0].decode()
            require(normalized_url(url) and digest(normalized_url(url).encode()) == batch["url_sha256"],
                    "Audit URL mismatch")
            require(not any(a.get("multiprogram") for a in batch["attempts"])
                    and owner_record_sample_status(batch, None) == status,
                    "Sample status mismatch")
            counts[status] += 1
            commands.append(dict(action="move_channel", category=request["target_group"],
                source=logical(r).decode(), original_category=group(r).decode(),
                url=url, name=r.splitlines()[0].rsplit(b",",1)[-1].decode(),
                record_sha256=digest(r), audit_position=p, audit_status=status))
    require(len(seen)==2538 and counts == {"DEAD_ENDPOINT_SAMPLE":117,"NOT_WORKING_IN_SAMPLES":22},
            "Unexpected candidate counts")
    return commands


def apply_queue(audit_path=None):
    from collections import Counter, OrderedDict
    from urllib.parse import urlsplit
    queue_path = ROOT / "v2/owner_command_queue.json"
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    audit_mode = queue.get("action") == "quarantine_from_audit"
    if audit_mode:
        require(audit_path is not None, "Pinned audit report required")
        raw = (ROOT / PLAY).read_bytes()
        commands = quarantine_from_audit(raw, queue, json.loads(Path(audit_path).read_text()))
        queue = dict(version=1, owner_override=True, base_sha256=digest(raw), commands=commands)
    require(queue.get("version") == 1, "Unsupported queue version")
    commands = queue["commands"]
    require(isinstance(commands, list) and len(commands) <= 2500, "Invalid commands")
    if not commands:
        return
    require(queue.get("owner_override") is True, "Explicit OWNER authorization required")
    raw = (ROOT / PLAY).read_bytes()
    require(queue.get("base_sha256") == digest(raw), "Stale queue")
    header, rows = split(raw)
    manifest = json.loads((PARTS / "manifest.json").read_text())
    entries = manifest["entries"]
    require(len(entries) == 22 and manifest["source_sha256"] == digest(raw), "Invalid base manifest")
    require(manifest["total_records"] == len(rows), "Invalid base count")
    chunks = [(PARTS / e["file"]).read_bytes() for e in entries]
    require(all(digest(c) == e["sha256"] for c,e in zip(chunks,entries)), "Part digest mismatch")
    require(header + b"".join(chunks) == raw, "Parts differ")
    groups = OrderedDict()
    templates = {}
    for r in rows:
        k = logical(r).decode()
        groups.setdefault(k, []).append(r)
        templates[k] = group(r)
    protected = {k for k in groups if "YABANCI" in k.upper()}
    before = {k: list(groups[k]) for k in protected}
    def target(k):
        require(k in groups and k not in protected, "Unknown or protected category")
        return groups[k]
    def url(r):
        lines = [x.strip() for x in r.splitlines()[1:] if x.strip() and not x.startswith(b"#")]
        require(len(lines) == 1, "Ambiguous record URL")
        return lines[0].decode()
    def name(r):
        return r.splitlines()[0].rsplit(b",",1)[-1].decode()
    def select(cmd):
        if audit_mode:
            # The report selects occurrences, not unique URLs or fingerprints.
            # Identical records may legitimately occur more than once.
            r = rows[cmd["audit_position"]-1]
            k = logical(r).decode()
            require(k == cmd["source"] and digest(r)==cmd["record_sha256"]
                    and k not in protected and r in groups[k],
                    "Stale audit occurrence")
            return k,r
        candidates = [(k,r) for k,rs in groups.items() if k not in protected
                      for r in rs if url(r) == cmd["url"]
                      and (not cmd.get("source") or k == cmd["source"])
                      and (not cmd.get("name") or name(r) == cmd["name"])
                      and (not cmd.get("record_sha256") or digest(r)==cmd["record_sha256"])]
        require(len(candidates) == 1, "Selector must match exactly one record")
        return candidates[0]
    def create_category(k):
        require(isinstance(k, str) and k == k.strip() and 0 < len(k) <= 120
                and not any(ord(c) < 32 or c in '"<>' for c in k)
                and not re.search(r" \([0-9]+\)$", k)
                and "YABANCI" not in k.upper(), "Invalid category")
        if k not in groups:
            groups[k] = []
            templates[k] = (k + " (0)").encode()
    def add(k,r):
        rs = target(k)
        require((audit_mode and k == "⚠️ ÇALIŞMAYANLAR") or not any(url(x) == url(r) for x in rs), "Duplicate URL in target")
        replacement = b'group-title="' + templates[k] + b'"'
        rs.append(re.sub(rb'group-title="[^"\r\n]+"', lambda _: replacement, r, count=1))
    registry_path = ROOT / "v2/owner_cleanup_protection.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    require(registry.get("version") == 1, "Invalid OWNER protection registry")
    owner_hashes = set(registry["url_sha256"])
    def checked_url(value, logo=False):
        require(isinstance(value, str) and 0 < len(value) <= 8192
                and not any(c.isspace() or ord(c) < 32 or c in '"<>' for c in value),
                "Unsafe URL")
        parsed = urlsplit(value)
        require(parsed.scheme in (("https",) if logo else ("http", "https"))
                and parsed.hostname and not parsed.username and not parsed.password,
                "Invalid URL")
        return value

    roundtrip = queue.get("verify_reorder_roundtrip") is True
    if roundtrip:
        require(len(commands) == 2 and all(c.get("action") == "reorder_categories" for c in commands),
                "Verification requires two category reorder commands")
    order_trace = []
    touched = set()
    # Resolve exact occurrences against the revision-bound original snapshot.
    # Position-addressed commands are restricted to name-only batches, so
    # bucket indices cannot shift through additions, removals or reordering.
    position_index = {}
    offsets = Counter()
    for pos, original in enumerate(rows, 1):
        category = logical(original).decode()
        position_index[pos] = (category, offsets[category])
        offsets[category] += 1
    positional = any("audit_position" in cmd for cmd in commands) and not audit_mode
    if positional:
        require(all(cmd.get("action") == "update_channel_meta"
                    and set(cmd.get("metadata", {})) == {"name"}
                    and type(cmd.get("audit_position")) is int
                    for cmd in commands), "Position selectors require a name-only batch")
    used_positions = set()
    # Legacy measured-name batches lack an explicit position. Bind each
    # identical selector to the next original occurrence in playlist order.
    # Require the entire indistinguishable cohort to be covered before edits.
    name_only = not audit_mode and all(
        cmd.get("action") == "update_channel_meta"
        and set(cmd.get("metadata", {})) == {"name"}
        and cmd.get("source") and cmd.get("name") and cmd.get("record_sha256")
        for cmd in commands)
    inferred_positions = {}
    if name_only and not positional:
        def selector_key(cmd):
            return (cmd["source"], cmd["url"], cmd["name"], cmd["record_sha256"])
        requested = Counter(selector_key(cmd) for cmd in commands)
        matches = {}
        for pos, original in enumerate(rows, 1):
            category = logical(original).decode()
            if category in protected:
                continue
            fingerprint = digest(original)
            if not any(key[0] == category and key[3] == fingerprint for key in requested):
                continue
            key = (category, url(original), name(original), fingerprint)
            if key in requested:
                matches.setdefault(key, []).append(pos)
        for key, count in requested.items():
            candidates = matches.get(key, [])
            require(len(candidates) == count, "Exact name batch must cover each selected occurrence")
        for index, cmd in enumerate(commands):
            inferred_positions[index] = matches[selector_key(cmd)].pop(0)
    # Resolve ranges against the current ordered transaction, not stale
    # positions from before earlier commands. Never resolve protected groups.
    from v2.owner_universal_engine import canonical_alias
    def resolve_category(value):
        require(isinstance(value, str) and value.strip(), "Missing category")
        candidates = [k for k in groups if canonical_alias(k) == canonical_alias(value)]
        require(len(candidates) == 1, "Unknown or ambiguous category")
        return candidates[0]
    def range_protected(k):
        return k in protected or canonical_alias(k) == "calismayanlar"
    for command_index, cmd in enumerate(commands):
        require(isinstance(cmd, dict), "Invalid OWNER command")
        action = cmd["action"]
        if action == "by_range":
            require(not audit_mode and not positional, "Invalid range batch")
            source = resolve_category(cmd["source"])
            require(not range_protected(source), "Protected source")
            values = cmd.get("categories")
            require(isinstance(values, list) and values, "Missing destinations")
            dests = [resolve_category(value) for value in values]
            require(len(set(dests)) == len(dests) and source not in dests
                    and not any(range_protected(k) for k in dests), "Invalid destinations")
            start, end = cmd.get("start"), cmd.get("end")
            available = list(target(source))
            require(type(start) is int and type(end) is int
                    and 1 <= start <= end <= len(available), "Invalid source range")
            mode = cmd.get("mode", "copy")
            require(mode in ("copy", "move"), "Invalid range mode")
            chosen = available[start-1:end]
            require(mode != "move" or len(chosen) < len(available), "Empty source category")
            # Refuse ambiguous existing memberships rather than silently
            # dropping an occurrence. Preserve all unrelated memberships.
            for dest in dests:
                for r in chosen:
                    add(dest, r)
            if mode == "move":
                target(source)[start-1:end] = []
            for r in chosen:
                touched.add(name(r))
                owner_hashes.add(digest(url(r).encode()))
            continue
        if action == "remove_channel":
            action = "delete_channel"
        if action == "update_channel_meta":
            occurrence_index = None
            if positional or command_index in inferred_positions:
                pos = cmd["audit_position"] if positional else inferred_positions[command_index]
                require(type(pos) is int and pos in position_index and pos not in used_positions,
                        "Invalid or repeated record position")
                k, occurrence_index = position_index[pos]
                r = target(k)[occurrence_index]
                require(k == cmd.get("source") and r == rows[pos-1]
                        and digest(r) == cmd.get("record_sha256")
                        and url(r) == cmd.get("url") and name(r) == cmd.get("name"),
                        "Stale metadata occurrence")
                used_positions.add(pos)
            else:
                k,r = select(cmd)
            require(cmd.get("record_sha256") == digest(r), "Stale metadata record")
            updates = cmd["metadata"]
            require(isinstance(updates, dict) and updates
                    and set(updates) <= {"name", "logo", "url"}, "Unsupported metadata")
            head, sep, body = r.partition(b"\n")
            old_name, old_url = name(r), url(r)
            # Locate the EXTINF separator outside quoted attributes.
            quoted = False
            boundary = None
            for i, byte in enumerate(head):
                if byte == 34:
                    quoted = not quoted
                elif byte == 44 and not quoted:
                    boundary = i
                    break
            require(boundary is not None, "Invalid EXTINF")
            attrs, display = head[:boundary], head[boundary+1:]
            def attribute(field, value):
                nonlocal attrs
                pattern = rb'(?<!\S)' + field + rb'="[^"\r\n]*"'
                matches = list(re.finditer(pattern, attrs))
                require(len(matches) <= 1, "Ambiguous metadata attribute")
                replacement = field + b'="' + value.encode("utf-8") + b'"'
                if matches:
                    attrs = re.sub(pattern, lambda _: replacement, attrs, count=1)
                else:
                    attrs += b" " + replacement
            if "name" in updates:
                value = updates["name"]
                require(isinstance(value, str) and value == value.strip()
                        and 0 < len(value) <= 300
                        and not any(ord(c) < 32 or c in '"<>,' for c in value), "Unsafe name")
                display = value.encode("utf-8")
                attribute(b"tvg-name", value)
            if "logo" in updates:
                attribute(b"tvg-logo", checked_url(updates["logo"], logo=True))
            if "url" in updates:
                value = checked_url(updates["url"])
                require(value == old_url or not any(url(x) == value
                        for rs in groups.values() for x in rs), "Existing URL")
                lines = body.splitlines(keepends=True)
                positions = [i for i,line in enumerate(lines)
                             if line.strip() and not line.startswith(b"#")]
                require(len(positions) == 1, "Ambiguous record URL")
                i = positions[0]
                ending = b"\r\n" if lines[i].endswith(b"\r\n") else b"\n" if lines[i].endswith(b"\n") else b""
                lines[i] = value.encode("utf-8") + ending
                body = b"".join(lines)
                owner_hashes.add(digest(value.encode("utf-8")))
            updated = attrs + b"," + display + sep + body
            require(logical(updated) == logical(r), "Category changed")
            target(k)[occurrence_index if occurrence_index is not None else target(k).index(r)] = updated
            touched.add(old_name)
            touched.add(name(updated))
            continue
        if action == "create_category":
            create_category(cmd["category"])
        elif action == "update_metadata":
            k,r = select(cmd)
            require(cmd.get("record_sha256") == digest(r), "Stale metadata record")
            updates = cmd["metadata"]
            require(isinstance(updates, dict) and updates and set(updates) <= {"tvg-logo", "tvg-id"}, "Unsupported metadata")
            head, sep, body = r.partition(b"\n")
            for field,value in updates.items():
                require(isinstance(value,str) and 0 < len(value) <= 2048
                        and not any(ord(c) < 32 or c in '"<>' for c in value), "Unsafe metadata")
                if field == "tvg-logo":
                    parsed = urlsplit(value)
                    require(parsed.scheme == "https" and parsed.hostname and not parsed.username
                            and not parsed.password and not any(c.isspace() for c in value), "Invalid logo URL")
                else:
                    require(re.fullmatch(r"[A-Za-z0-9._-]{1,160}",value), "Invalid TVG-ID")
                attr = field.encode()
                pattern = rb'(?<!\S)' + attr + rb'="[^"\r\n]*"'
                matches = list(re.finditer(pattern,head))
                require(len(matches) == 1, "Missing or ambiguous metadata attribute")
                head = re.sub(pattern,lambda _: attr+b'="'+value.encode()+b'"',head,count=1)
            target(k)[target(k).index(r)] = head+sep+body
            touched.add(name(r))
        elif action == "add_channel":
            k = cmd["category"]
            r = cmd["record"].encode("utf-8")
            require(r.startswith(b"#EXTINF:") and r.endswith(b"\n") and len(split(r)[1]) == 1, "Invalid record")
            require(not split(r)[0] and group(r), "Invalid group")
            u = url(r)
            checked_url(u)
            require(not any(url(x) == u for rs in groups.values() for x in rs), "Existing URL")
            add(k,r); touched.add(name(r))
            owner_hashes.add(digest(u.encode()))
        elif action in ("delete_channel","move_channel","copy_to_categories","favorite_channel"):
            k,r = select(cmd)
            touched.add(name(r))
            if action != "delete_channel":
                owner_hashes.add(digest(url(r).encode()))
            if action == "delete_channel":
                target(k).remove(r)
            elif action == "move_channel":
                dest = cmd["category"]
                if dest not in groups:
                    create_category(dest)
                require(dest != k, "Same category")
                add(dest,r)
                target(k).remove(r)
            else:
                dests = cmd["categories"] if action == "copy_to_categories" else [cmd["category"]]
                require(isinstance(dests,list) and dests and len(set(dests))==len(dests), "Invalid destinations")
                for dest in dests:
                    if action == "favorite_channel":
                        require("FAVOR" in dest.upper(), "Not a favorite category")
                    add(dest,r)
        elif action == "reorder_categories":
            order = [resolve_category(k) for k in cmd["categories"]]
            require(len(order)==len(groups) and set(order)==set(groups), "Order must include every category exactly once")
            require(all(order.index(k)==list(groups).index(k) for k in protected), "Protected category position")
            groups = OrderedDict((k,groups[k]) for k in order)
            if roundtrip:
                ordered_data = header + b"".join(row for members in groups.values() for row in members)
                order_trace.append(digest(ordered_data))
        else:
            raise ValueError("Unsupported OWNER action")
    require(all(groups[k]==before[k] for k in protected), "Protected records changed")
    require(all(groups.values()), "Empty category cannot be represented in M3U")
    # Retain physical shard ownership, including previously appended groups.
    # A new logical category occupies the last unprotected OWNER shard,
    # never a new file. Protected shards retain their exact bytes and names.
    by_group = OrderedDict()
    for e,c in zip(entries,chunks):
        _, old_rows = split(c)
        k = logical(old_rows[0]).decode()
        members = list(dict.fromkeys(logical(x).decode() for x in old_rows))
        require(len(members) == 1 or not any(m in protected for m in members),
                "Protected mixed category shard")
        by_group.setdefault(k,[]).append((e,c))
    hosts = {}
    for k,parts in by_group.items():
        for e,c in parts:
            for row in split(c)[1]:
                member = logical(row).decode()
                if member != k:
                    require(member not in by_group and hosts.get(member,k)==k,
                            "Ambiguous mixed category layout")
                    hosts[member] = k
    new_groups = [k for k in groups if k not in by_group and k not in hosts]
    if new_groups:
        host = next((k for k in reversed(by_group)
                     if k not in protected and "ANA ARŞİV" not in k.upper()),None)
        require(host is not None, "No unprotected OWNER shard for new category")
        for k in new_groups:
            hosts[k] = host
    output_rows = []
    new_entries = []
    pending = {}
    for k,rs in groups.items():
        if k in hosts:
            continue
        if k not in protected:
            rs = [recount(r,len(rs)) for r in rs]
        extras = [recount(r,len(groups[m])) for m in groups if hosts.get(m)==k
                  for r in groups[m]]
        old_parts = by_group[k]
        offset = 0
        for i,(e,c) in enumerate(old_parts):
            end = len(rs) if i == len(old_parts)-1 else min(offset + e["records"], len(rs)-(len(old_parts)-i-1))
            piece = rs[offset:end]
            require(bool(piece), "Empty shard")
            if i == len(old_parts)-1:
                piece = piece + extras
            data = b"".join(piece)
            filename = "%04d.m3u" % len(new_entries)
            require(k not in protected or (filename==e["file"] and data==c), "Protected shard changed")
            # Match the canonical manifest's archive-label normalization.
            from v2.playlist_parts_manager import logical as manifest_group
            labels = list(dict.fromkeys(manifest_group(group(r).decode()) for r in piece))
            entry = dict(file=filename,group=labels[0],records=len(piece),sha256=digest(data))
            if len(labels)>1:
                entry["groups"] = labels
            new_entries.append(entry)
            pending[PARTS/filename] = data
            output_rows.extend(piece)
            offset = end
    require(len(output_rows)==sum(map(len,groups.values())), "Category membership lost")
    require(len(new_entries)==22, "Part count changed")
    output = header + b"".join(output_rows)
    require(header+b"".join(pending[PARTS/e["file"]] for e in new_entries)==output, "Rebuild mismatch")
    if roundtrip:
        require(order_trace[0] != digest(raw) and order_trace[1] == digest(raw) and output == raw,
                "Verification must change order and then exactly restore the playlist")
        require(all(pending[PARTS/e["file"]] == c for e,c in zip(entries,chunks)),
                "Verification changed a physical part")
        evidence = dict(commands=commands, base_sha256=digest(raw), ordered_sha256=order_trace,
                        records=len(rows), parts=len(entries),
                        manifest_sha256=digest((PARTS/"manifest.json").read_bytes()))
        receipt_path = ROOT / "v2/reports/owner-reorder-roundtrip.json"
        receipt_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        queue_path.write_text(json.dumps(dict(version=1,owner_override=False,base_sha256=None,commands=[]),
                                         indent=2)+"\n", encoding="utf-8")
        return
    require(output!=raw, "No effective changes")
    if audit_mode:
        require(len(output_rows)==len(rows) and sum(logical(r).decode()=="⚠️ ÇALIŞMAYANLAR" for r in output_rows)==139, "Quarantine count mismatch")
        def without_group(r):
            return re.sub(rb'group-title="[^"\r\n]+"', b'group-title=""', r, count=1)
        require(Counter(map(without_group, rows))==Counter(map(without_group, output_rows)), "Non-category content changed")
    manifest.update(entries=new_entries,total_records=len(output_rows),source_sha256=digest(output))
    receipt = dict(operation="owner_commands",owner_override=True,request="OWNER_DIRECT_COMMAND: apply explicit command queue",base_sha256=digest(raw),result_sha256=digest(output),channels=sorted(touched),command=dict(action="owner_commands",owner_override=True,commands=commands,base_count=len(rows),result_count=len(output_rows)))
    def encoded(obj):
        return (json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode()
    pending[ROOT/PLAY] = output
    pending[PARTS/"manifest.json"] = encoded(manifest)
    pending[ROOT/"v2/ibo_authorized_change.json"] = encoded(receipt)
    registry["url_sha256"] = sorted(owner_hashes)
    pending[registry_path] = encoded(registry)
    pending[queue_path] = encoded(dict(version=1,owner_override=False,base_sha256=None,commands=[]))
    for path,data in pending.items():
        path.write_bytes(data)
    print("Prepared local OWNER proposal:",len(output_rows),"records; required checks pending.")

if __name__=="__main__":
    import sys
    if sys.argv[1:] == ["--dry-run"]:
        from v2.owner_universal_engine import dry_run
        manifest = json.loads((PARTS / "manifest.json").read_text())
        parts = [(PARTS / entry["file"]).read_bytes() for entry in manifest["entries"]]
        queue = json.loads((ROOT / "v2/owner_command_queue.json").read_text())
        print(json.dumps(dry_run((ROOT / PLAY).read_bytes(), manifest, parts, queue), ensure_ascii=False))
    elif sys.argv[1:] == ["--queue"]:
        from v2.setup_scope_guard import require_setup_release
        require_setup_release("physical")
        apply_queue()
    elif len(sys.argv)==3 and sys.argv[1]=="--audit":
        from v2.setup_scope_guard import require_setup_release
        require_setup_release("physical")
        apply_queue(sys.argv[2])
    elif not sys.argv[1:]:
        from v2.setup_scope_guard import require_setup_release
        require_setup_release("physical")
        main()
    else:
        raise SystemExit("Use --dry-run for version-2 OWNER plans, --queue for version-1 commands, or no arguments for legacy restore.")
