import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from rssdigest.digest import build, parse_since, render
from rssdigest.models import Digest, FeedItem
from rssdigest.store import SeenStore


def item(title, link, when, feed="lobsters"):
    return FeedItem(feed=feed, title=title, link=link, published=when, summary="body")


class WindowTest(unittest.TestCase):
    def test_hours(self):
        now = datetime(2025, 6, 1, 12, tzinfo=timezone.utc)
        self.assertEqual(parse_since("24h", now).hour, 12)
        self.assertEqual(parse_since("2d", now).day, 30)

    def test_bad_window(self):
        with self.assertRaises(ValueError):
            parse_since("soon")
        with self.assertRaises(ValueError):
            parse_since("0h")


class DigestTest(unittest.TestCase):
    def test_dedupe_by_fingerprint(self):
        digest = Digest(since=datetime.now(timezone.utc))
        first = item("A", "https://lobste.rs/s/1", datetime.now(timezone.utc))
        twin = item("A", "https://lobste.rs/s/1", datetime.now(timezone.utc))
        self.assertTrue(digest.add(first))
        self.assertFalse(digest.add(twin))

    def test_build_filters_window_and_store(self):
        now = datetime(2025, 6, 1, 12, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            store = SeenStore(Path(tmp) / "seen.db")
            fresh = item("new", "https://lobste.rs/s/2", now)
            old = item("old", "https://lobste.rs/s/3", datetime(2025, 5, 1, tzinfo=timezone.utc))
            selected = build([fresh, old], parse_since("24h", now), store=store)
            self.assertEqual([entry.title for entry in selected], ["new"])
            again = build([fresh], parse_since("24h", now), store=store)
            self.assertEqual(again, [])


class RenderTest(unittest.TestCase):
    def test_empty_digest(self):
        now = datetime(2025, 6, 1, 12, tzinfo=timezone.utc)
        text = render([], now, title="Daily")
        self.assertIn("# Daily", text)
        self.assertIn("No new items.", text)

    def test_renders_entries(self):
        now = datetime(2025, 6, 1, 12, tzinfo=timezone.utc)
        text = render([item("A", "https://lobste.rs/s/1", now)], now)
        self.assertIn("## [A](https://lobste.rs/s/1)", text)
        self.assertIn("feed: lobsters", text)
