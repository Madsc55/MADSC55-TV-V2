"""Revision-bound OWNER plan interpreter. No network, writes or deletion.

Natural-language interpretation belongs to the authenticated OWNER chat client.
It supplies a structured, ordered plan; unknown/ambiguous operations fail closed.
Visibility is a client preference, never removal from the canonical M3U.
"""
import re
import unicodedata
from collections import Counter, OrderedDict
from v2.playlist_parts_manager import split_records, category, logical, checksum, verified_parts

def require(ok, message):
    if not ok:
        raise ValueError(message)

def fold(value):
    value = unicodedata.normalize("NFKD", value.casefold().replace("ı", "i"))
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return " ".join(re.findall(r"[a-z0-9]+", value))

def group_key(label):
    return re.sub(r" \([0-9]+\)$", "", label)

def channel_name(row):
    return row.splitlines()[0].rsplit(b",", 1)[-1].decode("utf-8")

def identity(row):
    return re.sub(rb'group-title="[^"\r\n]+"', b'group-title=""', row, count=1)

def tag(row, label):
    return re.sub(rb'group-title="[^"\r\n]+"', lambda _: b'group-title="' + label.encode() + b'"', row, count=1)

ALIASES = {"hepsi": "ulusal hepsi", "ulusal": "ulusal hepsi",
           "favoriler1": "favoriler 1", "favoriler2": "favoriler 2",
           "turk arsivi": "turk arsivi", "yabanci arsiv": "yabanci arsivi",
           "ana arsivi": "ana arsiv", "calismayan": "calismayanlar"}
TOPICS = {
    "dini": ["dini", "kuran", "diyanet", "ilahiyat", "islam"],
    "spor": ["spor", "sport", "futbol", "basketbol"],
    "muzik": ["muzik", "music", "kral pop", "radyo tv"],
    "belgesel": ["belgesel", "documentary", "discovery", "nat geo"],
    "yerel": ["yerel", "local", "belediye"],
    "haber": ["haber", "news"],
    "cocuk": ["cocuk", "kids", "cartoon"],
    "sinema": ["sinema", "cinema", "movie", "film"],
}
def canonical_alias(value):
    key = fold(value)
    return ALIASES.get(key, key)

def contains_words(haystack, needle):
    return (" " + needle + " ") in (" " + haystack + " ")

def dry_run(raw, manifest, parts, queue):
    require(queue.get("version") == 2 and queue.get("owner_override") is True,
            "Explicit version-2 OWNER authorization required")
    require(queue.get("base_sha256") == checksum(raw), "Stale OWNER plan")
    commands = queue.get("commands")
    require(isinstance(commands, list) and commands, "Empty OWNER plan")
    require(len(parts) == len(manifest["entries"]) == 22, "Expected 22 parts")
    header, rows = split_records(raw)
    # source_sha256 binds the previous source; the queue and each part
    # bind the current canonical bytes. Never substitute one for the other.
    require(isinstance(manifest.get("source_sha256"),str)
            and re.fullmatch(r"[a-f0-9]{64}",manifest["source_sha256"])
            and manifest.get("version")==1
            and [e["file"] for e in manifest["entries"]]==[f"{i:04d}.m3u" for i in range(22)]
            and manifest["total_records"] == len(rows)
            and header.hex() == manifest["header_hex"]
            and header + b"".join(parts) == raw, "Base playlist mismatch")
    groups = OrderedDict()
    labels = {}
    for row in rows:
        k = group_key(category(row))
        groups.setdefault(k, []).append(row)
        labels[k] = category(row)
    original = {k: list(v) for k,v in groups.items()}
    protected = {k for k in groups if "yabanci" in fold(k) or fold(k) == "calismayanlar"}
    original_order = list(groups)
    hidden = set()
    traces = []
    def resolve(value):
        require(isinstance(value, str) and value.strip(), "Missing category")
        candidates = [k for k in groups if canonical_alias(k) == canonical_alias(value)]
        require(len(candidates) == 1, "Unknown or ambiguous category: " + value)
        return candidates[0]
    def destinations(cmd):
        values = cmd.get("categories")
        require(isinstance(values, list) and values, "Missing destination categories")
        ds = [resolve(x) for x in values]
        require(len(ds) == len(set(ds)) and not protected.intersection(ds), "Protected or duplicate destination")
        return ds
    for cmd in commands:
        require(isinstance(cmd, dict), "Invalid command")
        action = cmd.get("action")
        if action in ("by_names", "by_range", "match_smart"):
            source = resolve(cmd["source"])
            require(source not in protected, "Protected source")
            ds = destinations(cmd)
            require(source not in ds, "Source cannot be a destination")
            mode = cmd.get("mode", "copy")
            require(mode in ("copy", "move"), "Unsupported transfer mode")
            available = list(groups[source])
            if action == "by_range":
                start, end = cmd["start"], cmd["end"]
                require(type(start) is int and type(end) is int and 1 <= start <= end <= len(available), "Invalid source range")
                indices = list(range(start-1, end))
            elif action == "by_names":
                names = cmd["names"]
                require(isinstance(names, list) and names and all(isinstance(n,str) and fold(n) for n in names), "Invalid names")
                indices = []
                for n in names:
                    matches = [i for i,r in enumerate(available) if fold(channel_name(r)) == fold(n)]
                    require(len(matches) == 1, "Name must identify exactly one record: " + n)
                    indices += matches
                require(len(set(indices)) == len(indices), "Duplicate selection")
            else:
                keywords = cmd.get("keywords", [])
                require(isinstance(keywords,list) and all(isinstance(k,str) and fold(k) for k in keywords), "Invalid keywords")
                topic = fold(cmd.get("topic", ""))
                require(not topic or topic in TOPICS, "Unknown topic; provide explicit keywords")
                words = [fold(k) for k in keywords] + TOPICS.get(topic, [])
                require(bool(words), "Missing topic or keywords")
                indices = [i for i,r in enumerate(available) if any(contains_words(fold(channel_name(r)), w) for w in words)]
                require(bool(indices), "No matching records")
            chosen = [available[i] for i in indices]
            for dest in ds:
                known = {identity(r) for r in groups[dest]}
                for row in chosen:
                    if identity(row) not in known:
                        groups[dest].append(tag(row, labels[dest]))
                        known.add(identity(row))
            if mode == "move":
                selected = set(indices)
                groups[source] = [r for i,r in enumerate(available) if i not in selected]
                require(bool(groups[source]), "Empty canonical category not supported")
            traces.append(dict(action=action, source=source, destinations=ds, mode=mode,
                               selected=[checksum(r) for r in chosen], count=len(chosen)))
        elif action == "ibo_startup_order":
            first = [resolve("Favoriler 1"), resolve("Favoriler 2")]
            groups = OrderedDict((k,groups[k]) for k in first + [k for k in groups if k not in first])
            traces.append(dict(action=action, first=first))
        elif action == "reorder_categories":
            order = [resolve(k) for k in cmd["categories"]]
            require(len(order) == len(groups) and set(order) == set(groups), "Incomplete category order")
            groups = OrderedDict((k,groups[k]) for k in order)
            traces.append(dict(action=action, order=order))
        elif action == "archive_visibility":
            visible = cmd["visible"]
            require(type(visible) is bool, "Visibility must be boolean")
            allowed = {"ana arsiv","turk arsivi","yabanci arsivi","calismayanlar"}
            values = cmd["categories"]
            require(isinstance(values,list) and values, "Missing archive categories")
            for value in values:
                k = resolve(value)
                require(fold(k) in allowed, "Not an archive category")
                if visible:
                    hidden.discard(k)
                else:
                    hidden.add(k)
            traces.append(dict(action=action, visible=visible, categories=values))
        else:
            raise ValueError("Unsupported OWNER operation; no execution: " + str(action))
    require(all(groups[k] == original[k] for k in protected), "Protected records changed")
    # Keep the protected foreign shards byte-identical and at the same indices.
    # Mixed Turkish/quarantine shard stays together; its logical order cannot
    # be moved independently unless a future validated repartitioner supports it.
    hosts = OrderedDict()
    for entry, payload in zip(manifest["entries"], parts):
        require(checksum(payload) == entry["sha256"], "Part digest mismatch")
        _, block = split_records(payload)
        require(len(block) == entry["records"], "Part count mismatch")
        names = list(dict.fromkeys(group_key(category(r)) for r in block))
        actual = list(dict.fromkeys(logical(category(r)) for r in block))
        require(actual == entry.get("groups", [entry["group"]]), "Part labels mismatch")
        hosts.setdefault(names[0], []).append((entry, payload, names))
    mixed = {member: host for host, blocks in hosts.items()
             for _,_,names in blocks for member in names[1:]}
    order = list(groups)
    require(all(order.index(k) == order.index(host)+1 for k,host in mixed.items()),
            "Mixed shard categories must remain adjacent in current order")
    output_parts = []
    entries = []
    for k in order:
        if k in mixed:
            continue
        blocks = hosts[k]
        current = groups[k]
        if k not in protected:
            label = labels[k]
            if re.search(r" \([0-9]+\)$",label):
                label = group_key(label) + " (" + str(len(current)) + ")"
            current = [tag(r,label) for r in current]
        offset = 0
        for i,(old_entry,old_payload,names) in enumerate(blocks):
            end = len(current) if i == len(blocks)-1 else min(offset+old_entry["records"],len(current)-(len(blocks)-i-1))
            piece = current[offset:end]
            require(bool(piece), "Empty shard")
            if i == len(blocks)-1:
                for member in names[1:]:
                    piece += groups[member]
            payload = b"".join(piece)
            filename = "%04d.m3u" % len(entries)
            if k in protected:
                require(filename == old_entry["file"] and payload == old_payload, "Foreign shard position or bytes changed")
            actual = list(dict.fromkeys(logical(category(r)) for r in piece))
            entry = dict(file=filename, group=actual[0], records=len(piece), sha256=checksum(payload))
            if len(actual)>1:
                entry["groups"] = actual
            entries.append(entry)
            output_parts.append(payload)
            offset = end
    require(len(entries)==22, "Part count changed")
    output = header + b"".join(output_parts)
    _, final = split_records(output)
    old_ids, new_ids = Counter(map(identity,rows)), Counter(map(identity,final))
    # Every old record remains represented; copies may increase membership.
    # An existing identical destination is not permission to drop multiplicity.
    require(all(new_ids[k] >= n for k,n in old_ids.items()), "Record conservation failed")
    final_groups = [logical(category(r)) for r in final]
    require("YEDEKLER" in final_groups and "ANA ARŞİV" in final_groups, "Required archive missing")
    last = max(i for i,g in enumerate(final_groups) if g=="YEDEKLER")
    n = final_groups.count("ANA ARŞİV")
    require(final_groups[last+1:last+1+n] == ["ANA ARŞİV"]*n, "ANA ARŞİV must follow YEDEKLER")
    return dict(status="DRY_RUN_ONLY", base_sha256=checksum(raw), result_sha256=checksum(output),
                records_before=len(rows), records_after=len(final), parts=22, deleted=0,
                playlist_written=False, device_verified=False, visibility_applied=False,
                hidden_preferences=sorted(hidden), category_order=order, traces=traces,
                manifest=dict(manifest, entries=entries,total_records=len(final),source_sha256=checksum(output)))
