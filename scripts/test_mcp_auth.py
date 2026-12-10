
import asyncio
import os

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

async def main():
    headers = {
        "X-API-Key": os.environ["GENERAL_API_KEY"]
    }

    async with streamablehttp_client(
        "http://127.0.0.1:8001/mcp",
        headers=headers
    ) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # Test 1: List accessible sources
            sources = await session.call_tool(
                "list_sources",
                arguments={}
            )
            print("list_sources:", sources.isError)

            # Test 2: Search accessible knowledge
            search = await session.call_tool(
                "search_knowledge",
                arguments={
                    "question": "What is the employee leave policy?"
                }
            )
            print("search_knowledge:", search.isError)


if __name__ == "__main__":
    asyncio.run(main())
