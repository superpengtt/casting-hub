#!/usr/bin/env python3
"""Fetch and deduplicate recent casting emails from Gmail via the `gmail` CLI."""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

CASTING_QUERY_TEMPLATE = (
    'newer_than:{days}d ('
    'from:mandy.com OR from:spotlight.com OR from:backstage.com OR '
    'from:starnow.com OR from:projectcasting.com OR from:castingnetworks.com OR '
    'from:actorsaccess.com OR from:spotlight OR '
    'subject:("Casting Alert" OR "Spotlight Link" OR "New Role Available" OR "Audition" OR "Self-Tape" OR "Casting Call")'
    ')'
)

NOISE_SENDERS = (
    "linkedin.com",
    "perfectworld.com",
    "noreply@github.com",
    "accounts.google.com",
)


def run_gmail_cmd(args: list[str]) -> str:
    proc = subprocess.run(
        ["gmail", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"gmail {' '.join(args)} failed ({proc.returncode}): {proc.stderr.strip()}")
    return proc.stdout


def extract_urls(text: str) -> list[str]:
    urls = re.findall(r"https?://[^\s<>\"'\)\]]+", text or "")
    seen = set()
    cleaned = []
    for u in urls:
        u = u.rstrip(".,;:!?")
        if u not in seen:
            seen.add(u)
            cleaned.append(u)
    return cleaned


def normalize_subject(subject: str) -> str:
    s = re.sub(r"\s+", " ", (subject or "").strip()).lower()
    return s


def parse_read_output(raw: str) -> list[dict]:
    """Parse `gmail readonly read` plain-text output into structured email dicts."""
    blocks = re.split(r"(?m)^--- Message \d+ ---\s*$", raw)
    emails = []
    for idx, block in enumerate(blocks):
        block = block.strip()
        if not block:
            continue
        lines = block.splitlines()
        headers = {}
        body_lines = []
        in_body = False
        for line in lines:
            if not in_body:
                if line.strip() == "---":
                    in_body = True
                    continue
                m = re.match(r"^(Message ID|ID|Thread ID|From|To|Date|Subject|Labels):\s*(.*)$", line)
                if m:
                    key = m.group(1).lower().replace(" ", "_")
                    headers[key] = m.group(2).strip()
                    continue
                if headers:
                    in_body = True
                    body_lines.append(line)
            else:
                body_lines.append(line)

        if not headers.get("subject") and not headers.get("from"):
            continue

        body = "\n".join(body_lines).strip()
        sender = headers.get("from", "")
        subject = headers.get("subject", "")
        date = headers.get("date", "")
        msg_id = headers.get("id") or headers.get("message_id") or f"msg-{idx}"

        emails.append({
            "id": msg_id,
            "from": sender,
            "subject": subject,
            "date": date,
            "body": body[:8000],
            "urls": extract_urls(body)[:25],
        })
    return emails


def fetch_emails(days: int, max_results: int) -> dict:
    query = CASTING_QUERY_TEMPLATE.format(days=days)
    raw = run_gmail_cmd(["readonly", "read", query, "--max", str(max_results)])
    parsed = parse_read_output(raw)

    deduped = []
    seen_keys = set()
    skipped_noise = 0
    skipped_dupes = 0

    for item in parsed:
        sender_low = item["from"].lower()
        if any(ns in sender_low for ns in NOISE_SENDERS):
            skipped_noise += 1
            continue

        # Deduplicate identical sender + subject + date (Mandy often sends 2 copies)
        dedupe_key = (
            sender_low.split("<")[-1].rstrip(">").strip(),
            normalize_subject(item["subject"]),
            item["date"][:16],
        )
        if dedupe_key in seen_keys:
            skipped_dupes += 1
            continue
        seen_keys.add(dedupe_key)
        deduped.append(item)

    return {
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "query": query,
        "raw_count": len(parsed),
        "deduped_count": len(deduped),
        "skipped_dupes": skipped_dupes,
        "skipped_noise": skipped_noise,
        "emails": deduped,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch and deduplicate casting emails from Gmail.")
    parser.add_argument("--days", type=int, default=2, help="Lookback window in days (default: 2)")
    parser.add_argument("--max", type=int, default=40, help="Max messages to read (default: 40)")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data" / "latest_emails.json",
        help="Output JSON path",
    )
    args = parser.parse_args()

    result = fetch_emails(args.days, args.max)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Fetched {result['raw_count']} emails -> {result['deduped_count']} unique "
        f"(dupes: {result['skipped_dupes']}, noise: {result['skipped_noise']}) -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
