from src.agent.judge_parse import (
    JUDGE_METRIC_KEYS,
    parse_judge_response,
)


def test_parse_judge_response_valid_with_metrics():
    result = parse_judge_response(
        '{"passed": true, "score": 0.9, "rationale": "Grounded.", '
        '"metrics": {"faithfulness": 0.95, "completeness": 0.8, '
        '"correctness": 0.9, "helpfulness": 0.85}}'
    )
    assert result.passed is True
    assert result.score == 0.9
    assert result.rationale == "Grounded."
    assert result.metrics["faithfulness"] == 0.95
    assert result.metrics["helpfulness"] == 0.85


def test_parse_judge_response_legacy_without_metrics():
    result = parse_judge_response(
        '{"passed": true, "score": 0.9, "rationale": "Grounded."}'
    )
    assert result.passed is True
    for key in JUDGE_METRIC_KEYS:
        assert result.metrics[key] == 0.0


def test_parse_judge_response_invalid_fails_closed():
    result = parse_judge_response("not json")
    assert result.passed is False
    assert result.score == 0.0
    assert "parse error" in result.rationale.lower()