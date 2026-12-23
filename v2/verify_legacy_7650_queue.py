#!/usr/bin/env python3
"""Read-only, resumable verification of staged legacy stream URLs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "v2" / "arsiv"
PARTS = [ARCHIVE / f"eski_sistem_aktarim_adaylari_2026-11-16_parca_{i}.m3u8" for i in range(1, 5)]

def candidates():
    items = []
    for part in PARTS:
        lines = part.read_text(encoding="utf-8-sig").splitlines()
        for i, line in enumerate(lines):
            if line.startswith("#EXTINF:") and i + 1 < len(lines):
                url = lines[i + 1].strip()
                if url.startswith(("http://", "https://")):
                    items.append({"name": line.rsplit(",", 1)[-1], "url": url, "source": part.name})
    if len(items) != 7650 or len({x["url"] for x in items}) != 7650:
        raise RuntimeError("Legacy candidate archive count or uniqueness changed; fail closed")
    return items

def probe(url, timeout):
    raise ValueError("Retired legacy system: unpinned URL decoding is disabled")


def main():
    raise SystemExit("Retired legacy system; V2 setup does not run this scanner")

if __name__ == "__main__":
    main()
