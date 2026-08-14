"""Batch LLM processing for stored content items."""

from __future__ import annotations

from dataclasses import dataclass, field

from signal_ai.database.repositories import (
    get_recent_items,
    mark_content_item_processed,
    save_content_analysis,
)
from signal_ai.processing.llm import analyze_content


@dataclass
class ProcessingResult:
    total_items: int
    processed_count: int = 0
    failed_count: int = 0
    errors: list[str] = field(default_factory=list)


def process_recent_items(
    *,
    hours: int = 24,
    limit: int | None = None,
) -> ProcessingResult:
    """Analyze recent unprocessed content and mark successes as processed."""
    items = get_recent_items(hours=hours)

    if limit is not None:
        items = items[:limit]

    result = ProcessingResult(total_items=len(items))

    for item in items:
        if item.id is None:
            result.failed_count += 1
            result.errors.append(f"Content item has no database ID: {item.url}")
            continue

        try:
            analysis = analyze_content(item)
            save_content_analysis(item.id, analysis)
            mark_content_item_processed(item.id)
        except Exception as exc:
            result.failed_count += 1
            result.errors.append(f"Failed to process item {item.id}: {exc}")
            continue

        result.processed_count += 1

    return result
