from pathlib import Path

from src.embeddings.ollama_embeddings import OllamaEmbeddingService
from src.vectorstore.chroma_store import ChromaStore
from src.rag.document_ingestion import DocumentIngestion


def main():
    project_root = Path(__file__).resolve().parents[1]
    documents_dir = project_root / "data" / "raw" / "ttn-docs"

    print(f"Loading company documents from: {documents_dir}")

    embedding_service = OllamaEmbeddingService()
    chroma_store = ChromaStore()

    ingestion = DocumentIngestion(
        embedding_service=embedding_service,
        chroma_store=chroma_store
    )

    count = ingestion.ingest_directory(documents_dir)

    total = chroma_store.count(knowledge_base="company")

    print(f"Ingestion completed. Chunks processed: {count}")
    print(f"Total company chunks in ChromaDB: {total}")


if __name__ == "__main__":
    main()
