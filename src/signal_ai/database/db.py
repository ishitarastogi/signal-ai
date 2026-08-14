"""Database connection setup."""
import psycopg


DATABASE_URL = (
    "postgresql://signal_ai:signal_ai@localhost:5433/signal_ai"
)


def get_connection():
    return psycopg.connect(DATABASE_URL)


if __name__ == "__main__":
    connection = get_connection()

    print("Connected to PostgreSQL!")

    connection.close()
