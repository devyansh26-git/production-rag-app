
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Load the project's .env file
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


# Read database password
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")


# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL")

DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")

# Connect to PostgreSQL
def get_connection():

    if DATABASE_URL:
        return psycopg.connect(DATABASE_URL)

    if not DB_PASSWORD:
        raise ValueError(
            "Set DATABASE_URL or POSTGRES_PASSWORD."
        )

    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "ragdb"),
        user=os.getenv("POSTGRES_USER", "raguser"),
        password=DB_PASSWORD
    )

# Create database tables and indexes
def initialize_database():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # 1. Enable pgvector extension
            cursor.execute("""
                CREATE EXTENSION IF NOT EXISTS vector;
            """)

            # 2. Create documents table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id BIGSERIAL PRIMARY KEY,
                    filename TEXT NOT NULL,
                    uploaded_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)
# Add file path column for storing original PDFs
            cursor.execute("""
                ALTER TABLE documents
                ADD COLUMN IF NOT EXISTS file_path TEXT;
            """)
            # 3. Create document_chunks table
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

            # 4. Add keyword search column
            # Also works with an existing database
            cursor.execute("""
                ALTER TABLE document_chunks
                ADD COLUMN IF NOT EXISTS search_vector TSVECTOR;
            """)

            # 5. Create GIN index for keyword searches
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_document_chunks_search
                ON document_chunks USING GIN (search_vector);
            """)

        # Save database changes
        connection.commit()

        print("Database initialized successfully!")
        print("pgvector extension enabled.")
        print("Documents table ready.")
        print("Document chunks table ready.")
        print("Keyword search column ready.")
        print("GIN index ready.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Run database initialization
if __name__ == "__main__":
    initialize_database()

