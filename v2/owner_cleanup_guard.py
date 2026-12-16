"""Fail-closed protection for automatic cleanup, not explicit OWNER operations."""
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

_DISPLAY = re.compile(rb'^(?:[^",]|"[^"]*")*,(.*)$')

def protected_category(value):
    # Fold Turkish I/İ and remove decorative stars, flags and count suffixes.
    value = unicodedata.normalize("NFKD", value.translate(str.maketrans({"ı":"i","İ":"I"})))
    value = "".join(c for c in value if not unicodedata.combining(c)).casefold()
    key = " ".join(re.findall(r"[a-z0-9]+", value))
    return (re.fullmatch(r"favoriler(?:\s*[12])?", key) is not None
            or key == "calismayanlar" or "yabanci" in key
            or key in {"ana arsiv","ana arsivi","turk arsiv","turk arsivi"})

def protected_positions(records, registry=None):
    records = list(records)
    if registry is None:
        registry = json.loads(Path(__file__).with_name("owner_cleanup_protection.json").read_text(encoding="utf-8"))
    if registry.get("version") != 1:
        raise ValueError("Invalid OWNER protection registry")
    names = {name.strip().casefold() for name in registry["names"]}
    hashes = set(registry["url_sha256"])
    if __package__:
        from .shared_url_identity import normalized_url, url_hashes
    else:
        from shared_url_identity import normalized_url, url_hashes
    urls = defaultdict(list)
    protected = set()
    for pos, record in enumerate(records, 1):
        header = record.splitlines()[0]
        match = re.search(rb'group-title="([^"]*)"', header)
        category = re.sub(rb" \([0-9]+\)$", b"", match.group(1)) if match else b""
        display = _DISPLAY.match(header)
        if display is None:
            protected.add(pos)
            continue
        name = display[1].decode("utf-8", errors="replace").strip().casefold()
        values = [line.strip() for line in record.splitlines()[1:] if line.strip() and not line.startswith(b"#")]
        if len(values) != 1:
            protected.add(pos)
            continue
        url = values[0]
        identity = normalized_url(url.decode("utf-8", errors="replace"))
        if identity is None or not category:
            protected.add(pos)
        else:
            urls[identity].append((pos, category))
        if (name in names or hashlib.sha256(url).hexdigest() in hashes
                or bool(url_hashes(url.decode("utf-8", errors="replace")) & hashes)
                or b'owner-protected="true"' in header.lower()
                or protected_category(category.decode("utf-8", errors="replace"))):
            protected.add(pos)
    for occurrences in urls.values():
        # A URL-level proof is not occurrence-level evidence. Preserve
        # memberships and any non-byte-identical claims, including player
        # selectors/metadata, and propagate an explicit OWNER protection to
        # all equivalent occurrences. Only unprotected exact copies remain
        # eligible for the existing reviewed duplicate proposal.
        positions = {pos for pos, _ in occurrences}
        if (len({category for _, category in occurrences}) > 1
                or len({records[pos-1] for pos in positions}) > 1
                or protected.intersection(positions)):
            protected.update(positions)
    return protected
