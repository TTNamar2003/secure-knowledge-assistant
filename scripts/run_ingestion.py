from src.embeddings.ollama_embeddings import OllamaEmbeddingService
from src.vectorstore.chroma_store import ChromaStore
from src.rag.document_reranker import DocumentReranker, detect_policy_intent
from src.rag.document_retrieval import DocumentRetrieval

embedding_service = OllamaEmbeddingService()
chroma_store = ChromaStore()

retrieval_service = DocumentRetrieval(embedding_service, chroma_store)
questions = [
    "What is the current annual leave entitlement?",
    "How many annual leave days were available under the previous policy?",
    "What is the employee back-to-work programme?",
]
reranker = DocumentReranker()

for question in questions:
    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    results = retrieval_service.retrieve(
        question=question,
        employee_team="hr",
        n_results=10
    )

    reranked_results = reranker.rerank(
        question=question,
        results=results,
        top_k=5
    )

    intent = detect_policy_intent(question)

    final_results = reranker.apply_policy_preference(
        reranked_results,
        intent
    )

    for rank, item in enumerate(final_results, start=1):
        print(
            rank,
            item["metadata"].get("document_title"),
            item["metadata"].get("status"),
            item["metadata"].get("version"),
            item["rerank_score"]
        )