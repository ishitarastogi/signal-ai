from datetime import datetime, timedelta

from signal_ai.database.db import get_connection
from signal_ai.models import ContentAnalysis, ContentItem


def save_content_item(item: ContentItem) -> None:
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            WITH inserted AS (
                INSERT INTO content_items (
                    title,
                    url,
                    source,
                    content_type,
                    description,
                    published_at
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (url) DO NOTHING
                RETURNING id
            )
            SELECT id FROM inserted
            UNION ALL
            SELECT id FROM content_items WHERE url = %s
            LIMIT 1;
            """,
            (
                item.title,
                item.url,
                item.source,
                item.content_type,
                item.description,
                item.published_at,
                item.url,
            ),
        )
        row = cursor.fetchone()

    if row is not None:
        item.id = row[0]

    connection.commit()
    connection.close()


def get_content_item_by_url(url: str) -> ContentItem | None:
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                id,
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

    return _content_item_from_row(row)


def get_unprocessed_items() -> list[ContentItem]:
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                id,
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

    return [_content_item_from_row(row) for row in rows]


def get_recent_items(hours: int = 24) -> list[ContentItem]:
    connection = get_connection()

    cutoff_time = datetime.now() - timedelta(hours=hours)

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                id,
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

    return [_content_item_from_row(row) for row in rows]


def save_content_analysis(
    content_item_id: int,
    analysis: ContentAnalysis,
) -> None:
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO content_analysis (
                content_item_id,
                summary,
                category,
                relevance_score,
                reason
            )
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (content_item_id) DO UPDATE SET
                summary = EXCLUDED.summary,
                category = EXCLUDED.category,
                relevance_score = EXCLUDED.relevance_score,
                reason = EXCLUDED.reason;
            """,
            (
                content_item_id,
                analysis.summary,
                analysis.category,
                analysis.relevance_score,
                analysis.reason,
            ),
        )

    connection.commit()
    connection.close()


def mark_content_item_processed(content_item_id: int) -> None:
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE content_items
            SET processed_at = CURRENT_TIMESTAMP
            WHERE id = %s;
            """,
            (content_item_id,),
        )

    connection.commit()
    connection.close()


def _content_item_from_row(row) -> ContentItem:
    return ContentItem(
        id=row[0],
        title=row[1],
        url=row[2],
        source=row[3],
        content_type=row[4],
        description=row[5],
        published_at=row[6],
    )


if __name__ == "__main__":
    items = get_recent_items()

    print(f"Recent unprocessed items: {len(items)}")

    for item in items:
        print(item.title)
