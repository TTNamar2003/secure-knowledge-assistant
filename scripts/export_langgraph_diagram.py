"""Export a LangGraph diagram for docs and the Gradio Evaluation sidebar."""

from pathlib import Path

from src.embeddings.ollama_embeddings import OllamaEmbeddingService
from src.vectorstore.chroma_store import ChromaStore
from src.rag.document_retrieval import DocumentRetrieval
from src.rag.document_reranker import DocumentReranker
from src.rag.answer_generator import AnswerGenerator
from src.agent.graph import build_knowledge_graph

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS = PROJECT_ROOT / "docs"
PNG_PATH = DOCS / "langgraph_agent.png"
MMD_PATH = DOCS / "langgraph_agent.mmd"


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)

    embedding_service = OllamaEmbeddingService()
    chroma_store = ChromaStore()
    retrieval_service = DocumentRetrieval(embedding_service, chroma_store)
    document_reranker = DocumentReranker()
    answer_generator = AnswerGenerator()

    compiled = build_knowledge_graph(
        retrieval_service=retrieval_service,
        document_reranker=document_reranker,
        answer_generator=answer_generator,
    )

    graph = compiled.get_graph()

    try:
        png_bytes = graph.draw_mermaid_png()
        PNG_PATH.write_bytes(png_bytes)
        print(f"Wrote {PNG_PATH}")
    except Exception as error:
        print(f"PNG export failed ({error}); writing Mermaid source instead.")
        mmd = graph.draw_mermaid()
        MMD_PATH.write_text(mmd, encoding="utf-8")
        print(f"Wrote {MMD_PATH}")


if __name__ == "__main__":
    main()