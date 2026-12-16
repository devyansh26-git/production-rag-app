

from backend.app.database import get_connection
from backend.app.ingestion.embedder import generate_query_embedding
from pgvector.psycopg import register_vector


def hybrid_search(question: str, limit: int = 5):
    connection = get_connection()

    try:
        register_vector(connection)

        # Generate the question embedding
        query_embedding = generate_query_embedding(question)

        with connection.cursor() as cursor:

            # 1. Vector semantic search
            cursor.execute(
                """
                SELECT
                    dc.id,
                    dc.content,
                    dc.document_id,
                    dc.chunk_index,
                    d.filename
                FROM document_chunks dc
                JOIN documents d
                    ON d.id = dc.document_id
                ORDER BY dc.embedding <=> %s::vector
                LIMIT %s;
                """,
                (query_embedding, limit)
            )

            vector_results = cursor.fetchall()

            # 2. Keyword search
            cursor.execute(
                """
                SELECT
                    dc.id,
                    dc.content,
                    dc.document_id,
                    dc.chunk_index,
                    d.filename
                FROM document_chunks dc
                JOIN documents d
                    ON d.id = dc.document_id
                WHERE dc.search_vector @@
                    websearch_to_tsquery('english', %s)
                ORDER BY ts_rank_cd(
                    dc.search_vector,
                    websearch_to_tsquery('english', %s)
                ) DESC
                LIMIT %s;
                """,
                (question, question, limit)
            )

            keyword_results = cursor.fetchall()

        # 3. Reciprocal Rank Fusion (RRF)
        scores = {}
        chunk_data = {}

        k = 60

        for rank, row in enumerate(vector_results, start=1):
            chunk_id, content, document_id, chunk_index, filename = row

            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)

            chunk_data[chunk_id] = {
                "chunk_id": chunk_id,
                "document_id": document_id,
                "chunk_index": chunk_index,
                "filename": filename,
                "content": content
            }

        for rank, row in enumerate(keyword_results, start=1):
            chunk_id, content, document_id, chunk_index, filename = row

            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)

            chunk_data[chunk_id] = {
                "chunk_id": chunk_id,
                "document_id": document_id,
                "chunk_index": chunk_index,
                "filename": filename,
                "content": content
            }

        # 4. Sort results by combined RRF score
        ranked_results = sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

        return [
            {
                **chunk_data[chunk_id],
                "score": round(score, 6)
            }
            for chunk_id, score in ranked_results[:limit]
        ]

    finally:
        connection.close()


if __name__ == "__main__":
    question = "How do businesses forecast future outcomes?"

    results = hybrid_search(question, limit=5)

    for result in results:
        print("\nFilename:", result["filename"])
        print("Document ID:", result["document_id"])
        print("Chunk ID:", result["chunk_id"])
        print("Chunk Index:", result["chunk_index"])
        print("RRF Score:", result["score"])
        print("Content:", result["content"])
        print("-" * 60)
