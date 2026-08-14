import re

from signal_ai.models import ContentItem


def clean_content_item(item: ContentItem) -> ContentItem:
    title = clean_text(item.title)
    description = clean_text(item.description)

    return item.model_copy(
        update={
            "title": title,
            "description": description,
        }
    )


def clean_text(text: str | None) -> str | None:
    if not text:
        return None

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", "", text)

    # Remove extra whitespace
    text = " ".join(text.split())

    # Return None if nothing remains
    return text or None
