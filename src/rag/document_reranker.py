from sentence_transformers import CrossEncoder
from src.config import CROSS_ENCODER_MODEL


def detect_policy_intent(question):
    normalized_question = question.lower()
    current_keywords = (
        "current", "currently", "latest", "present"
    )
    historical_keywords = (
        "previous", "previously", "old",
        "earlier", "historical", "prior"
    )
    historical = any(
        word in normalized_question
        for word in historical_keywords
    )
    current = any(
        word in normalized_question
        for word in current_keywords
    )
    if historical:
        return "historical"
    if current:
        return "current"
    return "current"


class DocumentReranker:
    def __init__(self, model_name=CROSS_ENCODER_MODEL):
        self.model = CrossEncoder(model_name)

    def rerank(self, question, results, top_k=5):
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        if not documents:
            return []

        pairs = [(question, document) for document in documents]
        scores = self.model.predict(pairs)

        reranked_results = []

        for document, metadata, distance, score in zip(
            documents, metadatas, distances, scores
        ):
            reranked_results.append({
                "content": document,
                "metadata": metadata,
                "vector_distance": distance,
                "rerank_score": float(score)
            })

        reranked_results.sort(
            key=lambda item: item["rerank_score"],
            reverse=True
        )

        return reranked_results[:top_k]

    def apply_policy_preference(self, reranked_results, intent):
        if intent not in ("current", "historical"):
            return reranked_results

        if intent == "current":
            return [
                item
                for item in reranked_results
                if "superseded" not in
                item["metadata"].get("status", "").lower()
            ]

        preferred_titles = set()

        for item in reranked_results:
            metadata = item["metadata"]
            title = metadata.get("document_title")
            status = metadata.get("status", "").lower()

            if intent == "current" and status == "current":
                preferred_titles.add(title)

            elif intent == "historical" and "superseded" in status:
                preferred_titles.add(title)

        filtered_results = []

        for item in reranked_results:
            metadata = item["metadata"]
            title = metadata.get("document_title")
            status = metadata.get("status", "").lower()

            if (
                intent == "current"
                and title in preferred_titles
                and "superseded" in status
            ):
                continue

            if (
                intent == "historical"
                and title in preferred_titles
                and status == "current"
            ):
                continue

            filtered_results.append(item)

        return filtered_results