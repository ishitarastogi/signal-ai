"""Deduplication helpers for normalized items."""
from signal_ai.models import ContentItem


def deduplicate_items(items: list[ContentItem]) -> list[ContentItem]:
    seen_urls = set()
    unique_items = []

    for item in items:
        if item.url in seen_urls:
            continue

        seen_urls.add(item.url)
        unique_items.append(item)

    return unique_items
