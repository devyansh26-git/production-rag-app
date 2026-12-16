
from backend.app.retrieval.hybrid_search import hybrid_search
from backend.app.retrieval.reranker import rerank_documents


def retrieve_relevant_documents(
    question: str,
    candidate_limit: int = 10,
    final_limit: int = 5
):
    print("\n1. Running hybrid search...")

    candidates = hybrid_search(
        question,
        limit=candidate_limit
    )

    print("Candidates retrieved:", len(candidates))

    print("\n2. Running cross-encoder reranking...")

    results = rerank_documents(
        question,
        candidates,
        top_k=final_limit
    )

    print("Final documents selected:", len(results))

    return results


if __name__ == "__main__":

    question = "How do businesses forecast future outcomes?"

    results = retrieve_relevant_documents(question)

    print("\nFINAL RETRIEVED DOCUMENTS\n")

    for result in results:
        print("Chunk ID:", result["chunk_id"])
        print("Rerank score:", round(result["rerank_score"], 4))
        print("Content:", result["content"])
        print("-" * 60)
