from datetime import datetime

from pydantic import BaseModel


class ContentItem(BaseModel):
    id: int | None = None
    title: str
    url: str
    source: str
    content_type: str
    description: str | None = None
    published_at: datetime | None = None


class ContentAnalysis(BaseModel):
    summary: str
    category: str
    relevance_score: int
    reason: str
