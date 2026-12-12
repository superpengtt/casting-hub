#!/usr/bin/env python3
"""Enrich castings in data/castings.json with exact application deadlines from job pages."""

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "castings.json"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def fetch_deadline(url: str) -> str | None:
    if not url or not url.startswith("http"):
        return None
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as exc:
        print(f"  [warn] failed to fetch {url[:60]}...: {exc}", file=sys.stderr)
        return None

    for pat in (
        r'"validThrough"\s*:\s*"(\d{4}-\d{2}-\d{2})',
        r'"expires_utc"\s*:\s*"(\d{4}-\d{2}-\d{2})',
        r'"expires"\s*:\s*"(\d{4}-\d{2}-\d{2})',
    ):
        m = re.search(pat, html, re.I)
        if m:
            return m.group(1)
    return None


def main() -> int:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    updated = 0
    for c in data.get("castings", []):
        if c.get("status") == "expired":
            continue
        if c.get("deadline"):
            continue
        dl = fetch_deadline(c.get("apply_url", ""))
        if dl:
            c["deadline"] = dl
            updated += 1
            print(f"  [ok] {c['title']} -> deadline {dl}")
        else:
            print(f"  [--] {c['title']} -> no deadline found")

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done. Enriched {updated} castings with deadlines.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
