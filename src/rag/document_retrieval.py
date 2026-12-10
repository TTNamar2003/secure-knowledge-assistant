from src.security.access_control import allowed_teams


class DocumentRetrieval:
    def __init__(self, embedding_service, chroma_store):
        self.embedding_service = embedding_service
        self.chroma_store = chroma_store

    def retrieve(self, question, employee_team, n_results=5):
        try:
            team = allowed_teams(employee_team)
        except ValueError as error:
            raise ValueError(f"Access denied: {error}") from error

        question_embedding = self.embedding_service.embed_query(question)
        where = {
            "team": {
                "$in": team
            }
        }

        return self.chroma_store.search(
            question_embedding,
            knowledge_base="company",
            n_results=n_results,
            where=where,
        )