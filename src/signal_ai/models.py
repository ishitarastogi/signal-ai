from datetime import datetime

from pydantic import BaseModel


class ContentItem(BaseModel):
    title: str
    url: str
    source: str
    content_type: str
    description: str | None = None
    published_at: datetime | None = None
