import psycopg


DATABASE_URL = (
    "postgresql://signal_ai:signal_ai@localhost:5433/signal_ai"
)


def get_connection():
    return psycopg.connect(DATABASE_URL)


def create_tables():
    connection = get_connection()

    with connection.cursor() as cursor:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS content_items (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                url TEXT NOT NULL UNIQUE,
                source TEXT NOT NULL,
                content_type TEXT NOT NULL,
                description TEXT,
                published_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed_at TIMESTAMP
            );
            """
        )
        cursor.execute(
            """
            ALTER TABLE content_items
            ADD COLUMN IF NOT EXISTS processed_at TIMESTAMP;
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS content_analysis (
                id SERIAL PRIMARY KEY,
                content_item_id INTEGER NOT NULL UNIQUE
                    REFERENCES content_items(id) ON DELETE CASCADE,
                summary TEXT NOT NULL,
                category TEXT NOT NULL,
                relevance_score INTEGER NOT NULL,
                reason TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        cursor.execute(
            """
            DO $$
            BEGIN
                IF to_regclass('public.content_analyses') IS NOT NULL THEN
                    INSERT INTO content_analysis (
                        content_item_id,
                        summary,
                        category,
                        relevance_score,
                        reason,
                        created_at
                    )
                    SELECT
                        content_item_id,
                        summary,
                        category,
                        relevance_score,
                        reason,
                        created_at
                    FROM content_analyses
                    ON CONFLICT (content_item_id) DO NOTHING;
                END IF;
            END $$;
            """
        )

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_tables()
    print("Database tables created!")
