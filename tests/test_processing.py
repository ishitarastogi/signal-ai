"""Tests for batch LLM processing."""

from signal_ai.models import ContentAnalysis, ContentItem
from signal_ai.processing import service


def test_process_recent_items_saves_analysis_then_marks_processed(monkeypatch) -> None:
    item = ContentItem(
        id=42,
        title="Useful AI post",
        url="https://example.com/useful-ai-post",
        source="Example",
        content_type="article",
        description="A practical AI article.",
    )
    analysis = ContentAnalysis(
        summary="A practical AI article.",
        category="GenAI",
        relevance_score=8,
        reason="Matches the user's interests.",
    )
    calls = []

    monkeypatch.setattr(service, "get_recent_items", lambda hours: [item])
    monkeypatch.setattr(service, "analyze_content", lambda content_item: analysis)
    monkeypatch.setattr(
        service,
        "save_content_analysis",
        lambda content_item_id, content_analysis: calls.append(
            ("save", content_item_id, content_analysis)
        ),
    )
    monkeypatch.setattr(
        service,
        "mark_content_item_processed",
        lambda content_item_id: calls.append(("mark", content_item_id)),
    )

    result = service.process_recent_items(hours=24)

    assert result.total_items == 1
    assert result.processed_count == 1
    assert result.failed_count == 0
    assert calls == [
        ("save", 42, analysis),
        ("mark", 42),
    ]
