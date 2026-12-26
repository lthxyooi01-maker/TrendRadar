#!/usr/bin/env python3
"""Export the latest raw crawl snapshot for the local C5 radar filter."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _clean_text(value: str | None, limit: int) -> str:
    return re.sub(r"\s+", " ", value or "").strip()[:limit]


def _stable_id(source_type: str, source: str, title: str) -> str:
    normalized = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", title.lower())
    raw = f"{source_type}|{source}|{normalized}"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def _latest_db(directory: Path) -> Path | None:
    files = sorted(directory.glob("*.db"), key=lambda path: path.name)
    return files[-1] if files else None


def _read_news(output_dir: Path) -> list[dict[str, Any]]:
    db_path = _latest_db(output_dir / "news")
    if db_path is None:
        return []

    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        latest = connection.execute(
            "SELECT MAX(crawl_time) FROM crawl_records"
        ).fetchone()[0]
        if not latest:
            return []

        rows = connection.execute(
            """
            SELECT
                news_items.id,
                news_items.title,
                news_items.platform_id,
                platforms.name AS source_name,
                news_items.rank,
                news_items.url,
                news_items.mobile_url,
                news_items.first_crawl_time,
                news_items.last_crawl_time,
                news_items.created_at
            FROM news_items
            LEFT JOIN platforms ON platforms.id = news_items.platform_id
            WHERE news_items.last_crawl_time = ?
            ORDER BY news_items.platform_id, news_items.rank, news_items.id
            """,
            (latest,),
        ).fetchall()

    items: list[dict[str, Any]] = []
    for row in rows:
        source = _clean_text(row["source_name"] or row["platform_id"], 80)
        title = _clean_text(row["title"], 300)
        if not title:
            continue
        items.append(
            {
                "id": _stable_id("hotlist", source, title),
                "source_type": "hotlist",
                "source": source,
                "title": title,
                "url": _clean_text(row["url"] or row["mobile_url"], 1000),
                "rank": row["rank"],
                "summary": "",
                "published_at": "",
                "first_seen": _clean_text(row["first_crawl_time"], 40),
                "crawl_time": _clean_text(row["last_crawl_time"], 40),
                "db_file": db_path.name,
            }
        )
    return items


def _read_rss(output_dir: Path) -> list[dict[str, Any]]:
    db_path = _latest_db(output_dir / "rss")
    if db_path is None:
        return []

    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        latest = connection.execute(
            "SELECT MAX(crawl_time) FROM rss_crawl_records"
        ).fetchone()[0]
        if not latest:
            return []

        rows = connection.execute(
            """
            SELECT
                rss_items.id,
                rss_items.title,
                rss_items.feed_id,
                rss_feeds.name AS source_name,
                rss_items.url,
                rss_items.published_at,
                rss_items.summary,
                rss_items.first_crawl_time,
                rss_items.last_crawl_time
            FROM rss_items
            LEFT JOIN rss_feeds ON rss_feeds.id = rss_items.feed_id
            WHERE rss_items.last_crawl_time = ?
            ORDER BY rss_items.feed_id, rss_items.id
            """,
            (latest,),
        ).fetchall()

    items: list[dict[str, Any]] = []
    for row in rows:
        source = _clean_text(row["source_name"] or row["feed_id"], 80)
        title = _clean_text(row["title"], 300)
        if not title:
            continue
        items.append(
            {
                "id": _stable_id("rss", source, title),
                "source_type": "rss",
                "source": source,
                "title": title,
                "url": _clean_text(row["url"], 1000),
                "rank": None,
                "summary": _clean_text(row["summary"], 260),
                "published_at": _clean_text(row["published_at"], 60),
                "first_seen": _clean_text(row["first_crawl_time"], 40),
                "crawl_time": _clean_text(row["last_crawl_time"], 40),
                "db_file": db_path.name,
            }
        )
    return items


def build_snapshot(output_dir: Path) -> dict[str, Any]:
    hotlist = _read_news(output_dir)
    rss = _read_rss(output_dir)
    items = hotlist + rss
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "counts": {
            "hotlist": len(hotlist),
            "rss": len(rss),
            "total": len(items),
        },
        "items": items,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export the latest TrendRadar crawl snapshot for C5."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="TrendRadar output directory (default: output).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/c5/latest.json"),
        help="Destination JSON file (default: output/c5/latest.json).",
    )
    args = parser.parse_args()

    snapshot = build_snapshot(args.output_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        "Exported C5 snapshot: "
        f"{snapshot['counts']['total']} items "
        f"(hotlist={snapshot['counts']['hotlist']}, rss={snapshot['counts']['rss']}) "
        f"to {args.output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
