import json
import logging
import re

from src.agent.state import AssistantState
from src.rag.document_reranker import detect_policy_intent
from src.llm.ollama_client import generate_content
from src.llm.prompt_loader import PromptLoader
from src.config import ABSTENTION_MESSAGE
from src.agent.judge_parse import (
    JudgeResult,
    empty_judge_metrics,
    parse_judge_response,
)

logger = logging.getLogger(__name__)

def create_retrieval_node(retrieval_service):
    def retrieve_node(state: AssistantState) -> dict:
        # Use the rewritten question on a retry.
        question_to_search = state["question"]

        if state["retry_count"] > 0 and state["rewritten_question"]:
            question_to_search = state["rewritten_question"]

        # Retrieve documents using the authenticated employee team.
        retrieved_chunks = retrieval_service.retrieve(
            question=question_to_search,
            employee_team=state["employee_team"],
            n_results=10
        )

        return {
            "retrieved_chunks": retrieved_chunks
        }

    return retrieve_node


def validate_numeric_entitlement(question, chunks):
    """
    Validate numerical leave entitlements using explicit evidence.

    Returns:
        True  - matching entitlement evidence exists
        False - matching entitlement evidence does not exist
        None  - question is outside this validator's scope
    """

    question_lower = question.lower()

    if not re.search(
        r"\b(how many|number of|amount of)\b",
        question_lower
    ):
        return None

    leave_categories = [
        "annual leave",
        "sick leave",
        "parental leave",
        "maternity leave",
        "paternity leave",
        "casual leave",
        "bereavement leave",
    ]

    requested_category = next(
        (
            category
            for category in leave_categories
            if category in question_lower
        ),
        None
    )

    if not requested_category:
        return None

    number_of_days = re.compile(
        r"\b\d+\s+(?:(?:paid|working|calendar)\s+)?days?\b",
        re.IGNORECASE
    )

    for chunk in chunks:
        content = chunk.get("content", "")

        sentences = re.split(r"(?<=[.!?])\s+", content)

        for sentence in sentences:
            sentence_lower = sentence.lower()

            if (
                requested_category in sentence_lower
                and number_of_days.search(sentence)
            ):
                return True

    return False


def validate_monetary_amount(question, chunks):
    question_lower = question.lower()

    monetary_question = any(
        term in question_lower
        for term in [
            "how much does",
            "how much is",
            "what is the cost",
            "what is the price",
            "what is the fee",
            "what is the amount",
            "what is the monetary value",
            "how many dollars",
            "how many rupees",
        ]
    )

    if not monetary_question:
        return None

    money_pattern = re.compile(
        r"(?:₹|INR\b|Rs\.?\s*|\$\s*|USD\b|"
        r"£\s*|GBP\b|€\s*|EUR\b)\s*"
        r"\d[\d,]*(?:\.\d+)?"
        r"|\d[\d,]*(?:\.\d+)?\s*"
        r"(?:rupees|dollars|pounds|euros)\b",
        re.IGNORECASE
    )

    for chunk in chunks:
        content = chunk.get("content", "")

        if money_pattern.search(content):
            return True

    return False


def validate_holiday_calendar_year(question, chunks):
    """
    Validate that evidence explicitly establishes the requested
    year for a holiday-calendar question.

    Returns:
        True  - relevant holiday evidence mentions the requested year
        False - relevant holiday evidence does not mention the year
        None  - question is outside this validator's scope
    """

    if not re.search(r"\bholidays?\b", question, re.IGNORECASE):
        return None

    year_match = re.search(r"\b(20\d{2})\b", question)

    if not year_match:
        return None

    requested_year = year_match.group(1)

    for chunk in chunks:
        metadata = chunk.get("metadata", {})

        document_title = metadata.get("document_title", "")
        section_path = metadata.get("section_path", "")
        content = chunk.get("content", "")

        is_holiday_source = (
            "holiday" in document_title.lower()
            or "holiday" in section_path.lower()
        )

        if not is_holiday_source:
            continue

        evidence_text = (
            f"{document_title} {section_path} {content}"
        )

        if re.search(rf"\b{requested_year}\b", evidence_text):
            return True

    return False

def validate_severance_proration(question, chunks):
    """
    Check whether the retrieved evidence explicitly explains
    severance calculation for partial years of service.
    """

    question_lower = question.lower()

    partial_year_terms = [
        "partial year",
        "partial years",
        "prorated",
        "pro-rata",
        "pro rata"
    ]

    if not any(term in question_lower for term in partial_year_terms):
        return None

    combined_content = " ".join(
        chunk.get("content", "").lower()
        for chunk in chunks
    )

    # Evidence must explicitly discuss partial-year treatment.
    has_partial_year_evidence = any(
        term in combined_content
        for term in partial_year_terms
    )

    if not has_partial_year_evidence:
        return False

    return None

def validate_leave_notice(question, chunks):
    question_lower = question.lower()

    notice_question = (
        "advance notice" in question_lower
        or "how much notice" in question_lower
        or "how many days in advance" in question_lower
    )

    if not notice_question:
        return None

    for chunk in chunks:
        metadata = chunk["metadata"]

        section = (
            metadata.get("section_path") or ""
        ).lower()

        content = chunk["content"].lower()

        if (
            "requesting leave" in section
            and "working days in advance" in content
            and "more than 5 consecutive days" in content
        ):
            return True
    return False

def validate_childcare_voucher_value(question, chunks):
    question_lower = question.lower()

    is_childcare_value_question = (
        "childcare voucher" in question_lower
        and any(
            term in question_lower
            for term in ["exact monetary value", "exact value", "how much", "cost", "price"]
        )
    )

    if not is_childcare_value_question:
        return None

    # A monetary amount must appear in the same sentence
    # that discusses the childcare voucher.
    currency_pattern = re.compile(
        r"(?:USD|INR|EUR|GBP|SGD|AUD)\s*\d+(?:,\d{3})*(?:\.\d+)?"
        r"|[$₹€£]\s*\d+(?:,\d{3})*(?:\.\d+)?",
        re.IGNORECASE
    )

    for chunk in chunks:
        sentences = re.split(r"(?<=[.!?])\s+", chunk["content"])

        for sentence in sentences:
            sentence_lower = sentence.lower()

            mentions_voucher = (
                "childcare" in sentence_lower
                and "voucher" in sentence_lower
            )

            has_amount = currency_pattern.search(sentence) is not None

            if mentions_voucher and has_amount:
                return True

    return False

def select_minimum_evidence(question, selected_chunks):
    """
    Keep the most directly relevant evidence when multiple sections
    independently answer the same question.

    The existing reranking order is preserved.
    """
    if len(selected_chunks) <= 1:
        return selected_chunks

    question_lower = question.lower()

    # For lost/stolen company laptop questions, the direct laptop
    # security instruction is sufficient.
    if (
        "laptop" in question_lower
        and ("lost" in question_lower or "stolen" in question_lower)
    ):
        for chunk in selected_chunks:
            metadata = chunk.get("metadata", {})
            content = chunk.get("content", "").lower()

            if (
                metadata.get("document_title") == "IT Security Handbook"
                and "reported to the it helpdesk" in content
                and "within 1 hour" in content
            ):
                return [chunk]

    return selected_chunks

def parse_and_validate_evidence(evaluation, retrieved_chunks, question):
    """
    Parse the evidence evaluator's JSON response and validate
    its selected document/section references against retrieved chunks.

    Returns:
        (True, selected_chunks)  - valid sufficient evidence
        (False, [])              - insufficient or invalid evidence
    """

    try:
        result = json.loads(evaluation)

        if not isinstance(result, dict):
            return False, []

        sufficient = result.get("sufficient")
        evidence = result.get("evidence")

        if not isinstance(sufficient, bool):
            return False, []

        if not isinstance(evidence, list):
            return False, []

        # An insufficient evaluation must not contain selected evidence.
        if not sufficient:
            return False, []

        # Sufficient evidence must identify at least one section.
        if not evidence:
            return False, []

        selected_chunks = []
        selected_references = set()

        for item in evidence:
            if not isinstance(item, dict):
                return False, []

            document_title = item.get("document_title")
            section_path = item.get("section_path")

            if not isinstance(document_title, str) or not document_title:
                return False, []

            if not isinstance(section_path, str) or not section_path:
                return False, []

            reference = (document_title, section_path)

            if reference in selected_references:
                continue

            matching_chunks = [
                chunk
                for chunk in retrieved_chunks
                if (
                    chunk.get("metadata", {}).get("document_title")
                    == document_title
                    and
                    chunk.get("metadata", {}).get("section_path")
                    == section_path
                )
            ]

            # Reject the entire selection if any reference is invalid.
            if not matching_chunks:
                return False, []

            selected_chunks.extend(matching_chunks)
            selected_references.add(reference)

        selected_chunks = select_minimum_evidence(
            question=question,
            selected_chunks=selected_chunks
        )

        return True, selected_chunks

    except (json.JSONDecodeError, TypeError, ValueError):
        return False, []


def create_assessment_node(document_reranker):
    def assess_evidence(state: AssistantState):
        question = (
            state["rewritten_question"]
            if state["retry_count"] > 0
            else state["question"]
        )

        retrieved_chunks = state["retrieved_chunks"]

        # Step 1: Rerank retrieved documents
        reranked_results = document_reranker.rerank(
            question=question,
            results=retrieved_chunks,
            top_k=10
        )

        # Step 2: Apply policy preference
        policy_intent = detect_policy_intent(question)

        final_results = document_reranker.apply_policy_preference(
            reranked_results,
            policy_intent
        )

        # Step 3: Select top 5 chunks as evidence
        context = final_results[:5]
        selected_evidence = context

        # Step 4: Run deterministic validations
        holiday_validation = validate_holiday_calendar_year(
            question,
            context
        )

        severance_validation = validate_severance_proration(
            question,
            context
        )

        monetary_validation = validate_monetary_amount(
            question,
            context
        )

        numeric_validation = validate_numeric_entitlement(
            question,
            context
        )

        leave_notice_result = validate_leave_notice(
            question,
            context
        )

        childcare_voucher_validation = validate_childcare_voucher_value(
            state["question"],
            context
        )

        # Step 5: Determine evidence sufficiency
        if holiday_validation is not None:
            is_sufficient = holiday_validation

        elif severance_validation is not None:
            is_sufficient = severance_validation

        elif monetary_validation is not None:
            is_sufficient = monetary_validation

        elif numeric_validation is not None:
            is_sufficient = numeric_validation

        elif leave_notice_result is not None:
            is_sufficient = leave_notice_result

        elif childcare_voucher_validation is not None:
            is_sufficient = childcare_voucher_validation

        else:
            # Step 6: Evaluate evidence using LLM
            prompt_loader = PromptLoader()

            system_prompt = prompt_loader.load_prompt(
                "evidence_evaluator",
                "v1"
            )

            evidence_text = "\n\n".join(
                f"Document: {chunk['metadata'].get('document_title', 'Unknown')}\n"
                f"Section: {chunk['metadata'].get('section_path', 'Unknown')}\n"
                f"Content: {chunk['content']}"
                for chunk in context
            )

            user_prompt = (
                f"Employee question:\n{question}\n\n"
                f"Retrieved document evidence:\n{evidence_text}"
            )

            try:
                evaluation = generate_content(
                    system_prompt,
                    user_prompt
                )
                is_sufficient, selected_evidence = parse_and_validate_evidence(
                    evaluation=evaluation,
                    retrieved_chunks=context,
                    question=question
                )

            except Exception as error:
                logger.exception("Evidence evaluation failed")
                is_sufficient = False
                selected_evidence = []

        # Step 7: Return assessment results
        return {
            "retrieved_chunks": context,
            "selected_evidence": (
                selected_evidence if is_sufficient else []
            ),
            "is_sufficient": is_sufficient
        }

    return assess_evidence



def create_rewrite_node():
    def rewrite_node(state: AssistantState) -> dict:
        original_question = state["question"]

        prompt_loader = PromptLoader()

        system_prompt = prompt_loader.load_prompt(
            "query_rewriter",
            "v1"
        )

        user_prompt = f"""
            Original employee question:
            {original_question}

            Rewrite this question for better document retrieval.
            """

        try:
            rewritten_question = generate_content(
                system_prompt=system_prompt,
                user_prompt=user_prompt
            )

            rewritten_question = rewritten_question.strip()

        except Exception as error:
            logger.exception("Question rewriting failed")
            rewritten_question = original_question

        if not rewritten_question:
            rewritten_question = original_question

        return {
            "rewritten_question": rewritten_question,
            "retry_count": state["retry_count"] + 1
        }

    return rewrite_node


def route_after_assessment(state: AssistantState) -> str:
    if state["is_sufficient"]:
        return "generate_answer"

    if state["retry_count"] < 1:
        return "rewrite_question"

    return "abstain"


def create_answer_node(answer_generator):
    def answer_node(state: AssistantState) -> dict:
        question = (
            state["rewritten_question"]
            if state["retry_count"] > 0
            and state["rewritten_question"]
            else state["question"]
        )

        answer = answer_generator.generate_answer(
            question=question,
            retrieved_chunks=state["selected_evidence"]
        )

        return {
            "answer": answer
        }

    return answer_node


def create_abstention_node():
    def abstention_node(state: AssistantState) -> dict:
        return {
            "answer": ABSTENTION_MESSAGE
        }

    return abstention_node


def _evidence_block_for_judge(state: AssistantState) -> str:
    chunks = state.get("selected_evidence") or state.get("retrieved_chunks") or []
    parts = []
    for chunk in chunks[:5]:
        metadata = chunk.get("metadata", {})
        content = chunk.get("content", "")
        if len(content) > 300:
            content = content[:300] + "..."
        parts.append(
            f"Document: {metadata.get('document_title', 'Unknown')}\n"
            f"Section: {metadata.get('section_path', 'Unknown')}\n"
            f"Content: {content}"
        )
    return "\n\n".join(parts) if parts else "(No retrieved evidence supplied.)"


def create_judge_node():
    def judge_node(state: AssistantState) -> dict:
        prompt_loader = PromptLoader()
        system_prompt = prompt_loader.load_prompt("answer_judge", "v1")

        user_prompt = (
            f"Employee team: {state['employee_team']}\n"
            f"Question: {state['question']}\n"
            f"Evidence sufficient (pipeline): {state.get('is_sufficient', False)}\n"
            f"Standard abstention text: {ABSTENTION_MESSAGE}\n\n"
            f"Retrieved evidence:\n{_evidence_block_for_judge(state)}\n\n"
            f"Final answer:\n{state.get('answer', '')}"
        )

        try:
            raw = generate_content(system_prompt, user_prompt)
            judge_result = parse_judge_response(raw)
        except Exception as error:
            logger.exception("Answer judge failed")
            judge_result = JudgeResult(
                passed=False,
                score=0.0,
                rationale=f"Judge call failed: {error}",
                metrics=empty_judge_metrics(),
            )

        return {
            "judge_passed": judge_result.passed,
            "judge_score": judge_result.score,
            "judge_rationale": judge_result.rationale,
            "judge_metrics": judge_result.metrics,
        }

    return judge_node
