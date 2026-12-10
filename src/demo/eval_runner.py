"""Run the evaluation dataset against POST /ask and aggregate rule + judge results."""

from scripts.evaluation_dataset import evaluation_questions

from src.demo.clients import (
    ask_question_detail,
    api_key_for_team,
    demo_api_base_url,
    format_client_error,
)
from src.demo.eval_rules import rule_passes_from_api_response
from src.agent.judge_parse import empty_judge_metrics
from src.demo.live_eval_log import (
    build_judge_fields_from_api,
    build_live_eval_row,
    format_row_detail,
    format_rule_cell,
    rows_to_dataframe_values,
    summarize_live_rows,
)

__all__ = [
    "build_live_eval_row",
    "format_row_detail",
    "run_evaluation_suite",
    "rows_to_dataframe_values",
    "summarize_live_rows",
]


def _row_from_case(expected: dict, api_body: dict | None, error: str | None) -> dict:
    team = expected.get("employee_team", "")
    test_type = expected.get("test_type", "")
    question = expected.get("question", "")

    if error or api_body is None:
        return {
            "team": team,
            "test_type": test_type,
            "question": question,
            "answer": "",
            "rule_pass": False,
            "judge_pass": False,
            "judge_score": 0.0,
            "judge_rationale": error or "No response",
            "judge_metrics": empty_judge_metrics(),
            "is_sufficient": False,
            "retry_count": 0,
            "error": error or "unknown",
        }

    judge = api_body.get("judge") or {}
    return {
        "team": team,
        "test_type": test_type,
        "question": question,
        "answer": api_body.get("answer", ""),
        "rule_pass": rule_passes_from_api_response(expected, api_body),
        "is_sufficient": bool(api_body.get("is_sufficient")),
        "retry_count": int(api_body.get("retry_count", 0)),
        "error": "",
        **build_judge_fields_from_api(judge),
    }


def run_evaluation_suite(
  progress_callback=None,
  team_filter: str | None = None,
) -> dict:
    """
    Run all dataset cases (or filter by team). progress_callback(current, total, question).
    """
    cases = evaluation_questions
    if team_filter and team_filter.lower() != "all":
        cases = [
            case
            for case in cases
            if case.get("employee_team") == team_filter.lower()
        ]

    base_url = demo_api_base_url()
    rows = []
    total = len(cases)

    for index, expected in enumerate(cases, start=1):
        question = expected["question"]
        team = expected["employee_team"]

        if progress_callback:
            progress_callback(index, total, question)

        try:
            api_key = api_key_for_team(team)
            api_body = ask_question_detail(base_url, question, api_key)
            rows.append(_row_from_case(expected, api_body, None))
        except Exception as error:
            rows.append(
                _row_from_case(
                    expected,
                    None,
                    format_client_error(error),
                )
            )

    answer_cases = [
        row
        for row in rows
        if row["test_type"] in ("retrieval", "abstention", "access_control")
    ]
    rule_passed = sum(1 for row in answer_cases if row["rule_pass"])
    judge_passed = sum(1 for row in answer_cases if row["judge_pass"])
    n = len(answer_cases) or 1

    return {
        "rows": rows,
        "total": len(rows),
        "rule_passed": rule_passed,
        "rule_pass_rate": rule_passed / n * 100,
        "judge_passed": judge_passed,
        "judge_pass_rate": judge_passed / n * 100,
    }