#!/usr/bin/env python3
"""Compare published Hugo content and send a single Web Push per article."""
import argparse
import csv
import json
import os
import re
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

ORIGIN = "suriyasonphu.com"
API_URL = "https://api.onesignal.com/notifications"
ARTICLE = re.compile(r"^content/posts?/(.+)\.md$", re.I)


def article_key(path):
    match = ARTICLE.fullmatch(path)
    if not match:
        return None
    stem = re.sub(r"\.(?:th|en)$", "", match.group(1), flags=re.I)
    return str(PurePosixPath(stem).parent) if PurePosixPath(stem).name in {"index", "_index"} else stem


def read_published(filename):
    groups = {}
    with open(filename, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"path", "title", "permalink", "kind"}.issubset(reader.fieldnames or []):
            raise ValueError("Missing Hugo CSV columns")
        for row in reader:
            if row["kind"] != "page":
                continue
            if key := article_key(row["path"]):
                groups.setdefault(key, []).append(row)
    return groups


def valid_url(url, public_dir):
    parts = urlsplit(url)
    if (parts.scheme, parts.netloc) != ("https", ORIGIN) or parts.query or parts.fragment:
        return False
    rel = PurePosixPath(unquote(parts.path).lstrip("/"))
    if not parts.path or ".." in rel.parts:
        return False
    if parts.path.endswith("/"):
        rel /= "index.html"
    return (Path(public_dir) / rel).is_file()


def plan(before, after, public_dir, renamed_paths=()):
    already_published = set(before)
    # A moved/renamed published file is not a new article.
    for old, new in renamed_paths:
        if article_key(old) in before:
            already_published.add(article_key(new))
    notices = []
    for key in sorted(after.keys() - already_published):
        published = [row for row in after[key] if valid_url(row["permalink"], public_dir)]
        if not published:
            continue
        # Prefer the primary Thai version; later translations share the same identity.
        chosen = min(published, key=lambda row: (row["path"].endswith(".en.md"), row["path"]))
        notices.append({"key": key, "title": chosen["title"], "url": chosen["permalink"]})
    return notices


def rename_pairs(filename):
    tokens = Path(filename).read_bytes().decode("utf-8").split("\0")
    cursor = 0
    while cursor < len(tokens) and tokens[cursor]:
        status, old = tokens[cursor:cursor + 2]
        cursor += 2
        if status.startswith(("C", "R")):
            new = tokens[cursor]
            cursor += 1
            if status.startswith("R"):
                yield old, new


def send_payload(app, notice):
    return {
        "app_id": app,
        "target_channel": "push",
        "included_segments": ["Subscribed Users"],
        "headings": {"en": "New on TECHFOR", "th": "บทความใหม่จาก TECHFOR"},
        "contents": {"en": notice["title"], "th": notice["title"]},
        "url": notice["url"],
        "idempotency_key": str(uuid.uuid5(uuid.UUID(app), notice["key"])),
    }


def fresh(iso_timestamp, now):
    age = now - datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
    return -timedelta(minutes=10) <= age <= timedelta(days=7)


def verify_online(url):
    with urllib.request.urlopen(url, timeout=15) as response:
        if response.status != 200 or response.geturl() != url:
            raise RuntimeError("Article URL is not live on the canonical domain: " + url)


def send(path):
    notices = json.loads(Path(path).read_text(encoding="utf-8"))
    if not notices:
        print("No new articles to notify.")
        return
    app, secret = os.environ.get("ONESIGNAL_APP_ID"), os.environ.get("ONESIGNAL_API_KEY")
    if not app or not secret:
        raise RuntimeError("Set the OneSignal app ID and API key before enabling sends.")
    for notice in notices:
        verify_online(notice["url"])
        request = urllib.request.Request(
            API_URL,
            json.dumps(send_payload(app, notice), ensure_ascii=False).encode("utf-8"),
            headers={"Authorization": "Key " + secret, "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                result = json.load(response)
        except urllib.error.HTTPError as exc:
            # Do not print the provider response or credentials to CI logs.
            raise RuntimeError(f"OneSignal returned HTTP {exc.code}; safe to retry with the same ID.") from None
        if result.get("errors"):
            raise RuntimeError("OneSignal did not accept the notification; check app/audience settings.")
        print("Provider accepted:" if result.get("id") else "No subscribed devices:", notice["url"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    compare = sub.add_parser("plan")
    for arg in ("before", "after", "diff", "public", "output", "timestamp"):
        compare.add_argument("--" + arg, required=True)
    deliver = sub.add_parser("send")
    deliver.add_argument("plan")
    args = parser.parse_args()
    if args.command == "send":
        send(args.plan)
        return
    notices = plan(read_published(args.before), read_published(args.after), args.public,
                   rename_pairs(args.diff)) if fresh(args.timestamp, datetime.now(timezone.utc)) else []
    Path(args.output).write_text(json.dumps(notices, ensure_ascii=False), encoding="utf-8")
    print(f"{len(notices)} new article(s) in notification plan.")


if __name__ == "__main__":
    main()
