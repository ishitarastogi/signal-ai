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
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_tables()
    print("Database tables created!")
