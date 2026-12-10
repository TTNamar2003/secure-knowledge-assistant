from fastapi import FastAPI, Depends

from pydantic import BaseModel, Field

from src.api.auth import get_current_employee_team

from src.security.audit_logger import log_tool_call

from src.embeddings.ollama_embeddings import OllamaEmbeddingService

from src.vectorstore.chroma_store import ChromaStore

from src.rag.document_retrieval import DocumentRetrieval

from src.rag.document_reranker import DocumentReranker

from src.rag.answer_generator import AnswerGenerator

from src.agent.graph import build_knowledge_graph



app = FastAPI(

    title="Secure Knowledge Assistant API",

    description="API for securely querying company knowledge",

    version="1.0.0"

)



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





class AskRequest(BaseModel):

    question: str = Field(

        min_length=3,

        max_length=1000

    )





def _initial_graph_state(question: str, employee_team: str) -> dict:

    return {

        "question": question,

        "employee_team": employee_team,

        "rewritten_question": "",

        "retrieved_chunks": [],

        "selected_evidence": [],

        "retry_count": 0,

        "is_sufficient": False,

        "answer": "",

        "judge_passed": False,

        "judge_score": 0.0,

        "judge_rationale": "",

        "judge_metrics": {},

    }





@app.post("/ask")

def ask_question(

    request: AskRequest,

    employee_team: str = Depends(get_current_employee_team)

):

    initial_state = _initial_graph_state(request.question, employee_team)



    try:

        result = knowledge_graph.invoke(initial_state)

    except Exception:

        log_tool_call(

            team=employee_team,

            tool="post_ask",

            query=request.question,

            outcome="error",

        )

        raise



    log_tool_call(

        team=employee_team,

        tool="post_ask",

        query=request.question,

        outcome="success" if result.get("is_sufficient") else "abstain",

    )



    return {

        "answer": result["answer"],

        "team": employee_team,

        "is_sufficient": bool(result.get("is_sufficient")),

        "retry_count": int(result.get("retry_count", 0)),

        "judge": {

            "passed": bool(result.get("judge_passed")),

            "score": float(result.get("judge_score", 0.0)),

            "rationale": str(result.get("judge_rationale", "")),

            "metrics": dict(result.get("judge_metrics") or {}),

        },

    }
