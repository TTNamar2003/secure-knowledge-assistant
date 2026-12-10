
import json
from pathlib import Path
import chromadb


class ChromaStore:
    """Persistent vector storage for knowledge bases."""

    COLLECTIONS = {
        "company": "secure_company_knowledge",
    }

    def __init__(self, persist_directory="chroma_db"):
        project_root = Path(__file__).resolve().parents[2]
        db_path = project_root / persist_directory

        self.client = chromadb.PersistentClient(
            path=str(db_path)
        )

        self.collections = {}

        for key, name in self.COLLECTIONS.items():
            self.collections[key] = (
                self.client.get_or_create_collection(
                    name=name,
                    metadata={"hnsw:space": "cosine"}
                )
            )

    def _get_collection(self, knowledge_base):
        if knowledge_base not in self.collections:
            raise ValueError(
                f"Unknown knowledge base: {knowledge_base}"
            )

        return self.collections[knowledge_base]

    @staticmethod
    def _get_chunk_text(chunk):
        text = (
            chunk.get("content")
            or chunk.get("text")
            or chunk.get("chunk_text")
        )

        if not text:
            raise ValueError("Chunk text is missing")

        return text

    @staticmethod
    def _get_chunk_id(chunk):
        chunk_id = chunk.get("chunk_id") or chunk.get("id")

        if not chunk_id:
            raise ValueError("Chunk ID is missing")

        return str(chunk_id)

    @staticmethod
    def _prepare_metadata(chunk):
        metadata = dict(chunk.get("metadata") or {})

        excluded = {
            "content", "text", "chunk_text",
            "chunk_id", "id", "embedding", "metadata"
        }

        for key, value in chunk.items():
            if key not in excluded:
                metadata[key] = value

        # ChromaDB metadata values must be scalar.
        clean_metadata = {}

        for key, value in metadata.items():
            if value is None:
                continue

            if isinstance(value, (dict, list)):
                value = json.dumps(value)

            if isinstance(value, (str, int, float, bool)):
                clean_metadata[key] = value

        return clean_metadata

    def add_chunks(
        self,
        chunks,
        embeddings,
        knowledge_base="company"
    ):
        """Store document chunks and their embeddings."""

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match"
            )

        if not chunks:
            return

        collection = self._get_collection(knowledge_base)

        ids = [
            self._get_chunk_id(chunk)
            for chunk in chunks
        ]

        documents = [
            self._get_chunk_text(chunk)
            for chunk in chunks
        ]

        metadatas = [
            self._prepare_metadata(chunk)
            for chunk in chunks
        ]

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return len(ids)

    def search(
        self,
        query_embedding,
        knowledge_base="company",
        n_results=5,
        where=None
    ):
        """Find the most relevant document chunks."""

        collection = self._get_collection(knowledge_base)

        if collection.count() == 0:
            return []

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, collection.count()),
            where=where,
            include=["documents", "metadatas", "distances"]
        )

        return results

    def count(self, knowledge_base="company"):
        """Return the number of stored chunks."""
        return self._get_collection(knowledge_base).count()

    def get_document_section(
        self,
        document_id,
        section_path,
        knowledge_base="company",
        where=None
    ):
        """Retrieve a specific document section using metadata filters."""
        collection = self._get_collection(knowledge_base)
        if collection.count() == 0:
            return []
        filters = {
            "$and": [
                {"document_id": {"$eq": document_id}},
                {"section_path": {"$eq": section_path}}
            ]
        }
        if where:
            filters["$and"].append(where)

        results = collection.get(
            where=filters,
            include=["documents", "metadatas"]
        )

        chunks = []
        for document, metadata in zip(
            results["documents"],
            results["metadatas"]
        ):
            chunks.append({
                "content": document,
                "metadata": metadata
            })

        return chunks

    def list_sources(self, knowledge_base="company", where=None):
        """Return unique document sources from the knowledge base."""

        collection = self._get_collection(knowledge_base)

        if collection.count() == 0:
            return []

        results = collection.get(
            where=where,
            include=["metadatas"]
        )

        sources = {}

        for metadata in results["metadatas"]:
            document_id = metadata.get("document_id")
            version = metadata.get("version")

            if not document_id:
                continue

            # Keep different versions of the same document separate.
            source_key = (document_id, version)

            if source_key not in sources:
                sources[source_key] = {
                    "document_id": document_id,
                    "document_title": metadata.get("document_title"),
                    "team": metadata.get("team"),
                    "version": version,
                    "status": metadata.get("status"),
                    "date": metadata.get("date")
                }

        return list(sources.values())