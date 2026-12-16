
from sentence_transformers import CrossEncoder


# Load the cross-encoder model
MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

print("Loading cross-encoder model...")

reranker = CrossEncoder(MODEL_NAME)

print("Cross-encoder loaded successfully!")


def rerank_documents(question: str, documents: list, top_k: int = 5):
    """
    Reorder retrieved document chunks by relevance
    to the user's question.
    """

    if not documents:
        return []

    # Prepare question-document pairs
    pairs = [
        [question, document["content"]]
        for document in documents
    ]

    # Calculate relevance scores
    scores = reranker.predict(pairs)

    # Attach scores to documents
    ranked_documents = []

    for document, score in zip(documents, scores):
        result = document.copy()
        result["rerank_score"] = float(score)
        ranked_documents.append(result)

    # Sort from highest to lowest relevance
    ranked_documents.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked_documents[:top_k]
