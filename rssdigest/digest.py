"""Digest assembly, window parsing and Markdown rendering."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from .models import Digest, FeedItem

WINDOW = re.compile(r"^(?P<count>\d+)(?P<unit>[hdw])$")
UNITS = {"h": "hours", "d": "days", "w": "weeks"}


def parse_since(value: str, now: datetime | None = None) -> datetime:
    """Turn a window such as 24h, 7d or 2w into a UTC cutoff."""
    match = WINDOW.match(value.strip().lower())
    if not match:
        raise ValueError(f"bad window: {value!r}")
    count = int(match.group("count"))
    if count <= 0:
        raise ValueError("window must be positive")
    delta = timedelta(**{UNITS[match.group("unit")]: count})
    anchor = now or datetime.now(timezone.utc)
    return anchor - delta


def build(
    items: list[FeedItem],
    since: datetime,
    store=None,
    limit: int | None = None,
) -> list[FeedItem]:
    """Filter by window, drop duplicates, optionally cap the result."""
    digest = Digest(since=since)
    for item in items:
        if not item.is_after(since):
            continue
        if store is not None and store.has(item.fingerprint):
            continue
        if digest.add(item) and store is not None:
            store.remember(item)
    ordered = digest.sorted_items()
    if limit is not None:
        ordered = ordered[:limit]
    return ordered


def render(digest_items: list[FeedItem], since: datetime, title: str = "RSS digest") -> str:
    """Render selected items as a compact Markdown document."""
    stamp = since.strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"# {title}", "", f"_Window since {stamp}_", ""]
    if not digest_items:
        lines.append("No new items.")
        return "\n".join(lines) + "\n"
    for item in digest_items:
        lines.append(f"## [{item.title}]({item.link})")
        lines.append("")
        lines.append(f"- feed: {item.feed}")
        lines.append(f"- published: {item.published.strftime('%Y-%m-%d %H:%M')}")
        if item.summary:
            lines.append("")
            lines.append(item.summary.strip())
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
