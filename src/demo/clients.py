"""HTTP and MCP clients for the Gradio demo UI."""

import asyncio
import json
import os
from urllib import error, request

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from src.config import FINANCE_API_KEY, GENERAL_API_KEY, HR_API_KEY

def demo_api_base_url() -> str:
    return os.getenv("DEMO_API_BASE_URL", "http://127.0.0.1:8000")


def demo_mcp_base_url() -> str:
    return os.getenv("DEMO_MCP_BASE_URL", "http://127.0.0.1:8001")

TEAM_API_KEYS = {
    "hr": HR_API_KEY,
    "finance": FINANCE_API_KEY,
    "general": GENERAL_API_KEY,
}


def require_api_key(api_key: str | None) -> str:
    if not api_key or not str(api_key).strip():
        raise ValueError("Enter your X-API-Key in the sidebar.")
    return str(api_key).strip()


def api_key_for_team(team: str) -> str:
    """Resolve a team to an env key (for CLI smoke tests only)."""
    normalized_team = team.lower().strip()
    key = TEAM_API_KEYS.get(normalized_team)
    if not key:
        raise ValueError(
            f"No API key configured for team '{team}' in the environment."
        )
    return key


def format_client_error(error: BaseException) -> str:
    if isinstance(error, BaseExceptionGroup):
        messages = [
            format_client_error(exc) for exc in error.exceptions
        ]
        return "; ".join(messages) or str(error)

    nested = getattr(error, "exceptions", None)
    if nested:
        return "; ".join(format_client_error(exc) for exc in nested)

    cause = error.__cause__ or error.__context__
    if cause and str(cause) not in str(error):
        return f"{format_client_error(cause)}"
    return str(error)


def ask_question_detail(base_url: str, question: str, api_key: str) -> dict:
    key = require_api_key(api_key)
    url = f"{base_url.rstrip('/')}/ask"
    payload = json.dumps({"question": question}).encode("utf-8")
    http_request = request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-API-Key": key,
        },
        method="POST",
    )
    try:
        with request.urlopen(http_request, timeout=300) as response:
            body = json.loads(response.read().decode("utf-8"))
    except error.HTTPError as http_error:
        detail = http_error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"API returned {http_error.code}: {detail}"
        ) from http_error
    except error.URLError as url_error:
        raise RuntimeError(
            f"Could not reach API at {url}. Is the server running?"
        ) from url_error

    if not isinstance(body, dict):
        raise RuntimeError(f"Unexpected API response: {body!r}")
    return body


def ask_question(base_url: str, question: str, api_key: str) -> str:
    body = ask_question_detail(base_url, question, api_key)
    answer = body.get("answer")
    if answer is None:
        return json.dumps(body, indent=2)
    return str(answer)


def _format_tool_result(result) -> str:
    if getattr(result, "isError", False):
        parts = []
        for content in result.content or []:
            if hasattr(content, "text"):
                parts.append(content.text)
        message = "\n".join(parts) if parts else "Tool returned an error."
        return json.dumps({"error": True, "message": message}, indent=2)

    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        return json.dumps(structured, indent=2, default=str)

    parts = []
    for content in result.content or []:
        if hasattr(content, "text"):
            text = content.text.strip()
            if text:
                try:
                    parts.append(json.loads(text))
                except json.JSONDecodeError:
                    parts.append(text)

    if len(parts) == 1:
        return json.dumps(parts[0], indent=2, default=str)
    if parts:
        return json.dumps(parts, indent=2, default=str)
    return json.dumps({"message": "No content returned"}, indent=2)


async def _call_mcp_tool_async(
    mcp_base_url: str,
    tool_name: str,
    arguments: dict,
    api_key: str,
) -> str:
    key = require_api_key(api_key)
    mcp_url = f"{mcp_base_url.rstrip('/')}/mcp"
    headers = {"X-API-Key": key}

    async with streamablehttp_client(mcp_url, headers=headers) as (
        read_stream,
        write_stream,
        _,
    ):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments=arguments)
            return _format_tool_result(result)


def call_mcp_tool(
    mcp_base_url: str,
    tool_name: str,
    arguments: dict,
    api_key: str,
) -> str:
    try:
        return asyncio.run(
            _call_mcp_tool_async(mcp_base_url, tool_name, arguments, api_key)
        )
    except Exception as error:
        raise RuntimeError(format_client_error(error)) from error