import os

import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from src.embeddings.ollama_embeddings import OllamaEmbeddingService
from src.vectorstore.chroma_store import ChromaStore
from src.rag.document_retrieval import DocumentRetrieval
from src.rag.document_reranker import (
    DocumentReranker,
    detect_policy_intent
)
from src.security.access_control import allowed_teams
from src.security.mcp_auth import (
    get_current_employee_team,
    MCPAPIKeyMiddleware
)
from src.security.audit_logger import log_tool_call

_DEFAULT_MCP_ALLOWED_HOSTS = [
    "127.0.0.1:8001",
    "localhost:8001",
    "mcp:8001",
    "host.docker.internal:8001",
]


def _mcp_allowed_hosts() -> list[str]:
    raw = os.getenv("MCP_ALLOWED_HOSTS")
    if raw:
        return [host.strip() for host in raw.split(",") if host.strip()]
    return _DEFAULT_MCP_ALLOWED_HOSTS


mcp = FastMCP(
    name="Secure Knowledge Assistant",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=_mcp_allowed_hosts(),
    ),
)

# Initialize dependencies
embedding_service = OllamaEmbeddingService()
chroma_store = ChromaStore()

retrieval_service = DocumentRetrieval(
    embedding_service,
    chroma_store
)

document_reranker = DocumentReranker()


@mcp.tool()
def search_knowledge(question: str) -> list[dict]:
    """Search company knowledge documents accessible to the authenticated team."""

    employee_team = get_current_employee_team()

    try:
        retrieved_results = retrieval_service.retrieve(
            question=question,
            employee_team=employee_team,
            n_results=10
        )

        reranked_results = document_reranker.rerank(
            question=question,
            results=retrieved_results,
            top_k=10
        )

        intent = detect_policy_intent(question)

        final_results = document_reranker.apply_policy_preference(
            reranked_results,
            intent
        )

        log_tool_call(
            team=employee_team,
            tool="search_knowledge",
            query=question,
            outcome="success" if final_results else "no_results",
            result_count=len(final_results)
        )

        return final_results

    except Exception:
        log_tool_call(
            team=employee_team,
            tool="search_knowledge",
            query=question,
            outcome="error"
        )
        raise


@mcp.tool()
def get_document_section(
    document_id: str,
    section_path: str
) -> list[dict]:
    """Retrieve a document section accessible to the authenticated team."""

    employee_team = get_current_employee_team()

    try:
        team_filters = {
            "$in": allowed_teams(employee_team)
        }

        results = chroma_store.get_document_section(
            document_id=document_id,
            section_path=section_path,
            where={"team": team_filters}
        )

        log_tool_call(
            team=employee_team,
            tool="get_document_section",
            query=f"{document_id} | {section_path}",
            outcome="success" if results else "no_results",
            result_count=len(results)
        )

        return results

    except Exception:
        log_tool_call(
            team=employee_team,
            tool="get_document_section",
            query=f"{document_id} | {section_path}",
            outcome="error"
        )
        raise


@mcp.tool()
def list_sources() -> list[dict]:
    """List company knowledge sources accessible to the authenticated team."""

    employee_team = get_current_employee_team()

    try:
        team_filters = {
            "$in": allowed_teams(employee_team)
        }

        sources = chroma_store.list_sources(
            knowledge_base="company",
            where={"team": team_filters}
        )

        log_tool_call(
            team=employee_team,
            tool="list_sources",
            query=None,
            outcome="success" if sources else "no_results",
            result_count=len(sources)
        )

        return sources

    except Exception:
        log_tool_call(
            team=employee_team,
            tool="list_sources",
            query=None,
            outcome="error"
        )
        raise


# Build the Streamable HTTP application and protect it.
mcp_http_app = mcp.streamable_http_app()

app = MCPAPIKeyMiddleware(mcp_http_app)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1",port=8001)
