
from pgvector.psycopg import register_vector

from backend.app.database import get_connection
from backend.app.ingestion.embedder import generate_query_embedding


def search_documents(question: str, limit: int = 5):

    print("Generating question embedding...")

    # 1. Convert user's question into an embedding
    query_embedding = generate_query_embedding(question)

    # 2. Connect to PostgreSQL
    connection = get_connection()

    try:
        register_vector(connection)

        with connection.cursor() as cursor:

            # 3. Find the most similar document chunks
            cursor.execute(
                """
                SELECT
                    d.filename,
                    dc.chunk_index,
                    dc.content,
                    dc.embedding <=> %s::vector AS distance
                FROM document_chunks dc
                JOIN documents d
                    ON d.id = dc.document_id
                ORDER BY dc.embedding <=> %s::vector
                LIMIT %s;
                """,
                (query_embedding, query_embedding, limit)
            )

            results = cursor.fetchall()

        return results

    finally:
        connection.close()


if __name__ == "__main__":

    question = "How do businesses forecast future outcomes?"

    results = search_documents(question)

    print("\nSEARCH RESULTS\n")

    for filename, chunk_index, content, distance in results:

        print("Document:", filename)
        print("Chunk:", chunk_index)
        print("Similarity distance:", round(distance, 4))
        print("Content:", content)
        print("-" * 60)
