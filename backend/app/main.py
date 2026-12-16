
import os
import tempfile
from pathlib import Path

from fastapi import UploadFile, File
from starlette.concurrency import run_in_threadpool

from backend.app.ingestion.pipeline import ingest_pdf
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.app.retrieval.search_pipeline import (
    retrieve_relevant_documents
)

from backend.app.generation.generation import (
    generate_answer,
    extract_cited_sources
)


app = FastAPI(
    title="Production RAG Application",
    description="An AI-powered document question-answering system",
    version="1.0.0"
)


# Request format
class QuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Question to ask about uploaded documents"
    )


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to our Production RAG Application!",
        "status": "Running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Document question-answering endpoint
@app.post("/ask")
def ask_question(request: QuestionRequest):

    try:
        question = request.question.strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty."
            )

        # Step 1: Retrieve and rerank relevant chunks
        retrieved_chunks = retrieve_relevant_documents(
            question,
            candidate_limit=10,
            final_limit=5
        )

        if not retrieved_chunks:
            return {
                "question": question,
                "answer": (
                    "I could not find relevant information "
                    "in the uploaded documents."
                ),
                "sources": []
            }

        # Step 2: Generate an answer using Gemini
        answer = generate_answer(
            question,
            retrieved_chunks
        )

        # Step 3: Prepare source information
        sources = extract_cited_sources(
    answer,
    retrieved_chunks
)
        # Step 4: Return the final response
        return {
            "question": question,
            "answer": answer,
            "sources": sources
        }

    except HTTPException:
        raise

    except Exception as error:
        print(f"RAG pipeline error: {error}")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your question."
        )
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    # 1. Check the filename and extension
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    temp_path = None

    try:
        # 2. Create a temporary file
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:

            temp_path = temp_file.name
            total_size = 0
            pdf_header = b""

            # 3. Read the uploaded file in small pieces
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                if not pdf_header:
                    pdf_header = chunk[:5]

                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="PDF size cannot exceed 10 MB."
                    )

                temp_file.write(chunk)

        # 4. Check that the file is actually a PDF
        if not pdf_header.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is not a valid PDF."
            )

        # 5. Run the ingestion pipeline
        result = await run_in_threadpool(
            ingest_pdf,
            temp_path,
            Path(file.filename).name
        )

        return {
            "message": "PDF uploaded and processed successfully.",
            **result
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print(f"Upload error: {error}")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing the PDF."
        )

    finally:
        # 6. Remove the temporary file
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        await file.close()
