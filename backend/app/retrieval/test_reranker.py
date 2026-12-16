
from backend.app.retrieval.hybrid_search import hybrid_search
from backend.app.retrieval.reranker import rerank_documents


question = "How do businesses forecast future outcomes?"

print("\nRunning hybrid search...")

candidates = hybrid_search(question, limit=10)

print("Retrieved candidates:", len(candidates))

print("\nRunning cross-encoder reranking...")

results = rerank_documents(
    question,
    candidates,
    top_k=5
)

print("\nRERANKED RESULTS\n")

for result in results:
    print("Chunk ID:", result["chunk_id"])
    print("Rerank score:", round(result["rerank_score"], 4))
    print("Content:", result["content"])
    print("-" * 60)
