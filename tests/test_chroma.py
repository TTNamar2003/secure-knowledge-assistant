"""Manual Chroma + Ollama smoke test. Run with: python tests/test_chroma.py"""

def main():
    from src.embeddings.ollama_embeddings import OllamaEmbeddingService
    from src.vectorstore.chroma_store import ChromaStore

    embedding_service = OllamaEmbeddingService()
    store = ChromaStore()

    chunks = [
        {
            "chunk_id": "test-hr-001",
            "content": "Employees are eligible for 24 days of annual leave.",
            "team": "hr",
            "version": "2",
            "status": "current",
            "source": "Leave Policy",
            "section": "Annual Leave"
        },
        {
            "chunk_id": "test-fin-001",
            "content": "Finance approval is required for budget requests.",
            "team": "finance",
            "version": "1",
            "status": "current",
            "source": "Budget Approval",
            "section": "Approval Process"
        }
    ]

    texts = [chunk["content"] for chunk in chunks]
    embeddings = embedding_service.embed_documents(texts)

    stored = store.add_chunks(
        chunks=chunks,
        embeddings=embeddings,
        knowledge_base="company"
    )

    print("Chunks stored:", stored)
    print("Total company chunks:", store.count("company"))

    question = "How many annual leave days can an employee take?"
    query_embedding = embedding_service.embed_query(question)

    results = store.search(
        query_embedding=query_embedding,
        knowledge_base="company",
        n_results=2
    )

    print("\nSearch results:")

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        print("\nDocument:", document)
        print("Metadata:", metadata)
        print("Distance:", distance)


if __name__ == "__main__":
    main()