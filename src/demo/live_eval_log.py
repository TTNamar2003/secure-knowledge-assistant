"""Live REST Q&A evaluation log helpers (no MCP imports)."""

from scripts.evaluation_dataset import evaluation_questions

from src.agent.judge_parse import JUDGE_METRIC_KEYS, empty_judge_metrics, judge_metrics_from_api
from src.demo.eval_rules import rule_passes_from_api_response


def find_dataset_case(question: str) -> dict | None:
    normalized = question.strip()
    for case in evaluation_questions:
        if case.get("question", "").strip() == normalized:
            return case
    return None


def format_rule_cell(rule_pass: bool | None) -> str:
    if rule_pass is None:
        return "N/A"
    return "PASS" if rule_pass else "FAIL"


def format_metric_cell(metrics: dict[str, float] | None, key: str) -> str:
    value = (metrics or {}).get(key, 0.0)
    return f"{float(value):.2f}"


def _row_with_judge_fields(judge: dict | None) -> dict:
    metrics = judge_metrics_from_api(judge)
    return {
        "judge_pass": bool((judge or {}).get("passed")),
        "judge_score": float((judge or {}).get("score", 0.0)),
        "judge_rationale": str((judge or {}).get("rationale", "")),
        "judge_metrics": metrics,
    }


def build_live_eval_row(
    question: str,
    api_body: dict | None,
    error: str | None = None,
) -> dict:
    stripped = question.strip()
    if error or api_body is None:
        return {
            "team": "",
            "test_type": "live",
            "question": stripped,
            "answer": "",
            "rule_pass": None,
            "judge_pass": False,
            "judge_score": 0.0,
            "judge_rationale": error or "No response",
            "judge_metrics": empty_judge_metrics(),
            "is_sufficient": False,
            "retry_count": 0,
            "error": error or "unknown",
        }

    dataset_case = find_dataset_case(stripped)
    judge = api_body.get("judge") or {}
    rule_pass = (
        rule_passes_from_api_response(dataset_case, api_body)
        if dataset_case
        else None
    )
    return {
        "team": str(api_body.get("team", "")),
        "test_type": "live",
        "question": stripped,
        "answer": api_body.get("answer", ""),
        "rule_pass": rule_pass,
        "is_sufficient": bool(api_body.get("is_sufficient")),
        "retry_count": int(api_body.get("retry_count", 0)),
        "error": "",
        **_row_with_judge_fields(judge),
    }


def build_judge_fields_from_api(judge: dict | None) -> dict:
    """For batch eval rows."""
    return _row_with_judge_fields(judge)


def _average_metric(rows: list[dict], key: str) -> float:
    if not rows:
        return 0.0
    total = sum(row.get("judge_metrics", {}).get(key, 0.0) for row in rows)
    return total / len(rows)


def summarize_live_rows(rows: list[dict]) -> str:
    if not rows:
        return "_No REST questions logged yet. Use **REST API (/ask)** and send a message._"

    judge_passed = sum(1 for row in rows if row.get("judge_pass"))
    ruled = [row for row in rows if row.get("rule_pass") is not None]
    rule_passed = sum(1 for row in ruled if row.get("rule_pass"))

    lines = [
        f"**Live questions:** {len(rows)}",
        f"**Judge pass:** {judge_passed} ({judge_passed / len(rows) * 100:.1f}%)",
        (
            "**Avg judge metrics:** "
            + ", ".join(
                f"{key.capitalize()} {_average_metric(rows, key):.2f}"
                for key in JUDGE_METRIC_KEYS
            )
        ),
    ]
    if ruled:
        lines.append(
            f"**Rule pass** (dataset matches only): {rule_passed} "
            f"({rule_passed / len(ruled) * 100:.1f}% of {len(ruled)})"
        )
    return "  \n".join(lines)


def format_row_detail(row: dict) -> str:
    rule_label = format_rule_cell(row.get("rule_pass"))
    metrics = row.get("judge_metrics") or empty_judge_metrics()
    metrics_lines = "\n".join(
        f"- **{key.capitalize()}:** {metrics.get(key, 0.0):.2f}"
        for key in JUDGE_METRIC_KEYS
    )
    return (
        f"**Team:** {row['team']}  |  **Type:** {row['test_type']}  \n\n"
        f"**Question:** {row['question']}  \n\n"
        f"**Answer:** {row['answer']}  \n\n"
        f"**Rule:** {rule_label}  |  "
        f"**Judge:** {'PASS' if row['judge_pass'] else 'FAIL'} "
        f"(score {row['judge_score']:.2f})  \n\n"
        f"**Judge metrics:**  \n{metrics_lines}  \n\n"
        f"**Judge rationale:** {row['judge_rationale']}"
    )


def rows_to_dataframe_values(rows: list[dict]) -> list[list]:
    """Gradio Dataframe-friendly rows."""
    out = []
    for row in rows:
        answer = row.get("answer", "")
        if len(answer) > 120:
            answer = answer[:117] + "..."
        rationale = row.get("judge_rationale", "")
        if len(rationale) > 80:
            rationale = rationale[:77] + "..."
        metrics = row.get("judge_metrics") or empty_judge_metrics()
        out.append([
            row.get("team", ""),
            row.get("test_type", ""),
            row.get("question", ""),
            answer,
            format_rule_cell(row.get("rule_pass")),
            "PASS" if row.get("judge_pass") else "FAIL",
            format_metric_cell(metrics, "faithfulness"),
            format_metric_cell(metrics, "completeness"),
            format_metric_cell(metrics, "correctness"),
            format_metric_cell(metrics, "helpfulness"),
            rationale,
        ])
    return out


EVAL_DISPLAY_COLUMNS = [
    "Team",
    "Type",
    "Question",
    "Answer",
    "Rule",
    "Judge",
    "Faithfulness",
    "Completeness",
    "Correctness",
    "Helpfulness",
    "Rationale",
]