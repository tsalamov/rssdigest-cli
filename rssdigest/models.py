"""Dataclasses for feed sources and deduplicated digest items."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone


def _utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


@dataclass(frozen=True)
class FeedSource:
    """A named feed URL read from the feeds file."""

    name: str
    url: str
    tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.url.startswith(("http://", "https://")):
            raise ValueError(f"unsupported feed url: {self.url!r}")


@dataclass(frozen=True)
class FeedItem:
    """A single entry parsed from a feed."""

    feed: str
    title: str
    link: str
    published: datetime
    summary: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "published", _utc(self.published))
        object.__setattr__(self, "title", " ".join(self.title.split()))

    @property
    def fingerprint(self) -> str:
        seed = f"{self.link}|{self.title}".lower().encode("utf-8")
        return hashlib.sha256(seed).hexdigest()[:16]

    def is_after(self, moment: datetime) -> bool:
        return self.published >= _utc(moment)


@dataclass
class Digest:
    """In-memory digest container with duplicate protection."""

    since: datetime
    items: list[FeedItem] = field(default_factory=list)

    def add(self, item: FeedItem) -> bool:
        if any(existing.fingerprint == item.fingerprint for existing in self.items):
            return False
        self.items.append(item)
        return True

    def sorted_items(self) -> list[FeedItem]:
        return sorted(self.items, key=lambda item: item.published, reverse=True)
