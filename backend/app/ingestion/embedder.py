
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Find and load the project's .env file
PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")


# Get the API key securely
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from the .env file")


# Connect to Gemini
client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            attempts=5,
            initial_delay=2,
            max_delay=30,
            exp_base=2,
            http_status_codes=[408, 429, 500, 502, 503, 504, 529]
        )
    )
)

MODEL_NAME = "gemini-embedding-001"


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Convert a list of text chunks into numerical embeddings.
    """

    if not texts:
        return []

    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT"
        )
    )

    return [embedding.values for embedding in response.embeddings]


def generate_query_embedding(query: str) -> list[float]:
    """
    Convert a user's question into a numerical embedding.
    """

    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=query,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    return response.embeddings[0].values
