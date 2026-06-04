"""Command line entry point for the RSS digest builder."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from .digest import build, parse_since, render
from .models import FeedItem, FeedSource
from .store import SeenStore


def load_feeds(path: Path) -> list[FeedSource]:
    sources = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) == 1:
            sources.append(FeedSource(name=parts[0], url=parts[0]))
        else:
            sources.append(FeedSource(name=parts[0], url=parts[1], tags=tuple(parts[2:])))
    return sources


def load_items(path: Path) -> list[FeedItem]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    items = []
    for row in payload:
        items.append(
            FeedItem(
                feed=row["feed"],
                title=row["title"],
                link=row["link"],
                published=datetime.fromisoformat(row["published"]),
                summary=row.get("summary", ""),
            )
        )
    return items


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rssdigest", description=__doc__)
    parser.add_argument("feeds", type=Path, help="file listing one feed per line")
    parser.add_argument("--since", default="24h", help="window such as 24h, 7d, 2w")
    parser.add_argument("--items", type=Path, default=Path("items.json"))
    parser.add_argument("--db", type=Path, default=Path(".rssdigest.sqlite3"))
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--title", default="RSS digest")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--json", action="store_true", help="emit JSON instead of Markdown")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        since = parse_since(args.since)
        sources = load_feeds(args.feeds)
        items = load_items(args.items)
    except (OSError, ValueError, KeyError) as exc:
        print(f"rssdigest: {exc}", file=sys.stderr)
        return 2
    known = {source.name for source in sources}
    items = [item for item in items if not known or item.feed in known]
    store = SeenStore(args.db)
    selected = build(items, since, store=store, limit=args.limit)
    if args.json:
        body = json.dumps([item.__dict__ for item in selected], default=str, indent=2)
    else:
        body = render(selected, since, title=args.title)
    if args.output:
        args.output.write_text(body, encoding="utf-8")
    else:
        sys.stdout.write(body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
