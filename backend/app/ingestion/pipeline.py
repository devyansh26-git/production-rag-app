


from pathlib import Path

from pgvector.psycopg import register_vector

from backend.app.ingestion.doc_loader import load_pdf
from backend.app.ingestion.chunker import chunk_text
from backend.app.ingestion.embedder import generate_embeddings
from backend.app.database import get_connection


def ingest_pdf(file_path: str, original_filename: str | None = None):

    print("Starting document ingestion...")

    # 1. Extract text from PDF
    text = load_pdf(file_path)

    if not text or not text.strip():
        raise ValueError("The PDF contains no extractable text.")

    print("Text extracted:", len(text), "characters")

    # 2. Split text into chunks
    chunks = chunk_text(text)

    if not chunks:
        raise ValueError("No text chunks could be generated.")

    print("Total chunks:", len(chunks))

    # 3. Generate embeddings
    embeddings = generate_embeddings(chunks)

    if len(embeddings) != len(chunks):
        raise ValueError(
            "Number of embeddings does not match number of chunks."
        )

    print("Embeddings generated:", len(embeddings))

    # 4. Connect to PostgreSQL
    connection = get_connection()

    try:
        # Register pgvector adapter
        register_vector(connection)

        with connection.cursor() as cursor:

            # Preserve the original uploaded filename
            filename = original_filename or Path(file_path).name

            # 5. Store document information
            cursor.execute(
                """
                INSERT INTO documents (filename)
                VALUES (%s)
                RETURNING id;
                """,
                (filename,)
            )

            document_id = cursor.fetchone()[0]

            # 6. Store chunks, embeddings and keyword search vectors
            for index, (chunk, embedding) in enumerate(
                zip(chunks, embeddings)
            ):

                cursor.execute(
                    """
                    INSERT INTO document_chunks
                    (
                        document_id,
                        chunk_index,
                        content,
                        embedding,
                        search_vector
                    )
                    VALUES (
                        %s,
                        %s,
                        %s,
                        %s,
                        to_tsvector('english', %s)
                    );
                    """,
                    (
                        document_id,
                        index,
                        chunk,
                        embedding,
                        chunk
                    )
                )

        # 7. Save transaction
        connection.commit()

        print("Document saved successfully!")
        print("Document ID:", document_id)
        print("Chunks stored:", len(chunks))

        return {
            "document_id": document_id,
            "filename": filename,
            "chunks_stored": len(chunks)
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":

    pdf_path = "data/sample_documents/sample.pdf"

    result = ingest_pdf(pdf_path)

    print("Ingestion result:", result)
