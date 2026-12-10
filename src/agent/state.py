from typing import TypedDict, Any

class AssistantState(TypedDict):
    # Original employee question
    question: str
    # Team resolved from authenticated API key
    employee_team: str
    # Rewritten question, if the first retrieval is insufficient
    rewritten_question: str
    # Retrieved document chunks
    retrieved_chunks: list[dict[str, Any]]
    
    selected_evidence: list[dict[str, Any]]
    # Number of retrieval retries (maximum 1)
    retry_count: int
    # Whether retrieved evidence is sufficient
    is_sufficient: bool
    # Final generated answer or abstention
    answer: str
    # Post-answer LLM judge (Ollama)
    judge_passed: bool
    judge_score: float
    judge_rationale: str
    judge_metrics: dict[str, float]
