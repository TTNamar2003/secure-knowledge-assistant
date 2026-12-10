from src.rag.document_chunker import chunk_documents
from src.rag.document_loader import load_documents

class DocumentIngestion:

    def __init__(self, embedding_service, chroma_store):
        self.embedding_service = embedding_service
        self.vector_store = chroma_store

    def ingest_directory(self, directory) -> int:
        document_list = load_documents(directory)
        chunks = chunk_documents(document_list)
        if chunks:
            texts = [chunk["content"] for chunk in chunks]
            embeddings = self.embedding_service.embed_documents(texts)
            return self.vector_store.add_chunks(chunks, embeddings, knowledge_base="company")
        return 0