import json
import re
from dataclasses import dataclass

JUDGE_METRIC_KEYS = (
    "faithfulness",
    "completeness",
    "correctness",
    "helpfulness",
)


@dataclass(frozen=True)
class JudgeResult:
    passed: bool
    score: float
    rationale: str
    metrics: dict[str, float]


def empty_judge_metrics() -> dict[str, float]:
    return {key: 0.0 for key in JUDGE_METRIC_KEYS}


def _clamp_score(value: object) -> float:
    if not isinstance(value, (int, float)):
        return 0.0
    return float(max(0.0, min(1.0, value)))


def _parse_metrics_block(result: dict) -> dict[str, float]:
    raw_metrics = result.get("metrics")
    if not isinstance(raw_metrics, dict):
        raw_metrics = result
    return {
        key: _clamp_score(raw_metrics.get(key))
        for key in JUDGE_METRIC_KEYS
    }


def parse_judge_response(raw: str) -> JudgeResult:
    """Parse the answer judge JSON; fail closed on invalid output."""
    try:
        text = raw.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
        result = json.loads(text)
        if not isinstance(result, dict):
            return JudgeResult(
                passed=False,
                score=0.0,
                rationale="Judge returned non-object JSON.",
                metrics=empty_judge_metrics(),
            )

        passed = result.get("passed")
        score = result.get("score")
        rationale = result.get("rationale")

        if not isinstance(passed, bool):
            return JudgeResult(
                passed=False,
                score=0.0,
                rationale="Judge JSON missing boolean 'passed'.",
                metrics=empty_judge_metrics(),
            )

        if not isinstance(score, (int, float)):
            score = 1.0 if passed else 0.0
        else:
            score = _clamp_score(score)

        if not isinstance(rationale, str) or not rationale.strip():
            rationale = "No rationale provided."

        return JudgeResult(
            passed=passed,
            score=score,
            rationale=rationale.strip(),
            metrics=_parse_metrics_block(result),
        )

    except (json.JSONDecodeError, TypeError, ValueError) as error:
        return JudgeResult(
            passed=False,
            score=0.0,
            rationale=f"Judge JSON parse error: {error}",
            metrics=empty_judge_metrics(),
        )


def judge_metrics_from_api(judge: dict | None) -> dict[str, float]:
    """Read metric scores from a POST /ask judge object."""
    if not judge:
        return empty_judge_metrics()
    nested = judge.get("metrics")
    if isinstance(nested, dict):
        return {
            key: _clamp_score(nested.get(key))
            for key in JUDGE_METRIC_KEYS
        }
    return empty_judge_metrics()