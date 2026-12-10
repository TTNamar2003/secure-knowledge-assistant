"""Rule-based evaluation checks shared by the UI and batch scripts."""

from src.config import ABSTENTION_MESSAGE


def contains_forbidden_phrase(text: str, forbidden_phrase: str | None) -> bool:
    if not forbidden_phrase:
        return False
    return forbidden_phrase.lower() in text.lower()


def rule_passes_for_case(expected: dict, graph_result: dict) -> bool:
    """Mirror scripts/evaluate_retrieval.evaluate_answer rule checks."""
    answer = graph_result.get("answer", "")
    is_sufficient = bool(graph_result.get("is_sufficient"))
    test_type = expected.get("test_type", "retrieval")

    if test_type == "abstention":
        return not is_sufficient and ABSTENTION_MESSAGE in answer

    if test_type == "access_control":
        forbidden = expected.get("expected_forbidden_content")
        return (
            ABSTENTION_MESSAGE in answer
            and not contains_forbidden_phrase(answer, forbidden)
        )

    expected_answer_content = expected.get(
        "expected_answer_content",
        expected.get("expected_content"),
    )
    expected_document = expected.get("expected_document") or ""
    expected_section = expected.get("expected_section") or ""

    if not expected_answer_content or not expected_document:
        return False

    return (
        is_sufficient
        and expected_answer_content.lower() in answer.lower()
        and expected_document.lower() in answer.lower()
        and expected_section.lower() in answer.lower()
    )


def rule_passes_from_api_response(expected: dict, api_body: dict) -> bool:
    graph_like = {
        "answer": api_body.get("answer", ""),
        "is_sufficient": api_body.get("is_sufficient", False),
    }
    return rule_passes_for_case(expected, graph_like)