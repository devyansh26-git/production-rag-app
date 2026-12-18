# Production RAG Application

A document question-answering API built with **FastAPI, PostgreSQL + pgvector, Google Gemini, and Sentence Transformers**.

Upload a PDF, extract and chunk its text, generate embeddings, and store the chunks in PostgreSQL. For each question, the application combines vector similarity search with PostgreSQL full-text search using Reciprocal Rank Fusion (RRF), reranks candidates with a cross-encoder, and generates an answer grounded in retrieved content.

> **Project status:** This repository currently contains the Python backend and database configuration. A frontend is not included yet. This is a portfolio/learning project; review and harden it before production use.

## Features

- PDF upload through FastAPI (`/upload`), with a 10 MB limit and basic PDF validation.
- PDF text extraction using pypdf.
- Text chunking with configurable chunk size and overlap.
- Document and query embeddings using Google's `gemini-embedding-001`.
- PostgreSQL storage with pgvector.
- Hybrid retrieval: vector similarity plus PostgreSQL full-text search.
- Reciprocal Rank Fusion (RRF) to combine retrieval rankings.
- Cross-encoder reranking with `cross-encoder/ms-marco-MiniLM-L-6-v2`.
- Grounded answer generation using Gemini (`gemini-3.5-flash-lite`).
- Source citation extraction in API responses.

## Architecture

```text
PDF upload
   |
   v
FastAPI /upload
   |
   v
PDF text extraction (pypdf)
   |
   v
Chunking
   |
   v
Gemini embeddings
   |
   v
PostgreSQL + pgvector

Question
   |
   v
Gemini query embedding
   |
   +---- Vector similarity search
   |
   +---- PostgreSQL full-text search
   |
   v
Reciprocal Rank Fusion (RRF)
   |
   v
Cross-encoder reranking
   |
   v
Gemini grounded answer + source citations
   |
   v
FastAPI /ask
```

## Technology stack

- Python 3.12+
- FastAPI and Uvicorn
- PostgreSQL 16 with pgvector
- Psycopg 3
- Google Gen AI SDK
- Sentence Transformers
- pypdf
- Docker Compose

## Prerequisites


## Prerequisites

- Python 3.12 or newer
- Docker Desktop with Docker Compose
- A Google Gemini API key
- Tesseract OCR 5.x (required for extracting text from scanned PDFs and images)

### Installing Tesseract OCR

**Windows:**
1. Download the Windows installer from the [Tesseract OCR UB Mannheim page](https://github.com/UB-Mannheim/tesseract/wiki).
2. Install the 64-bit version.
3. Make sure English language data is installed.
4. Add the Tesseract installation directory to your Windows PATH.

**Linux (Ubuntu/Debian):**

```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr
```

## Local setup

### 1. Clone the repository

```bash
git clone https://github.com/devyansh26-git/production-rag-app.git
cd production-rag-app
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

Edit `.env` and enter your own Gemini API key and a strong local PostgreSQL password. **Never commit your real `.env` file or share its values.**

### 5. Start PostgreSQL with pgvector

```bash
docker compose up -d db
```

### 6. Initialize the database

Enable the pgvector extension:

```powershell
docker exec -it rag-postgres psql -U raguser -d ragdb -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

Create the tables:

```powershell
python -m backend.app.database
```

**Important schema note:** The current ingestion and hybrid-search code uses a `search_vector` column on `document_chunks`. The current table initializer does not create that column yet. For a fresh local database, add it after table initialization:

```powershell
docker exec -it rag-postgres psql -U raguser -d ragdb -c "ALTER TABLE document_chunks ADD COLUMN IF NOT EXISTS search_vector tsvector;"
```

### 7. Run the API

```powershell
python -m uvicorn backend.app.main:app --reload
```

The API will be available at:

- Home: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Basic application status |
| GET | `/health` | Health check |
| POST | `/upload` | Upload and ingest a PDF |
| POST | `/ask` | Ask a question about ingested documents |

### Upload a PDF

Open `/docs`, expand **POST /upload**, choose a PDF, and execute the request. The current endpoint accepts PDF files up to 10 MB.

### Ask a question

Send a JSON request to `POST /ask`:

```json
{
  "question": "What are the key responsibilities described in the uploaded document?"
}
```

The response includes the question, generated answer, and source metadata for citations identified in that answer.

## Environment variables

The root `.env` file uses:

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API key for embeddings and answer generation |
| `POSTGRES_PASSWORD` | Password for the PostgreSQL user configured in Docker Compose |

Other database connection settings are currently defined in `backend/app/database.py` and `docker-compose.yml`.

## Notes and limitations

- The first use of the cross-encoder may download model files.
- A valid Gemini API key is required for embedding generation and answer generation.
- Uploaded PDFs, local environment files, and virtual environments should remain excluded from Git.
- The current database configuration is for local development. Before public deployment, review schema migrations, authentication, rate limiting, logging, secret management, database networking, and upload handling.
- Do not commit real credentials, private documents, or personal data.

## Repository

https://github.com/devyansh26-git/production-rag-app
