
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Load the project's .env file
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


# Read database password
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")

if not DB_PASSWORD:
    raise ValueError("POSTGRES_PASSWORD is missing from .env")


# Connect to PostgreSQL
def get_connection():
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="ragdb",
        user="raguser",
        password=DB_PASSWORD
    )


# Create database tables
def initialize_database():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id BIGSERIAL PRIMARY KEY,
                    filename TEXT NOT NULL,
                    uploaded_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS document_chunks (
                    id BIGSERIAL PRIMARY KEY,
                    document_id BIGINT REFERENCES documents(id)
                        ON DELETE CASCADE,
                    chunk_index INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    embedding VECTOR(3072),
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    UNIQUE (document_id, chunk_index)
                );
            """)

        connection.commit()
        print("Database tables created successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Run database initialization
if __name__ == "__main__":
    initialize_database()

