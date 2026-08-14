from datetime import datetime, timedelta

from signal_ai.database.db import get_connection
from signal_ai.models import ContentItem


def save_content_item(item: ContentItem) -> None:
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO content_items (
                title,
                url,
                source,
                content_type,
                description,
                published_at
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (url) DO NOTHING;
            """,
            (
                item.title,
                item.url,
                item.source,
                item.content_type,
                item.description,
                item.published_at,
            ),
        )

    connection.commit()
    connection.close()


def get_content_item_by_url(url: str) -> ContentItem | None:
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                title,
                url,
                source,
                content_type,
                description,
                published_at
            FROM content_items
            WHERE url = %s;
            """,
            (url,),
        )

        row = cursor.fetchone()

    connection.close()

    if row is None:
        return None

    return ContentItem(
        title=row[0],
        url=row[1],
        source=row[2],
        content_type=row[3],
        description=row[4],
        published_at=row[5],
    )


def get_unprocessed_items() -> list[ContentItem]:
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                title,
                url,
                source,
                content_type,
                description,
                published_at
            FROM content_items
            WHERE processed_at IS NULL
            ORDER BY published_at DESC;
            """
        )

        rows = cursor.fetchall()

    connection.close()

    return [
        ContentItem(
            title=row[0],
            url=row[1],
            source=row[2],
            content_type=row[3],
            description=row[4],
            published_at=row[5],
        )
        for row in rows
    ]


def get_recent_items(hours: int = 24) -> list[ContentItem]:
    connection = get_connection()

    cutoff_time = datetime.now() - timedelta(hours=hours)

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                title,
                url,
                source,
                content_type,
                description,
                published_at
            FROM content_items
            WHERE published_at >= %s
              AND processed_at IS NULL
            ORDER BY published_at DESC;
            """,
            (cutoff_time,),
        )

        rows = cursor.fetchall()

    connection.close()

    return [
        ContentItem(
            title=row[0],
            url=row[1],
            source=row[2],
            content_type=row[3],
            description=row[4],
            published_at=row[5],
        )
        for row in rows
    ]


if __name__ == "__main__":
    items = get_recent_items()

    print(f"Recent unprocessed items: {len(items)}")

    for item in items:
        print(item.title)
