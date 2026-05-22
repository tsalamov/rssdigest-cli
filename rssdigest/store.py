"""SQLite-backed seen store used to deduplicate items across runs."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from .models import FeedItem

SCHEMA = """
CREATE TABLE IF NOT EXISTS seen (
    fingerprint TEXT PRIMARY KEY,
    feed TEXT NOT NULL,
    title TEXT NOT NULL,
    link TEXT NOT NULL,
    published TEXT NOT NULL
);
"""


class SeenStore:
    """Small wrapper around a SQLite file that records rendered items."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.executescript(SCHEMA)
        return conn

    def has(self, fingerprint: str) -> bool:
        with closing(self.connect()) as conn:
            row = conn.execute(
                "SELECT 1 FROM seen WHERE fingerprint = ?", (fingerprint,)
            ).fetchone()
        return row is not None

    def remember(self, item: FeedItem) -> None:
        with closing(self.connect()) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO seen (fingerprint, feed, title, link, published)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    item.fingerprint,
                    item.feed,
                    item.title,
                    item.link,
                    item.published.isoformat(),
                ),
            )
            conn.commit()

    def count(self) -> int:
        with closing(self.connect()) as conn:
            row = conn.execute("SELECT COUNT(*) FROM seen").fetchone()
        return int(row[0]) if row else 0
