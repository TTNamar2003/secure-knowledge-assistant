
from src.agent.nodes import validate_holiday_calendar_year

test_chunks = [
    {
        "content": (
            "The company observes 12 paid holidays in 2026. "
            "Fixed-date holidays are New Year's Day and Christmas."
        ),
        "metadata": {
            "document_title": "Office Hours and Holiday List 2026",
            "section_path": "Company Holidays"
        }
    }
]

print(
    "2027:",
    validate_holiday_calendar_year(
        "What is the company's official holiday calendar for 2027?",
        test_chunks
    )
)

print(
    "2026:",
    validate_holiday_calendar_year(
        "What is the company's official holiday calendar for 2026?",
        test_chunks
    )
)
