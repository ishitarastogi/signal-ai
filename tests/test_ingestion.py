"""Tests for ingestion behavior."""

from unittest.mock import patch

from signal_ai.ingestion.cleaning import clean_text
from signal_ai.ingestion.rss import fetch_rss_feed
from signal_ai.models import ContentItem


class FeedEntry(dict):
    def __getattr__(self, name: str):
        return self[name]


class ParsedFeed:
    def __init__(self, entries: list[FeedEntry]) -> None:
        self.entries = entries


def test_clean_text_strips_html_and_normalizes_whitespace() -> None:
    assert clean_text("<p>Hello <strong>world</strong></p>") == "Hello world"


def test_fetch_rss_feed_normalizes_posts() -> None:
    parsed_feed = ParsedFeed(
        entries=[
            FeedEntry(
                title="New GenAI Launch",
                link="https://example.com/posts/genai-launch",
                summary="<p>A useful launch summary.</p>",
                published_parsed=(2026, 8, 14, 10, 0, 0),
            )
        ]
    )

    with patch("signal_ai.ingestion.rss.feedparser.parse", return_value=parsed_feed):
        items = fetch_rss_feed(
            url="https://example.com/feed.xml",
            source="Example AI Blog",
        )

    assert len(items) == 1
    assert isinstance(items[0], ContentItem)
    assert items[0].id is None
    assert items[0].title == "New GenAI Launch"
    assert items[0].url == "https://example.com/posts/genai-launch"
    assert items[0].source == "Example AI Blog"
    assert items[0].content_type == "article"
    assert items[0].description == "<p>A useful launch summary.</p>"
    assert items[0].published_at is not None
