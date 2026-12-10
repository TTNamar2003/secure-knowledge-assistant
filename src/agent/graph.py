
from langgraph.graph import StateGraph, START, END
from src.agent.state import AssistantState
from src.agent.nodes import (
    create_retrieval_node,
    create_assessment_node,
    create_rewrite_node,
    create_answer_node,
    create_abstention_node,
    create_judge_node,
    route_after_assessment,
)

def build_knowledge_graph(
    retrieval_service,
    document_reranker,
    answer_generator
):
    # Create graph
    graph_builder = StateGraph(AssistantState)
    # Create nodes
    retrieval_node = create_retrieval_node(retrieval_service)
    assessment_node = create_assessment_node(document_reranker)
    rewrite_node = create_rewrite_node()
    answer_node = create_answer_node(answer_generator)
    abstention_node = create_abstention_node()
    judge_node = create_judge_node()
    # Register nodes
    graph_builder.add_node("retrieve", retrieval_node)
    graph_builder.add_node("assess", assessment_node)
    graph_builder.add_node("rewrite_question", rewrite_node)
    graph_builder.add_node("generate_answer", answer_node)
    graph_builder.add_node("abstain", abstention_node)
    graph_builder.add_node("llm_judge", judge_node)
    # Define normal edges
    graph_builder.add_edge(START, "retrieve")
    graph_builder.add_edge("retrieve", "assess")
    # Define conditional routing
    graph_builder.add_conditional_edges(
        "assess",
        route_after_assessment,
        {
            "generate_answer": "generate_answer",
            "rewrite_question": "rewrite_question",
            "abstain": "abstain"
        }
    )
    # After rewriting, retrieve again
    graph_builder.add_edge("rewrite_question", "retrieve")
    graph_builder.add_edge("generate_answer", "llm_judge")
    graph_builder.add_edge("abstain", "llm_judge")
    graph_builder.add_edge("llm_judge", END)
    # Compile graph
    return graph_builder.compile()