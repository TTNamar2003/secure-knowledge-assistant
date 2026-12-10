from src.demo.live_eval_log import (
    build_live_eval_row,
    find_dataset_case,
    format_rule_cell,
    rows_to_dataframe_values,
)


def test_find_dataset_case_exact_match():
    case = find_dataset_case("What is the current annual leave entitlement?")
    assert case is not None
    assert case["employee_team"] == "hr"


def test_find_dataset_case_unknown():
    assert find_dataset_case("Who must approve a 7,500 USD purchase?") is None


def test_build_live_eval_row_rule_na_without_dataset():
    api_body = {
        "team": "finance",
        "answer": "CFO approves.",
        "is_sufficient": True,
        "retry_count": 0,
        "judge": {
            "passed": True,
            "score": 0.9,
            "rationale": "OK",
            "metrics": {
                "faithfulness": 0.9,
                "completeness": 0.8,
                "correctness": 0.85,
                "helpfulness": 0.88,
            },
        },
    }
    row = build_live_eval_row("Custom question?", api_body)
    assert row["test_type"] == "live"
    assert row["team"] == "finance"
    assert row["rule_pass"] is None
    assert row["judge_pass"] is True
    assert row["judge_metrics"]["faithfulness"] == 0.9


def test_build_live_eval_row_rule_when_dataset_matches():
    question = "What is the current annual leave entitlement?"
    api_body = {
        "team": "hr",
        "answer": (
            "Employees receive 24 days. "
            "Leave Policy, Annual Leave section."
        ),
        "is_sufficient": True,
        "retry_count": 0,
        "judge": {"passed": True, "score": 1.0, "rationale": "Good"},
    }
    row = build_live_eval_row(question, api_body)
    assert row["rule_pass"] is True


def test_format_rule_cell_and_dataframe():
    assert format_rule_cell(None) == "N/A"
    assert format_rule_cell(True) == "PASS"
    table = rows_to_dataframe_values([

        {

            "team": "hr",

            "test_type": "live",

            "question": "Q?",

            "answer": "A",

            "rule_pass": None,

            "judge_pass": False,

            "judge_rationale": "reason",

            "judge_metrics": {

                "faithfulness": 0.5,

                "completeness": 0.4,

                "correctness": 0.6,

                "helpfulness": 0.7,

            },

        }

    ])
    assert table[0][4] == "N/A"
    assert table[0][6] == "0.50"