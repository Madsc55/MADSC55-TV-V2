"""Owner-authorized, SHA-bound command proposals. Never publish from a runner."""
import re
import unicodedata
from collections import Counter
from channel_command_engine import (grouped, lookup_category, operate, parts_for, record_url, record_name,
                                    resolve_selectors, set_label)
from playlist_parts_manager import checksum, split_records
from turkic_auto_pipeline import require_owner

def parse_command(text, expected_sha256):
    """Strict Turkish grammar; ambiguous free text must not mutate records."""
    if not isinstance(text, str) or not isinstance(expected_sha256, str) or not re.fullmatch(r"[a-f0-9]{64}", expected_sha256):
        raise ValueError("Exact owner command and playlist digest required")
    if len(text) > 16000 or any(unicodedata.category(c) in {"Cc", "Cf", "Cs"} for c in text):
        raise ValueError("Unsafe owner command text")
    text = text.strip()
    m = re.fullmatch(r'"([^"\n]+)" kanalını "([^"\n]+)" kategorisinin (başına|sonuna) (taşı|kopyala)', text)
    if not m:
        # Exact category-relative ordinal commands; never infer a channel by name.
        m = re.fullmatch(r'"([^"\n]+)" kategorisinin (\d+)\. sırasından (\d+)\. sırasına kadar olan kanalları "([^"\n]+)" kategorisinin (başına|sonuna) (taşı|kopyala)', text)
        if m:
            source, first, last, target, where, verb = m.groups()
            first, last = int(first), int(last)
            if first < 1 or last < first or last-first+1 > 2500:
                raise ValueError("Invalid owner range")
            spec = dict(authority="OWNER_DIRECT_COMMAND", request=text,
                        expected_sha256=expected_sha256, source=source,
                        range={"start":first,"end":last}, target=target,
                        action={"taşı":"move","kopyala":"copy"}[verb])
            if where == "başına":
                spec["position"] = 1
            return spec
        m = re.fullmatch(
            r'"([^"\n]+)" kategorisinin (\d+)\. sırasındaki kanalı '
            r'"([^"\n]+)" kategorisinin (başına|sonuna) (taşı|kopyala)', text)
        if m:
            source, ordinal, target, where, verb = m.groups()
            ordinal = int(ordinal)
            if ordinal < 1:
                raise ValueError("Invalid ordinal")
            spec = dict(authority="OWNER_DIRECT_COMMAND", request=text,
                        expected_sha256=expected_sha256, source=source,
                        channels=[{"position": ordinal}], target=target,
                        action={"taşı": "move", "kopyala": "copy"}[verb])
            if where == "başına":
                spec["position"] = 1
            return spec
        m = re.fullmatch(r'"([^"\n]+)" kategorisinin (\d+)\. sırasındaki kanalı (\d+)\. sıraya taşı', text)
        if m:
            source, ordinal, target = m.groups()
            if min(int(ordinal),int(target)) < 1:
                raise ValueError("Invalid ordinal")
            return dict(authority="OWNER_DIRECT_COMMAND", request=text,
                        expected_sha256=expected_sha256, source=source,
                        channels=[{"position":int(ordinal)}], position=int(target), action="reorder")
        m = re.fullmatch(r'"([^"\n]+)" kategorisinin (\d+)\. sırasındaki kanalı "([^"\n]+)" kategorisine kaldır', text)
        if m:
            source, ordinal, target = m.groups()
            if int(ordinal) < 1:
                raise ValueError("Invalid ordinal")
            return dict(authority="OWNER_DIRECT_COMMAND", request=text,
                        expected_sha256=expected_sha256, source=source,
                        channels=[{"position":int(ordinal)}], target=target, action="archive")
        m = re.fullmatch(r'"([^"\n]+)" kategorisinin (\d+)\. sırasındaki kanalın (adını|URL adresini|logosunu|EPG kimliğini) "([^"\n]+)" olarak değiştir', text)
        if m:
            source, ordinal, field, value = m.groups()
            if int(ordinal) < 1:
                raise ValueError("Invalid ordinal")
            field = {"adını":"name","URL adresini":"url","logosunu":"tvg-logo","EPG kimliğini":"tvg-id"}[field]
            return dict(authority="OWNER_DIRECT_COMMAND", request=text,
                        expected_sha256=expected_sha256, source=source,
                        channels=[{"position":int(ordinal)}], changes={field:value}, action="edit")
        m = re.fullmatch(
            r'"([^"\n]+)" kanalını "([^"\n]+)" adresiyle (?:ve "([^"\n]+)" logosuyla )?'
            r'(yeni )?"([^"\n]+)" kategorisine ekle', text)
        if m:
            name, address, logo, create_category, target = m.groups()
            spec = dict(authority="OWNER_DIRECT_COMMAND", request=text, expected_sha256=expected_sha256,
                        name=name, url=address, target=target, action="add")
            if logo is not None:
                spec["tvg-logo"] = logo
            if create_category:
                spec["create_category"] = True
            return spec
        m = re.fullmatch(r'"([^"\n]+)" kategorisini (gizle|kaldır|geri yükle)', text)
        if m:
            category, verb = m.groups()
            return dict(authority="OWNER_DIRECT_COMMAND", request=text,
                        expected_sha256=expected_sha256, category=category,
                        action={"gizle":"hide_category","kaldır":"hide_category","geri yükle":"restore_category"}[verb])
        m = re.fullmatch(r'"([^"\n]+)" ve "([^"\n]+)" kategorilerinin yerini değiştir', text)
        if m:
            return dict(authority="OWNER_DIRECT_COMMAND", request=text,
                        expected_sha256=expected_sha256, action="category_reorder",
                        swap=list(m.groups()))
        m = re.fullmatch(r'Kategorileri ("[^"\n]+"(?:\s*,\s*"[^"\n]+")*) sırasına göre düzenle', text)
        if m:
            order = re.findall(r'"([^"\n]+)"', m.group(1))
            return dict(authority="OWNER_DIRECT_COMMAND", request=text,
                        expected_sha256=expected_sha256, order=order, action="category_reorder")
        m = re.fullmatch(r'"([^"\n]+)" kategorisinin (\d+)\. sırasındaki kanalı sil', text)
        if m:
            source,ordinal = m.groups()
            if int(ordinal)<1:
                raise ValueError("Invalid ordinal")
            return dict(authority="OWNER_DIRECT_COMMAND",request=text,expected_sha256=expected_sha256,
                        source=source,channels=[{"position":int(ordinal)}],action="delete",reason="OWNER_DELETED")
        raise ValueError("Unsupported or ambiguous owner command")
    name, target, where, verb = m.groups()
    spec = dict(authority="OWNER_DIRECT_COMMAND", request=text,
                expected_sha256=expected_sha256, channels=[name],
                target=target, action={"taşı":"move","kopyala":"copy"}[verb])
    if where == "başına":
        spec["position"] = 1
    return spec

def bind_category_swap(raw, spec):
    """Expand a pair to the full existing order on the exact requested revision."""
    if "swap" not in spec:
        return spec
    require_owner(spec)
    if spec.get("action") != "category_reorder" or spec.get("expected_sha256") != checksum(raw):
        raise ValueError("Unbound category swap")
    pair = spec["swap"]
    if "order" in spec or not isinstance(pair, list) or len(pair) != 2:
        raise ValueError("Select exactly two existing categories")
    _, buckets, labels = grouped(raw)
    left, right = (lookup_category(name, buckets) for name in pair)
    if left == right:
        raise ValueError("Select two distinct categories")
    order = [labels[right if ident == left else left if ident == right else ident]
             for ident in buckets]
    bound = dict(spec, order=order)
    del bound["swap"]
    return bound


def _verify_transfer(raw, result, spec):
    """Check exact category membership, not just stream URL totals."""
    action = spec["action"]
    if action not in {"move", "copy", "archive"}:
        return

    def inventory(buckets):
        return Counter((group, set_label(record, "")) for group, records in buckets.items()
                       for record in records)

    _, before, _ = grouped(raw)
    _, after, _ = grouped(result)
    target_label = spec.get("target", "ANA ARŞİV" if action == "archive" else None)
    target = lookup_category(target_label, before)
    expected = inventory(before)
    for group, _, record in resolve_selectors(before, spec):
        identity = set_label(record, "")
        if action in {"move", "archive"}:
            expected[group, identity] -= 1
            expected[target, identity] += 1
        elif not expected[target, identity]:
            expected[target, identity] = 1
    if +expected != inventory(after):
        raise ValueError("Transfer changed an unselected record or category membership")


def proposal(raw, spec, statuses=None):
    require_owner(spec)
    result, status, report = operate(raw, spec, statuses)
    _verify_transfer(raw, result, spec)
    payloads, manifest = parts_for(result, checksum(raw))
    rebuilt = bytes.fromhex(manifest["header_hex"]) + b"".join(
        payloads[e["file"]] for e in manifest["entries"])
    if rebuilt != result:
        raise ValueError("Parts do not reconstruct playlist")
    before = Counter(record_url(r) for r in split_records(raw)[1])
    after = Counter(record_url(r) for r in split_records(result)[1])
    if any(after[u] < n for u,n in before.items()):
        raise ValueError("Unauthorized channel loss")
    return result, payloads, manifest, status, report

def filter_discovery(rows, blocked_hashes):
    """Reject blocked URLs before network testing. No raw URL in receipt."""
    from v2.shared_url_identity import url_hashes
    if blocked_hashes is None:
        raise ValueError("Archive exclusion index unavailable")
    return [r for r in rows if isinstance(r.get("url"), str) and r["url"].strip()
            and bool(url_hashes(r["url"])) and not (url_hashes(r["url"]) & blocked_hashes)]

def pending_positions(results, eligible_positions):
    """Keep unknown outcomes in a retry queue, without calling them dead."""
    allowed = set(eligible_positions)
    seen = set()
    pending = []
    for row in results:
        pos = row["position"]
        if pos not in allowed or pos in seen:
            raise ValueError("Invalid checkpoint occurrence")
        seen.add(pos)
        if row.get("classification") == "RECHECK_REQUIRED":
            pending.append(pos)
    return sorted(set(pending) | (allowed - seen))


def bind_exact_selectors(raw,spec):
    """Validate ordinal/range selections against the exact base, before any mutation."""
    require_owner(spec)
    if spec.get("expected_sha256")!=checksum(raw):
        raise ValueError("Stale selector revision")
    if spec["action"]=="category_reorder" and "order" in spec:
        _,buckets,_=grouped(raw)
        order=spec["order"]
        if not isinstance(order,list) or len(order)!=len(buckets) or len(set(lookup_category(n,buckets) for n in order))!=len(buckets):
            raise ValueError("Exact complete category order required")
    if spec["action"]=="edit" and "tvg-id" in spec.get("changes",{}):
        raise ValueError("EPG/TVG-ID changes out of scope")
    if spec["action"] not in {"move","copy","archive","edit","reorder","delete"}:
        return spec
    if spec["action"]=="delete" and "positions" in spec:
        positions = spec["positions"]
        rows = split_records(raw)[1]
        if ("channels" in spec or "range" in spec or not isinstance(positions,list)
                or not 1<=len(positions)<=2500 or any(type(p) is not int or not 1<=p<=len(rows) for p in positions)
                or len(set(positions))!=len(positions)):
            raise ValueError("Invalid or ambiguous deletion selection")
        if "source" in spec:
            from playlist_parts_manager import category
            from channel_command_engine import key
            source = lookup_category(spec["source"], grouped(raw)[1])
            if any(key(category(rows[p-1])) != source for p in positions):
                raise ValueError("Invalid or ambiguous deletion selection")
        return spec
    _,buckets,_=grouped(raw)
    selected=resolve_selectors(buckets,spec)
    if not selected or len(selected)>2500 or len({(g,p) for g,p,_ in selected})!=len(selected):
        raise ValueError("Ambiguous or oversized selection")
    if spec["action"]=="edit" and len(selected)!=1:
        raise ValueError("One exact metadata occurrence required")
    if spec["action"]=="reorder":
        if len(selected)!=1 or type(spec.get("position")) is not int or not 1<=spec["position"]<=len(buckets[selected[0][0]]):
            raise ValueError("Invalid reorder position")
    return spec
