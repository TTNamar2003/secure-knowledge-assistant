"""Smoke-test demo backends. Run with API on 8000 and MCP on 8001."""

import os

from src.demo.clients import (
    api_key_for_team,
    ask_question,
    call_mcp_tool,
    demo_api_base_url,
    demo_mcp_base_url,
)


def main() -> None:
    print("API base:", demo_api_base_url())
    print("MCP base:", demo_mcp_base_url())

    hr_key = os.environ.get("HR_API_KEY") or api_key_for_team("hr")
    general_key = os.environ.get("GENERAL_API_KEY") or api_key_for_team(
        "general"
    )

    print("\n--- POST /ask (HR key) ---")
    answer = ask_question(
        demo_api_base_url(),
        "What is the current annual leave entitlement?",
        hr_key,
    )
    print(answer[:500] + ("..." if len(answer) > 500 else ""))

    print("\n--- MCP list_sources (general key) ---")
    sources = call_mcp_tool(
        demo_mcp_base_url(),
        "list_sources",
        {},
        general_key,
    )
    print(sources[:800] + ("..." if len(sources) > 800 else ""))

    print("\nDemo client smoke test finished.")


if __name__ == "__main__":
    main()