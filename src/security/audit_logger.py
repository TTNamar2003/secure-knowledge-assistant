import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path


# Store logs in the project root's logs directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "mcp_audit.log"

logger = logging.getLogger("mcp_audit")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )
    file_handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(file_handler)


def sanitize_query(query: str | None) -> str | None:
    """Remove obvious credentials and limit logged query length."""

    if not query:
        return None

    query = re.sub(
        r"(?i)(api[_ -]?key|authorization)\s*[:=]\s*\S+",
        r"\1=[REDACTED]",
        query
    )

    return query[:500]


def log_tool_call(
    team: str,
    tool: str,
    query: str | None,
    outcome: str,
    result_count: int | None = None
):
    """Write one structured audit record."""

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "team": team,
        "tool": tool,
        "query": sanitize_query(query),
        "outcome": outcome,
        "result_count": result_count
    }

    logger.info(json.dumps(record, ensure_ascii=False))