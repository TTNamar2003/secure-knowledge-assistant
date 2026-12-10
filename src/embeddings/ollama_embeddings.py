
import os
from typing import List

import ollama


class OllamaEmbeddingService:
    """Generate document and query embeddings using Ollama."""

    def __init__(self, model: str = None, batch_size: int = 32):
        self.model = model or os.getenv(
            "OLLAMA_EMBEDDING_MODEL",
            "nomic-embed-text"
        )
        self.batch_size = batch_size

    @staticmethod
    def _extract_embeddings(response):
        """Support both dictionary and object responses."""
        if isinstance(response, dict):
            return response["embeddings"]

        return response.embeddings

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple document chunks."""
        if not texts:
            return []

        all_embeddings = []

        for start in range(0, len(texts), self.batch_size):
            batch = texts[start:start + self.batch_size]

            prefixed_texts = [
                f"search_document: {text}"
                for text in batch
            ]

            response = ollama.embed(
                model=self.model,
                input=prefixed_texts
            )

            embeddings = self._extract_embeddings(response)

            if len(embeddings) != len(batch):
                raise ValueError(
                    "Number of embeddings does not match number of documents"
                )

            all_embeddings.extend(embeddings)

        return all_embeddings

    def embed_query(self, query: str) -> List[float]:
        """Generate an embedding for an employee's search query."""
        response = ollama.embed(
            model=self.model,
            input=f"search_query: {query}"
        )

        embeddings = self._extract_embeddings(response)

        if not embeddings:
            raise ValueError("Ollama returned an empty query embedding")

        return embeddings[0]
