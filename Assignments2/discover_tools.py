import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import Tool


SERVER_URL = "http://localhost:8001/mcp"


def print_available_tools(tools: list[Tool]) -> None:
    print(f"Available tools: {len(tools)}")

    for tool in tools:
        print("----------")
        print(f"Name: {tool.name}")
        print(f"Description: {tool.description}")
        print(f"Schema: {tool.input_schema}")


async def discover_mcp_tools() -> None:
    async with streamable_http_client(SERVER_URL) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()

            result = await session.list_tools()
            print_available_tools(result.tools)


if __name__ == "__main__":
    asyncio.run(discover_mcp_tools())