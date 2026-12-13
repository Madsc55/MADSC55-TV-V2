"""Fail-closed protection for automatic cleanup, not explicit OWNER operations."""
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

def protected_positions(records, registry=None):
    if registry is None:
        registry = json.loads(Path(__file__).with_name("owner_cleanup_protection.json").read_text(encoding="utf-8"))
    if registry.get("version") != 1:
        raise ValueError("Invalid OWNER protection registry")
    names = {name.strip().casefold() for name in registry["names"]}
    hashes = set(registry["url_sha256"])
    if __package__:
        from .shared_url_identity import normalized_url
    else:
        from shared_url_identity import normalized_url
    urls = defaultdict(list)
    protected = set()
    for pos, record in enumerate(records, 1):
        header = record.splitlines()[0]
        match = re.search(rb'group-title="([^"]*)"', header)
        category = re.sub(rb" \([0-9]+\)$", b"", match.group(1)) if match else b""
        name = header.rsplit(b",", 1)[-1].decode("utf-8", errors="replace").strip().casefold()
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
                or b'owner-protected="true"' in header.lower()
                or "YABANCI" in category.decode("utf-8", errors="replace").upper()):
            protected.add(pos)
    for occurrences in urls.values():
        if len({category for _, category in occurrences}) > 1:
            protected.update(pos for pos, _ in occurrences)
    return protected
