# rssdigest-cli

Offline digest builder for RSS items. Reads a feed list, filters a time
window, drops anything already seen in SQLite, and prints Markdown.

## Quick start

```
python -m rssdigest feeds.txt --since 24h --items items.json
```

From a clone:

```
git clone https://github.com/tsalamov/rssdigest-cli
cd rssdigest-cli
python -m rssdigest feeds.txt --since 7d --items items.json --output digest.md
```

## Flags

| flag | default | meaning |
| --- | --- | --- |
| `feeds` | required | file with one `name url` per line |
| `--since` | `24h` | window: `Nh`, `Nd`, `Nw` |
| `--items` | `items.json` | cached item list |
| `--db` | `.rssdigest.sqlite3` | seen-item store |
| `--limit` | none | cap rendered entries |
| `--title` | `RSS digest` | Markdown heading |
| `--output` | stdout | write digest to file |
| `--json` | off | emit JSON instead of Markdown |

Exit codes: `0` success, `2` bad window or unreadable input.

## Input

feeds.txt:

```
lobsters https://lobste.rs/rss
hn https://news.ycombinator.com/rss
```

items.json:

```
[
  {"feed": "lobsters", "title": "Rust 1.80", "link": "https://lobste.rs/s/abc123", "published": "2025-06-01T10:00:00+00:00"},
  {"feed": "hn", "title": "SQLite internals", "link": "https://news.ycombinator.com/item?id=1", "published": "2025-06-01T12:00:00+00:00"}
]
```

## Output

```
# RSS digest

_Window since 2025-05-31 12:00 UTC_

## [SQLite internals](https://news.ycombinator.com/item?id=1)

- feed: hn
- published: 2025-06-01 12:00
```

## Tests

```
python -m unittest discover -s tests -v
```
