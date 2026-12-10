import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    print("1. Starting MCP client...", flush=True)

    server_params = StdioServerParameters(
        command="python",
        args=["-m", "src.mcp.server"]
    )

    print("2. Launching MCP server...", flush=True)

    async with stdio_client(server_params) as (read_stream, write_stream):
        print("3. Server process launched. Connecting...", flush=True)

        async with ClientSession(read_stream, write_stream) as session:
            print("4. Initializing MCP session...", flush=True)

            await session.initialize()

            print("5. MCP session initialized!", flush=True)

            tools = await session.list_tools()

            print("6. Available tools:", flush=True)
            for tool in tools.tools:
                print(f"- {tool.name}", flush=True)

            result = await session.call_tool(
                "search_knowledge",
                arguments={
                    "question": "How many annual leave days are employees entitled to?",
                    "employee_team": "hr"
                }
            )

            print("\nSearch result:")
            for content in result.content:
                if hasattr(content, "text"):
                    print(content.text)

            section_result = await session.call_tool(
                "get_document_section",
                arguments={
                    "document_id": "hr-leave-policy",
                    "section_path": "Leave Policy > Annual Leave",
                    "employee_team": "general"
                }
            )

            print("\nSpecific section result:")

            for content in section_result.content:
                if hasattr(content, "text"):
                    print(content.text)

            sources_result = await session.call_tool(
                "list_sources",
                arguments={
                    "employee_team": "general"
                }
            )

            print("\nAvailable sources:")

            for content in sources_result.content:
                if hasattr(content, "text"):
                    print(content.text)

if __name__ == "__main__":
    asyncio.run(main())