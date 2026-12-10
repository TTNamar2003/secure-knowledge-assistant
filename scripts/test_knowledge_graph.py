from src.agent.graph import build_knowledge_graph
from src.embeddings.ollama_embeddings import OllamaEmbeddingService
from src.vectorstore.chroma_store import ChromaStore
from src.rag.document_retrieval import DocumentRetrieval
from src.rag.document_reranker import DocumentReranker
from src.rag.answer_generator import AnswerGenerator

embedding_service = OllamaEmbeddingService()
chroma_store = ChromaStore()

retrieval_service = DocumentRetrieval(
    embedding_service,
    chroma_store
)
document_reranker = DocumentReranker()
answer_generator = AnswerGenerator()
knowledge_graph = build_knowledge_graph(
    retrieval_service=retrieval_service,
    document_reranker=document_reranker,
    answer_generator=answer_generator
)

initial_state = {
    "question": "What is the exact monetary value of each emergency childcare voucher?",
    "employee_team": "hr",
    "rewritten_question": "",
    "retrieved_chunks": [],
    "retry_count": 0,
    "is_sufficient": False,
    "answer": ""
}

result = knowledge_graph.invoke(initial_state)

print("\n========== LANGGRAPH RESULT ==========")
print("Answer:", result["answer"])
print("Retry count:", result["retry_count"])
print("Evidence sufficient:", result["is_sufficient"])
print("Retrieved chunks:", len(result["retrieved_chunks"]))
print("======================================")