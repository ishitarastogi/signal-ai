"""
RSS ingestion connector for SignalAI.

Current MVP:
- Loads RSS sources from `config/sources.yaml`.
- Processes each configured source one at a time.
- Uses Feedparser to fetch and parse each RSS feed.
- Extracts fields such as title, URL, description, and publication date.
- Normalizes each RSS entry into a standardized `ContentItem` model.
- Returns a list of `ContentItem` objects for further processing.

Production evolution:
- Move RSS logic into a reusable connector architecture alongside
  YouTube, GitHub, and ATS connectors.
- Introduce a common connector interface/base class.
- Process independent sources concurrently where appropriate.
- Add retries, timeouts, rate-limit handling, and structured logging.
- Validate and monitor source responses and handle feed failures gracefully.
- Deduplicate items against previously ingested data in PostgreSQL.
- Track ingestion state so already-processed content is not fetched/processed again.

The current implementation intentionally keeps the ingestion layer simple
while establishing the core pattern: fetch → extract → normalize → return.
"""

from datetime import datetime
from pathlib import Path

import feedparser
import yaml

from signal_ai.models import ContentItem


CONFIG_PATH = Path("config/sources.yaml")


def load_sources() -> list[dict]:
    with open(CONFIG_PATH, "r") as file:
        config = yaml.safe_load(file)

    return config["rss_feeds"]


def fetch_rss_feed(url: str, source: str) -> list[ContentItem]:
    feed = feedparser.parse(url)

    items = []

    for entry in feed.entries:
        published_at = None

        if entry.get("published_parsed"):
            published_at = datetime(*entry.published_parsed[:6])

        item = ContentItem(
            title=entry.get("title", ""),
            url=entry.get("link", ""),
            source=source,
            content_type="article",
            description=entry.get("summary"),
            published_at=published_at,
        )

        items.append(item)

    return items


if __name__ == "__main__":
    sources = load_sources()

    for source in sources:
        items = fetch_rss_feed(
            url=source["url"],
            source=source["name"],
        )

        for item in items:
            print(item)
