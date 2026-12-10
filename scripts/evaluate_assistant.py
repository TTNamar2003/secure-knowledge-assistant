from src.rag.document_assistant import DocumentAssistant
from src.rag.document_reranker import DocumentReranker
from src.rag.document_retrieval import DocumentRetrieval
from src.rag.answer_generator import AnswerGenerator
from src.embeddings.ollama_embeddings import OllamaEmbeddingService
from src.vectorstore.chroma_store import ChromaStore

embedding_service = OllamaEmbeddingService()
chroma_store = ChromaStore()

retrieval_service = DocumentRetrieval(embedding_service, chroma_store)
document_reranker = DocumentReranker()
answer_generator = AnswerGenerator()
assistant = DocumentAssistant(retrieval_service, document_reranker, answer_generator)

question = "What is the severance payment formula, including how partial years of service are calculated?"
employee_team = "hr"
answer = assistant.ask(question, employee_team)
print(answer)